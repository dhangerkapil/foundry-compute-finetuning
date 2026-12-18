"""Fail-closed admission and resume checks; no cloud or bus calls are made."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import hashlib
import json
from types import SimpleNamespace
from pathlib import Path

import pytest

from labs.lab01 import pipeline
from labs.lab03_common import run as workflow_run, workflow as wf


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def lines(path, values):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(v) + "\n" for v in values), encoding="utf-8")


@pytest.fixture
def workflow_fixture(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "ROOT", tmp_path)
    cfg = SimpleNamespace(openai_endpoint="https://fixture.test/")
    now = datetime.now(UTC)
    identity = {"name": "fsi-lab01-base-fixture", "accepted_at": (now - timedelta(minutes=10)).isoformat()}
    deadline = now + timedelta(hours=1)
    lab = workflow_run.lab_config("3a")
    splits = ["test", "realistic"]
    cases = [c for split in splits for c in wf.load_cases(lab["subtask"], split)]
    rows = []
    for case in cases:
        for step in ("extract", "code"):
            messages = [{"role": "system", "content": lab[step + "_prompt"]}, {"role": "user", "content": case["input"]}]
            rows.append({"id": case["id"], "step": step, "deployment": identity["name"],
                         "request_sha256": wf.request_sha256(identity["name"], messages, cfg.openai_endpoint),
                         "output": json.dumps(case["fields"] if step == "extract" else {"code": case["gold_code"]}),
                         "error": None, "ts": now.timestamp(), "latency_seconds": 1,
                         "prompt_tokens": 1, "completion_tokens": 1})
    scored = wf.score_cases(cases, {(r["id"], r["step"]): r for r in rows}, lab["rules_module"],
                            extract_schema=lab["extract_schema"], code_labels=lab["code_labels"], minutes=lab["minutes"])
    evidence = tmp_path / "evidence/lab03a/base"
    cache = tmp_path / "outputs/lab03a/base/calls.jsonl"
    lines(cache, rows)
    lines(evidence / "cases.jsonl", [{k: v for k, v in r.items() if k != "gold_ticket"} for r in scored["rows"]])
    files = workflow_run.frozen_files(lab, splits)
    manifest = {"lab": "lab03a", "run": "base", "status": "measured", "splits": splits,
                "extract_deployment": identity["name"], "code_deployment": identity["name"],
                "hashes": {k: v for k, v in files.items() if not k.startswith(("prompts/", "schemas/"))},
                "prompts": {k: v for k, v in files.items() if k.startswith(("prompts/", "schemas/"))},
                "scoring_code": workflow_run.scoring_code(lab), "chat_options": wf.OPTIONS,
                "requests_sha256": hashlib.sha256("\n".join(sorted(r["request_sha256"] for r in rows)).encode()).hexdigest(),
                "cases_sha256": pipeline.digest(evidence / "cases.jsonl")}
    put(evidence / "summary.json", {"manifest": manifest, "summary": scored["summary"]})
    return cfg, identity, deadline, cache, rows, evidence


def test_actual_frozen_workflow_contract_passes(workflow_fixture):
    cfg, identity, deadline, _, _, _ = workflow_fixture
    result = pipeline.checked_workflow(cfg, "3a", identity, deadline)
    assert result["successful_unique_calls"] == 218 and result["call_errors"] == 0
    assert result["first_call_started_at"] == result["last_call_started_at"]
    assert "not response completion" in result["timestamp_basis"]


@pytest.mark.parametrize("change", ["missing", "duplicate", "deployment", "request", "old_creation", "call_error"])
def test_workflow_cache_defects_cannot_pass_gate(workflow_fixture, change):
    cfg, identity, deadline, cache, rows, _ = workflow_fixture
    if change == "missing":
        rows.pop()
    elif change == "duplicate":
        rows.append(deepcopy(rows[0]))
    elif change == "deployment":
        rows[0]["deployment"] = "fsi-lab00-other-fixture"
    elif change == "request":
        rows[0]["request_sha256"] = "different"
    elif change == "old_creation":
        rows[0]["ts"] = 1
    else:
        rows[0]["error"] = "call failed"
    lines(cache, rows)
    with pytest.raises(ValueError):
        pipeline.checked_workflow(cfg, "3a", identity, deadline)


@pytest.mark.parametrize("change", ["frozen_hash", "case_hash", "summary_error"])
def test_workflow_manifest_defects_cannot_pass_gate(workflow_fixture, change):
    cfg, identity, deadline, _, _, evidence = workflow_fixture
    source = pipeline.read(evidence / "summary.json")
    if change == "frozen_hash":
        source["manifest"]["hashes"]["a-extract/test.jsonl"] = "different"
    elif change == "case_hash":
        source["manifest"]["cases_sha256"] = "different"
    else:
        source["summary"]["test"]["call_errors"] = 1
    put(evidence / "summary.json", source)
    with pytest.raises(ValueError):
        pipeline.checked_workflow(cfg, "3a", identity, deadline)


@pytest.fixture
def pipeline_fixture(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "ROOT", tmp_path)
    monkeypatch.setattr(pipeline, "enabled", lambda: True)
    cfg = SimpleNamespace(account_resource_id="fixture-account", openai_endpoint="https://fixture.test/", azure_config_dir=None,
                          project_endpoint="https://fixture.test/project", subscription_id="fixture-subscription",
                          tenant_id="fixture-tenant", resource_group="fixture-rg", account_name="fixture-account",
                          project_name="fixture-project")
    monkeypatch.setattr("fsi_ft.config.Settings.load", lambda _: cfg)
    now = datetime.now(UTC)
    receipt = {"name": "fsi-lab01-base-fixture", "account_sha256": pipeline.live.account_hash(cfg),
               "created_at": now.isoformat(), "create_requested_at": now.isoformat(), "accepted_at": now.isoformat(),
               "request": {"sku": {"capacity": 1}}, "status": "ready", "max_accelerators": 1,
               "delete_by": (now + timedelta(hours=1)).isoformat()}
    args = SimpleNamespace(baseline_receipt=tmp_path / "outputs/base.json", public_receipt=tmp_path / "evidence/base.json",
                           journal=tmp_path / "outputs/pipeline.json", owner_task="T900", workflow_task="T901", baseline_already_started=True)
    put(args.baseline_receipt, receipt)
    identity = pipeline.receipt_identity(receipt, receipt["name"])
    order = []
    monkeypatch.setattr(pipeline, "wait_for_gate", lambda *a, **kw: order.append("gate") or {"identity": identity})
    monkeypatch.setattr(pipeline, "publish_gate", lambda *a: order.append("notice"))
    monkeypatch.setattr(pipeline, "release_compute_lease", lambda *a: order.append("release"))
    def clean(*a):
        order.append("cleanup")
        put(args.baseline_receipt, {**receipt, "status": "deleted"})
        return {"status": "deleted"}
    monkeypatch.setattr(pipeline, "cleanup_baseline", clean)
    def paths(pack):
        folder = tmp_path / "evidence" / pack
        return (tmp_path / "data" / pack, folder, tmp_path / "outputs" / pack, pack)
    monkeypatch.setattr(pipeline.live, "paths", paths)
    def submit(settings, pack):
        order.append("submit:" + pack)
        value = {"response": {"id": "job-" + pack}}
        put(paths(pack)[1] / "training-submit.json", value)
        return value
    monkeypatch.setattr(pipeline.live, "submit", submit)
    monkeypatch.setattr(pipeline.live, "checked_submit", lambda settings, pack: pipeline.read(paths(pack)[1] / "training-submit.json"))
    monkeypatch.setattr("labs.lab01.finalize.main", lambda: order.append("finalize"))
    return args, receipt, identity, order


def test_notice_cleanup_all_admissions_then_finalization_and_safe_restart(pipeline_fixture):
    args, _, _, order = pipeline_fixture
    pipeline.run_pipeline(args)
    assert order == ["gate", "notice", "cleanup", "release"] + ["submit:" + p for p in pipeline.live.PACKS] + ["finalize"]
    order.clear()
    pipeline.run_pipeline(args)
    assert order == ["notice", "release", "finalize"]


def test_unconfirmed_cleanup_never_submits(pipeline_fixture, monkeypatch):
    args, _, _, order = pipeline_fixture
    monkeypatch.setattr(pipeline, "cleanup_baseline", lambda *a: {"status": "deletion_requested"})
    with pytest.raises(RuntimeError, match="Closed baseline creation"):
        pipeline.run_pipeline(args)
    assert not any(x.startswith("submit:") for x in order)


def test_expired_incomplete_gate_never_waits_or_admits(pipeline_fixture, monkeypatch):
    args, receipt, identity, order = pipeline_fixture
    receipt["delete_by"] = (datetime.now(UTC) - timedelta(seconds=1)).isoformat()
    put(args.baseline_receipt, receipt)
    # Restore the real wait function; the pipeline fixture replaces it.
    import importlib
    actual = importlib.util.spec_from_file_location("pipeline_wait_fixture", pipeline.__file__)
    module = importlib.util.module_from_spec(actual)
    actual.loader.exec_module(module)
    monkeypatch.setattr(module, "enabled", lambda: True)
    with pytest.raises(RuntimeError, match="lifetime ended"):
        module.wait_for_gate(None, args.baseline_receipt, identity, sleep=lambda _: pytest.fail("slept past expiry"))
    assert order == []


def test_pending_notice_does_not_repost(tmp_path, monkeypatch):
    (tmp_path / ".agents/coord").mkdir(parents=True)
    monkeypatch.setattr(pipeline, "ROOT", tmp_path)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    state = {"gate": {}, "notices": {"T900": "pending"}}
    monkeypatch.setattr(pipeline.subprocess, "run", lambda *a, **k: pytest.fail("reposted unknown notice"))
    with pytest.raises(RuntimeError, match="unknown send outcome"):
        pipeline.publish_gate(state, tmp_path / "journal.json", "T900", "T901")


def test_transient_managed_receipt_lock_still_completes_gate(tmp_path, monkeypatch):
    from labs.lab00 import managed_base
    now = datetime.now(UTC)
    receipt = {"name": "fsi-lab01-base-fixture", "account_sha256": "fixture-account",
               "created_at": now.isoformat(), "create_requested_at": now.isoformat(), "accepted_at": now.isoformat(),
               "request": {"sku": {"capacity": 1}}, "status": "ready",
               "delete_by": (now + timedelta(hours=1)).isoformat()}
    path = tmp_path / "outputs/base.json"
    put(path, receipt)
    identity = pipeline.receipt_identity(receipt, receipt["name"])
    put(tmp_path / "evidence/lab01/baseline-complete.json", {
        "baseline_incarnation_sha256": pipeline.canonical_hash(identity), "admissions": "not_requested",
        "packs": list(pipeline.live.PACKS), "coding_sweeps": ["a-code", "b-code"]})
    monkeypatch.setattr(pipeline, "ROOT", tmp_path)
    monkeypatch.setattr(pipeline, "enabled", lambda: True)
    monkeypatch.setattr(pipeline, "checked_pattern_baselines", lambda *a: {"verified": True})
    monkeypatch.setattr(pipeline, "checked_workflow", lambda settings, lab, *a: {"lab": lab, "call_errors": 0})
    original = Path.read_text
    reads, pauses = [], []
    def locked_once(target, *args, **kwargs):
        if target == path:
            reads.append(target)
            if len(reads) == 1:
                raise PermissionError("lifecycle atomic replacement temporarily owns the receipt")
        return original(target, *args, **kwargs)
    monkeypatch.setattr(Path, "read_text", locked_once)
    monkeypatch.setattr(managed_base.time, "sleep", pauses.append)
    gate = pipeline.wait_for_gate(None, path, identity, sleep=lambda _: pytest.fail("complete gate should not need another poll"))
    assert gate["identity"] == identity and set(gate["workflows"]) == {"3a", "3b"}
    assert len(reads) == 3 and pauses == [.25]


@pytest.mark.parametrize("failure", [False, True])
def test_lease_release_is_best_effort_and_journalled_once(tmp_path, monkeypatch, failure):
    (tmp_path / ".agents/coord").mkdir(parents=True)
    monkeypatch.setattr(pipeline, "ROOT", tmp_path)
    import subprocess
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    calls = []
    def release(args, **kwargs):
        calls.append(args)
        if failure:
            raise subprocess.TimeoutExpired(args, 60)
        return SimpleNamespace(stdout='{"released": true}')
    monkeypatch.setattr(pipeline.subprocess, "run", release)
    state = {}
    journal = tmp_path / "journal.json"
    pipeline.release_compute_lease(state, journal, {"name": "fsi-lab01-base-fixture"})
    pipeline.release_compute_lease(state, journal, {"name": "fsi-lab01-base-fixture"})
    assert len(calls) == 1
    assert calls[0][-1] == "resource=compute:fsi-lab01-base-fixture"
    assert state["lease_release"]["status"] == ("release_command_failed_or_unknown" if failure else "release_command_succeeded")


def test_evaluation_only_batch_never_submits(tmp_path, monkeypatch):
    from labs.lab01 import batch
    monkeypatch.setattr(batch, "ROOT", tmp_path)
    monkeypatch.setattr(batch, "enabled", lambda: True)
    monkeypatch.setattr("fsi_ft.config.Settings.load", lambda _: SimpleNamespace())
    receipt = {"name": "fsi-lab01-base-fixture", "status": "ready", "account_sha256": "fixture",
               "created_at": "now", "create_requested_at": "now", "accepted_at": "now", "request": {"fixture": True}}
    path = tmp_path / "outputs/base.json"
    put(path, receipt)
    calls = []
    monkeypatch.setattr(batch, "evaluate", lambda *a: calls.append(a))
    # Preflight uses the main-run observations; require it before either coding sweep.
    monkeypatch.setattr(batch, "preflight_sweeps", lambda receipt_path, receipt: calls.append(("preflight", receipt_path)))
    monkeypatch.setattr(pipeline.live, "submit", lambda *a: pytest.fail("evaluation-only batch admitted training"))
    monkeypatch.setattr(batch.os, "chdir", lambda _: None)
    monkeypatch.setattr(batch.sys, "argv", ["batch", "baseline", "--no-submit", "--baseline-receipt", str(path)])
    batch.main()
    assert len(calls) == 7 and calls[4] == ("preflight", path)
    assert [call[0] for call in calls[:4]] == list(batch.PACKS)
    assert [call[0] for call in calls[5:]] == ["a-code", "b-code"]
    assert all("--sweep" in call[-1] for call in calls[5:])
    complete = pipeline.read(tmp_path / "evidence/lab01/baseline-complete.json")
    assert complete["admissions"] == "not_requested"
    assert complete["baseline_incarnation_sha256"] == pipeline.canonical_hash(pipeline.receipt_identity(receipt, receipt["name"]))


@pytest.fixture
def pattern_runs(monkeypatch):
    """The lower-level validator supplies complete runs; exercise the gate's binding."""
    identity = {"name": "fsi-lab01-base-fixture", "created_at": "2026-12-11T08:00:00Z"}
    runs = {}
    for pack in pipeline.live.PACKS:
        rows = [{"split": split} for split in ("val", "test", "realistic")]
        if pack.endswith("code"):
            rows.append({"split": "sweep/full"})
        runs[pack] = {
            "contract": {"deployment": identity["name"],
                         "incarnation_sha256": pipeline.canonical_hash(identity)},
            "data_sha256": "frozen-" + pack,
            "rows": rows,
        }
    monkeypatch.setattr(pipeline.live, "checked_baseline", lambda settings, pack: runs[pack])
    return identity, runs


def test_pattern_gate_accepts_all_matching_runs_and_saves_contract_hashes(pattern_runs):
    identity, runs = pattern_runs
    receipt = pipeline.checked_pattern_baselines(None, identity)
    assert set(receipt) == set(pipeline.live.PACKS)
    for pack in pipeline.live.PACKS:
        assert receipt[pack] == {"rows": len(runs[pack]["rows"]),
                                 "data_sha256": "frozen-" + pack,
                                 "contract_sha256": pipeline.canonical_hash(runs[pack]["contract"])}


@pytest.mark.parametrize("change", ["deployment", "incarnation", "a-code-sweep", "b-code-sweep"])
def test_pattern_gate_rejects_other_creation_or_missing_coding_sweeps(pattern_runs, change):
    identity, runs = pattern_runs
    if change == "deployment":
        runs["a-extract"]["contract"]["deployment"] = "fsi-lab01-base-other"
        expected = "another managed deployment creation"
    elif change == "incarnation":
        runs["b-extract"]["contract"]["incarnation_sha256"] = pipeline.canonical_hash(
            {**identity, "created_at": "2026-12-10T08:00:00Z"})
        expected = "another managed deployment creation"
    else:
        runs[change.removesuffix("-sweep")]["rows"].pop()
        expected = "no completed label-space sweep"
    with pytest.raises(ValueError, match=expected):
        pipeline.checked_pattern_baselines(None, identity)


@pytest.mark.parametrize("changed_field", ["created_at", "account_sha256"])
def test_owned_cleanup_rejects_changed_identity_before_deletion(tmp_path, monkeypatch, changed_field):
    now = datetime.now(UTC).isoformat()
    receipt = {"name": "fsi-lab01-base-fixture", "account_sha256": "fixture-account",
               "created_at": now, "create_requested_at": now, "accepted_at": now,
               "request": {"sku": {"capacity": 1}}, "status": "ready", "max_accelerators": 1}
    identity = pipeline.receipt_identity(receipt, receipt["name"])
    args = SimpleNamespace(baseline_receipt=tmp_path / "outputs/base.json",
                           public_receipt=tmp_path / "evidence/base.json", owner_task="T900")
    # Simulate replacement after the gate binds the original creation, before cleanup starts.
    replacement = {**receipt, changed_field: "2026-12-10T08:00:00Z" if changed_field == "created_at"
                   else "different-fixture-account"}
    put(args.baseline_receipt, replacement)
    unchanged_bytes = args.baseline_receipt.read_bytes()
    calls = []
    monkeypatch.setattr(pipeline, "enabled", lambda: True)
    monkeypatch.setattr(pipeline.subprocess, "run", lambda *a, **kw: calls.append((a, kw)))

    with pytest.raises(RuntimeError, match="changed before deletion; no cleanup authorized"):
        pipeline.cleanup_baseline(args, identity)

    assert calls == []
    assert args.baseline_receipt.read_bytes() == unchanged_bytes
    assert not args.public_receipt.exists()


@pytest.mark.parametrize("outcome", ["deleted", "already_absent", "changed_identity", "deleting", "ready"])
def test_owned_cleanup_checks_the_returned_creation_and_terminal_status(tmp_path, monkeypatch, outcome):
    now = datetime.now(UTC).isoformat()
    receipt = {"name": "fsi-lab01-base-fixture", "account_sha256": "fixture-account",
               "created_at": now, "create_requested_at": now, "accepted_at": now,
               "request": {"sku": {"capacity": 1}}, "status": "ready", "max_accelerators": 1}
    args = SimpleNamespace(baseline_receipt=tmp_path / "outputs/base.json",
                           public_receipt=tmp_path / "evidence/base.json", owner_task="T900")
    put(args.baseline_receipt, receipt)
    identity = pipeline.receipt_identity(receipt, receipt["name"])
    calls = []

    def delete(command, **kwargs):
        calls.append(command)
        after = {**receipt, "status": outcome, "deleted_at": now}
        if outcome == "changed_identity":
            after.update(status="deleted", created_at="2026-12-10T08:00:00Z")
        put(args.baseline_receipt, after)

    monkeypatch.setattr(pipeline, "enabled", lambda: True)
    monkeypatch.setattr(pipeline.subprocess, "run", delete)
    if outcome in {"deleted", "already_absent"}:
        result = pipeline.cleanup_baseline(args, identity)
        assert result["status"] == outcome and result["deleted_at"] == now
    else:
        with pytest.raises(RuntimeError, match="cleanup is not confirmed"):
            pipeline.cleanup_baseline(args, identity)
    assert len(calls) == 1
    assert calls[0] == [pipeline.sys.executable, "-m", "labs.lab00.managed_base", "delete",
                        "--name", receipt["name"], "--owner-task", "T900",
                        "--receipt", str(args.baseline_receipt), "--public-receipt", str(args.public_receipt),
                        "--max-accelerators", "1"]


def test_resume_after_second_admission_receipt_checks_saved_jobs_and_submits_only_remaining(pipeline_fixture, monkeypatch):
    args, _, _, order = pipeline_fixture
    packs = pipeline.live.PACKS
    original_save = pipeline.save
    crashed = False

    def interrupted_save(path, state, *a, **kw):
        nonlocal crashed
        if path == args.journal and set(state.get("admitted", {})) == set(packs[:2]) and not crashed:
            crashed = True
            raise OSError("crash after second training receipt, before pipeline journal")
        return original_save(path, state, *a, **kw)

    monkeypatch.setattr(pipeline, "save", interrupted_save)
    with pytest.raises(OSError, match="after second training receipt"):
        pipeline.run_pipeline(args)
    assert [item for item in order if item.startswith("submit:")] == ["submit:" + p for p in packs[:2]]
    assert "finalize" not in order
    assert set(pipeline.read(args.journal)["admitted"]) == {packs[0]}
    assert all((pipeline.live.paths(p)[1] / "training-submit.json").is_file() for p in packs[:2])

    checked = []
    def check_saved(settings, pack):
        checked.append(pack)
        return pipeline.read(pipeline.live.paths(pack)[1] / "training-submit.json")

    monkeypatch.setattr(pipeline.live, "checked_submit", check_saved)
    order.clear()
    pipeline.run_pipeline(args)
    assert checked == list(packs[:2])
    assert [item for item in order if item.startswith("submit:")] == ["submit:" + p for p in packs[2:]]
    assert "gate" not in order and "cleanup" not in order
    assert order[-1] == "finalize"
    saved = pipeline.read(args.journal)
    assert saved["admitted"] == {p: "job-" + p for p in packs}
    assert saved["phase"] == "rendered_review_required"
