"""Serving ownership, bounded cleanup, and one frozen first response per case."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import threading
from types import SimpleNamespace

import pytest

from labs.lab04 import finish_t75 as finish
from labs.lab04 import run_cloud


@pytest.fixture
def lab(tmp_path, monkeypatch):
    run = finish.run
    originals = [json.loads(line) for line in (run.DATA / "train.jsonl").read_text(encoding="utf-8").splitlines()][:2]
    for index, row in enumerate(originals):
        row["id"] = f"case{index + 1}"
    root = tmp_path / "repo"
    local, public, data = root / "outputs", root / "evidence", root / "data"
    for directory in (local, public, data, root / "labs/lab04"):
        directory.mkdir(parents=True, exist_ok=True)
    (root / "labs/lab04/grader.py").write_text("fixture source fingerprint", encoding="utf-8")
    (data / "test.jsonl").write_text("\n".join(json.dumps(row) for row in originals) + "\n", encoding="utf-8")
    spec = {"model": {"format": "Microsoft", "model_id": "MAI-Test", "version": "1"}}
    (local / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
    # Each fixture supplies its own real spec hash and independent guard proof.
    # A fixed wall clock keeps the admission and original-expiry assertions exact.
    clock = [1000.0]
    monkeypatch.setattr(finish.time, "time", lambda: clock[0])
    guard = {"source": "scheduled", "heartbeat": clock[0], "status": "ready_no_job",
             "spec_sha256": hashlib.sha256((local / "spec.json").read_bytes()).hexdigest()}
    (local / "guard-scheduled.json").write_text(json.dumps(guard), encoding="utf-8")
    for name, value in (("ROOT", root), ("LOCAL", local), ("PUBLIC", public), ("DATA", data), ("RUN_KEY", "t75")):
        monkeypatch.setattr(run, name, value)
    monkeypatch.setattr(run_cloud, "LOCAL", root / "locks")
    monkeypatch.setattr(run, "context", lambda settings: "context")
    monkeypatch.setattr(finish, "frozen", lambda: {})
    monkeypatch.setattr(finish, "enabled", lambda: None)
    monkeypatch.setattr(run, "live_client", lambda *args, **kwargs: nullcontext(SimpleNamespace()))
    receipts = {}
    monkeypatch.setattr(run, "receipt", lambda name, value, settings: receipts.__setitem__(name, deepcopy(value)))
    resources = []
    import fsi_ft.cleanup
    monkeypatch.setattr(fsi_ft.cleanup, "record_resource", lambda *args, **kwargs: resources.append((args, kwargs)))
    monkeypatch.setattr(fsi_ft.cleanup, "read_registry", lambda: [])
    return SimpleNamespace(root=root, local=local, public=public, data=data, records=originals,
                           receipts=receipts, resources=resources, clock=clock,
                           settings=SimpleNamespace(frontier_deployment="frontier-reference"))


def row_for(name="fsi-lab04-tuned-t75a-globalstandard", **changes):
    return {"name": name, "model": "MAI-Test-1.ft-result", "sku": "GlobalStandard", "status": "pending",
            "started_epoch": 1000, "delete_at": 4000, "absolute_expiry": 4600,
            "request": {"properties": {"model": {"format": "Microsoft", "name": "MAI-Test-1.ft-result"}}},
            **changes}


def remote_for(row, **changes):
    return {"name": row["name"], "tags": {"workshop": "fsi-ft", "owner_task": "T75"},
            "sku": {"name": row["sku"]}, "properties": {"model": {"name": row["model"], "format": "Microsoft", "version": "1"},
            "provisioningState": "Succeeded"}, **changes}


def journal(lab, rows, context="context"):
    (lab.local / "deployments.json").write_text(json.dumps({"context_sha256": context, "rows": rows}), encoding="utf-8")


def response(code, value=None):
    return {"status_code": code, "response": value or {}}


@pytest.mark.parametrize("change", ["name", "model", "sku", "owner", "workshop"])
def test_cleanup_never_deletes_mismatched_resource(lab, monkeypatch, change):
    row = row_for()
    journal(lab, [row])
    remote = remote_for(row)
    if change == "name": remote["name"] = "another"
    elif change == "model": remote["properties"]["model"]["name"] = "another"
    elif change == "sku": remote["sku"]["name"] = "another"
    elif change == "owner": remote["tags"]["owner_task"] = "T99"
    else: remote["tags"]["workshop"] = "another"
    methods = []
    def arm(settings, credential, method, path, body=None):
        methods.append(method)
        return response(200, remote)
    monkeypatch.setattr(finish.run, "arm", arm)
    with pytest.raises(ValueError, match="ownership"):
        finish.delete_owned(lab.settings, None, row)
    assert methods == ["GET"]


def test_guard_rejects_other_environment_before_any_arm_call(lab, monkeypatch):
    journal(lab, [row_for()], context="other")
    monkeypatch.setattr(finish.run, "arm", lambda *a, **k: pytest.fail("Wrong-environment ARM call"))
    with pytest.raises(ValueError, match="another environment"):
        finish.guard_deployments(lab.settings, None, force=True)


def test_no_deployment_journal_cleanup_is_a_safe_noop(lab, monkeypatch):
    monkeypatch.setattr(finish.run, "arm", lambda *a, **k: pytest.fail("No deployment needs Azure cleanup"))
    assert finish.guard_deployments(lab.settings, None, force=True) == []


@pytest.mark.parametrize("invalid", ["stale_at_360_seconds", "future_heartbeat", "wrong_spec", "missing"])
def test_new_deployment_requires_fresh_matching_scheduled_guard_before_put(lab, monkeypatch, invalid):
    path = lab.local / "guard-scheduled.json"
    guard = json.loads(path.read_text(encoding="utf-8"))
    if invalid == "missing":
        path.unlink()
    else:
        if invalid == "stale_at_360_seconds":
            guard["heartbeat"] = lab.clock[0] - 360
        elif invalid == "future_heartbeat":
            guard["heartbeat"] = lab.clock[0] + 1
        else:
            guard["spec_sha256"] = "a different immutable run"
        path.write_text(json.dumps(guard), encoding="utf-8")
    monkeypatch.setattr(finish.run, "arm", lambda *a, **k: pytest.fail("Azure request before guard admission"))
    with pytest.raises((ValueError, FileNotFoundError)):
        finish.deploy(lab.settings, None, "MAI-Test-1.ft-result", {"name": "GlobalStandard"})
    assert not lab.resources
    assert not (lab.local / "deployments.json").exists()


def test_malformed_inventory_cannot_admit_a_new_deployment(lab, monkeypatch):
    requests = []
    def arm(settings, credential, method, path, body=None):
        requests.append((method, path))
        return response(200, {"unexpected": "not a deployment inventory"})
    monkeypatch.setattr(finish.run, "arm", arm)
    with pytest.raises(ValueError, match="name is unused"):
        finish.deploy(lab.settings, None, "MAI-Test-1.ft-result", {"name": "GlobalStandard"})
    assert requests == [("GET", "/deployments")]
    assert not lab.resources
    assert not (lab.local / "deployments.json").exists()


def test_pending_put_is_never_replayed_after_ambiguous_timeout(lab, monkeypatch):
    requests = []
    def arm(settings, credential, method, path, body=None):
        requests.append((method, path))
        if path == "/deployments":
            return response(200, {"value": []})
        if method == "PUT":
            # Intent and named resource ownership exist before mutation.
            assert finish.deployment_journal()["rows"][0]["status"] == "pending"
            assert lab.resources
            raise TimeoutError("response lost after create")
        return response(404, {"error": {"code": "DeploymentNotFound"}})
    monkeypatch.setattr(finish.run, "arm", arm)
    with pytest.raises(TimeoutError):
        finish.deploy(lab.settings, None, "MAI-Test-1.ft-result", {"name": "GlobalStandard"})
    with pytest.raises(RuntimeError, match="unknown outcome"):
        finish.deploy(lab.settings, None, "MAI-Test-1.ft-result", {"name": "GlobalStandard"})
    assert sum(method == "PUT" for method, _ in requests) == 1


def test_unknown_put_absence_does_not_abandon_a_late_appearing_deployment(lab, monkeypatch):
    clock = [1000.0]
    monkeypatch.setattr(finish.time, "time", lambda: clock[0])
    visible = [False]
    methods = []
    def arm(settings, credential, method, path, body=None):
        methods.append(method)
        rows = finish.deployment_journal()["rows"]
        owned = remote_for(rows[0]) if rows else None
        if path == "/deployments":
            return response(200, {"value": [owned] if visible[0] else []})
        if method == "PUT":
            raise TimeoutError("Create may still be accepted asynchronously")
        if method == "DELETE":
            visible[0] = False
            return response(202)
        return response(200, owned) if visible[0] else response(404, {"error": {"code": "DeploymentNotFound"}})
    monkeypatch.setattr(finish.run, "arm", arm)
    with pytest.raises(TimeoutError):
        finish.deploy(lab.settings, None, "MAI-Test-1.ft-result", {"name": "GlobalStandard"})
    finish.guard_deployments(lab.settings, None, force=True)
    row = finish.deployment_journal()["rows"][0]
    assert row["status"] not in {"deleted", "already_absent", "rejected"}
    visible[0] = True
    clock[0] = row["delete_at"] + 1
    finish.guard_deployments(lab.settings, None)
    assert methods.count("PUT") == 1
    assert methods.count("DELETE") == 1
    assert finish.deployment_journal()["rows"][0]["status"] == "deleted"


def test_accepted_deployment_has_fifty_minute_cancel_and_one_hour_expiry(lab, monkeypatch):
    monkeypatch.setattr(finish.time, "time", lambda: 1000.0)
    def arm(settings, credential, method, path, body=None):
        if path == "/deployments":
            return response(200, {"value": []})
        if method == "PUT":
            return response(202)
        return response(200, remote_for(finish.deployment_journal()["rows"][0]))
    monkeypatch.setattr(finish.run, "arm", arm)
    result = finish.deploy(lab.settings, None, "MAI-Test-1.ft-result", {"name": "GlobalStandard"})
    assert result["properties"]["provisioningState"] == "Succeeded"
    row = finish.deployment_journal()["rows"][0]
    assert row["delete_at"] == 1000 + 50 * 60
    assert row["absolute_expiry"] == 1000 + 60 * 60
    assert lab.resources[0][1]["owner_task"] == "T75"


def test_guard_cleans_due_serving_even_after_training_terminal(lab, monkeypatch):
    due = row_for()
    later = row_for(name="fsi-lab04-tuned-t75a-developertier", delete_at=6000)
    gone = row_for(name="fsi-lab04-tuned-t75a-done", status="deleted")
    journal(lab, [due, later, gone])
    monkeypatch.setattr(finish.time, "time", lambda: 4000)
    deleted = []
    monkeypatch.setattr(finish, "delete_owned", lambda settings, credential, row: deleted.append(row["name"]))
    finish.guard_deployments(lab.settings, None)
    assert deleted == [due["name"]]
    # The hook must run even when the cloud job is already terminal.
    monkeypatch.setattr(finish, "guard_deployments", lambda *a, **k: deleted.append("hook"))
    monkeypatch.setattr(finish.run, "exact_job", lambda *a: {"id": "ftjob-test", "status": "succeeded", "created_at": 1})
    monkeypatch.setattr(finish.run, "collect", lambda *a: None)
    finish.run.guard_once(lab.settings, None)
    assert deleted[-1] == "hook"


def test_scope_404_after_delete_is_not_confirmed_absence(lab, monkeypatch):
    row = row_for()
    journal(lab, [row])
    deletion_sent = False
    def arm(settings, credential, method, path, body=None):
        nonlocal deletion_sent
        if path == "/deployments":
            return response(503)
        if method == "DELETE":
            deletion_sent = True
            return response(202)
        if deletion_sent:
            return response(404, {"error": {"code": "ResourceGroupNotFound"}})
        return response(200, remote_for(row))
    monkeypatch.setattr(finish.run, "arm", arm)
    with pytest.raises((ValueError, RuntimeError), match="absence|scope|confirm|inventory"):
        finish.delete_owned(lab.settings, None, row)
    assert finish.deployment_journal()["rows"][0]["status"] != "deleted"


def terminal_setup(lab, monkeypatch):
    monkeypatch.setattr(finish.run, "exact_job", lambda *a: {
        "id": "ftjob-test", "status": "succeeded", "fine_tuned_model": "MAI-Test-1.ft-result"})
    monkeypatch.setattr(finish.run, "collect", lambda *a: None)
    catalog = {"value": [{"name": "MAI-Test", "version": "1", "skus": [
        {"name": "DeveloperTier", "usageName": "MAI-Test-finetune"},
        {"name": "GlobalStandard", "usageName": "MAI-Test-finetune"},
        {"name": "BaseOnly", "usageName": "MAI-Test"}]}]}
    monkeypatch.setattr(finish.run, "arm", lambda *a, **k: response(200, catalog))
    monkeypatch.setattr(finish, "guard_deployments", lambda *a, **k: [])


def test_global_standard_precedes_only_advertised_tuned_alternatives(lab, monkeypatch):
    terminal_setup(lab, monkeypatch)
    attempted = []
    monkeypatch.setattr(finish, "deploy", lambda settings, credential, model, sku: attempted.append(sku["name"]))
    result = finish.finish(lab.settings, None)
    assert attempted == ["GlobalStandard", "DeveloperTier"]
    assert result["status"] == "all_advertised_tuned_skus_rejected_or_unready"


def test_finished_scoring_rerun_does_not_create_alternative_deployment(lab, monkeypatch):
    terminal_setup(lab, monkeypatch)
    journal(lab, [row_for(status="deleted")])
    previous = {"status": "scored", "job_id": "ftjob-test", "final_model": "MAI-Test-1.ft-result",
                "attempts": [{"sku": "GlobalStandard", "ready": True}],
                "tuned": {"items": 20}, "frontier": {"items": 20}, "cleanup": []}
    (lab.public / "serving-outcome.json").write_text(json.dumps(previous), encoding="utf-8")
    monkeypatch.setattr(finish, "deploy", lambda *a, **k: pytest.fail("Paid deployment after completed serving"))
    result = finish.finish(lab.settings, None)
    assert result["status"] == "scored"


def scoring_setup(lab, monkeypatch, *, failure=False):
    import fsi_ft.clients
    called = []
    def chat(settings, deployment, messages, **kwargs):
        called.append(messages)
        if failure:
            raise TimeoutError("unknown response")
        item = next(row for row in lab.records if row["messages"] == messages)
        return SimpleNamespace(to_dict=lambda: {"output": item["reference_code"], "latency_seconds": 0.1,
            "prompt_tokens": 10, "completion_tokens": 10, "total_tokens": 20})
    monkeypatch.setattr(fsi_ft.clients, "chat", chat)
    return called, remote_for(row_for())


def test_score_reuses_first_response_and_never_resamples_known_request_error(lab, monkeypatch):
    called, deployment = scoring_setup(lab, monkeypatch, failure=True)
    first = finish.score(lab.settings, None, "tuned", deployment)
    second = finish.score(lab.settings, None, "tuned", deployment)
    assert len(called) == len(lab.records)
    assert first == second == {"items": 2, "passed": 0, "request_errors": 2}
    assert all(row["request_error"]["type"] == "TimeoutError" for row in lab.receipts["tuned.json"]["rows"])


def test_pending_case_prevents_resampling_after_process_loss(lab, monkeypatch):
    called, deployment = scoring_setup(lab, monkeypatch)
    finish.score(lab.settings, None, "tuned", deployment)
    cache = lab.local / "evaluations/tuned/case1.json"
    value = json.loads(cache.read_text())
    value["status"] = "pending"
    cache.write_text(json.dumps(value), encoding="utf-8")
    with pytest.raises(RuntimeError, match="unknown|resample"):
        finish.score(lab.settings, None, "tuned", deployment)
    assert len(called) == 2


@pytest.mark.parametrize("field,value", [("id", "different-case"), ("request_sha256", "wrong"), ("status", "invented")])
def test_reused_case_must_match_exact_request_and_case(lab, monkeypatch, field, value):
    called, deployment = scoring_setup(lab, monkeypatch)
    finish.score(lab.settings, None, "tuned", deployment)
    cache = lab.local / "evaluations/tuned/case1.json"
    envelope = json.loads(cache.read_text())
    envelope[field] = value
    cache.write_text(json.dumps(envelope), encoding="utf-8")
    with pytest.raises(ValueError):
        finish.score(lab.settings, None, "tuned", deployment)
    assert len(called) == 2


def test_two_scoring_workers_cannot_issue_two_first_calls(lab, monkeypatch):
    called, deployment = scoring_setup(lab, monkeypatch)
    original_exists = Path.exists
    barrier = threading.Barrier(2)
    def synchronized_exists(path):
        present = original_exists(path)
        if path.name == "case1.json" and not present:
            try:
                barrier.wait(timeout=2)
            except threading.BrokenBarrierError:
                pass  # A serialized scorer correctly prevents a second entrant.
        return present
    monkeypatch.setattr(Path, "exists", synchronized_exists)
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(finish.score, lab.settings, None, "tuned", deployment) for _ in range(2)]
        results = [job.result(timeout=10) for job in jobs]
    assert len(called) == len(lab.records)
    assert results[0] == results[1] == {"items": 2, "passed": 2, "request_errors": 0}
