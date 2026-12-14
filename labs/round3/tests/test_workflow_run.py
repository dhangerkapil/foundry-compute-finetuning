"""Live-driver wiring with isolated synthetic files and fake cloud boundaries."""
from contextlib import contextmanager, nullcontext
from copy import deepcopy
from dataclasses import replace
from datetime import UTC, datetime, timedelta
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from fsi_ft.config import Settings
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.round2 import infer
from labs.round3 import evaluate, workflow_run as runner


@pytest.fixture
def world(tmp_path, monkeypatch):
    root = tmp_path
    settings = {name: Settings(project_endpoint="https://example.test/project", openai_endpoint=f"https://{account}.openai.azure.com",
        subscription_id="subscription-test", tenant_id="tenant-test", resource_group="fixture-group",
        account_name=account, project_name="fixture-project", location="test-region")
        for name, account in ((".env", "account-a"), (".env.round3-secondary", "account-b"))}
    environments = {"extract": ".env", "code": ".env.round3-secondary"}
    models = {}
    for step, env in environments.items():
        setting = settings[env]
        identity = {"deployment": "fsi-fixture-" + step,
            "model": {"name": "fixture-model", "version": "1", "format": "OpenAI-OSS"},
            "created_at": "2026-01-01T00:00:00Z",
            "account_sha256": hashlib.sha256(setting.account_resource_id.encode()).hexdigest(),
            "endpoint_sha256": canonical_hash(setting.openai_endpoint), "tenant_sha256": canonical_hash(setting.tenant_id),
            "rate_limits": [{"key": "request", "count": 600, "renewalPeriod": 60},
                            {"key": "token", "count": 6_000_000, "renewalPeriod": 60}]}
        models[step] = {"identity": identity, "options": {"max_completion_tokens": 16},
            "lifecycle": {"kind": "round3.measurement_host", "operation_id": "fixture-" + step},
            "delete_by": "2030-01-01T00:00:00Z"}
    plan = {"id": "workflow-live-fixture", "lab": "3B", "role": "round3", "models": models}
    local, public = runner.sequential.locations(plan["id"], root=root)
    evaluate.write_candidate(public / "plan.json", plan)
    plan_reference = {"path": (public / "plan.json").relative_to(root).as_posix(), "sha256": hash_file(public / "plan.json")}
    source = "labs/round3/workflow_run.py"
    (root / source).parent.mkdir(parents=True, exist_ok=True)
    (root / source).write_bytes(b"# isolated driver source\n")
    (root / runner.PRICE_PATH).parent.mkdir(parents=True, exist_ok=True)
    (root / runner.PRICE_PATH).write_text("{}", encoding="utf-8")
    monkeypatch.setattr(runner, "SOURCES", (source,))
    monkeypatch.setattr(runner, "LOADED_SOURCES", {source: hash_file(root / source)})
    commits, events, calls, pacing_paths, managed_counts = [], [], [], [], []
    monkeypatch.setattr(runner.workflow_gold, "_committed", lambda root, path, raw: commits.append(path))
    monkeypatch.setattr(runner, "_settings", lambda name, root: settings[name])
    cleanup_contract = runner._cleanup_contract
    monkeypatch.setattr(runner, "_cleanup_contract", lambda model, root: (300, []))
    monkeypatch.setattr(runner, "_plan", lambda reference, phase, root: deepcopy(plan))
    monkeypatch.setattr(runner, "enabled", lambda root: events.append("enabled"))
    loaded = {"rows": [{"record": {"id": "fixture-1", "subtask": "settlement"}}]}
    def cases(*args):
        events.append("gold")
        return deepcopy(loaded)
    monkeypatch.setattr(runner, "_cases", cases)
    def identity(setting, model, pack, role, *, root):
        events.append(("ready", setting.account_name, pack, role, model["serving"]))
        return deepcopy(model["identity"])
    monkeypatch.setattr(runner.heldout_capture, "lifecycle_identity", identity)
    monkeypatch.setattr(runner.managed_owner, "capture_preflight", lambda model, count, **kwargs: managed_counts.append(count))
    monkeypatch.setattr(runner, "public_safe", lambda value, setting: events.append(("scan", setting.account_name)))
    original_pacer = infer.QuotaPacer
    state = SimpleNamespace(on_pace=None, engine_extra_bytes=0, transports_raise=False)
    class Pacer(original_pacer):
        def __init__(self, limits, path):
            super().__init__(limits, path)
            pacing_paths.append(path)
        def acquire(self, request):
            events.append("pace")
            if state.on_pace:
                state.on_pace()
    monkeypatch.setattr(infer, "QuotaPacer", Pacer)
    class Client:
        max_retries = 0
        def __init__(self, account): self.account = account
        def with_options(self, **options):
            assert options == {"timeout": 120, "max_retries": 0}
            return self
    @contextmanager
    def client_context(setting):
        events.append(("client", setting.account_name))
        yield Client(setting.account_name)
    monkeypatch.setattr(runner.managed_transport, "client_context", client_context)
    def dispatch(client, request):
        if state.transports_raise:
            raise infer.PendingInferenceError("fixture uncertain first dispatch")
        calls.append((client.account, deepcopy(request)))
        return {"output": "{}", "error": None, "attempts": 1, "sdk_max_retries": 0,
                "prompt_tokens": 10, "completion_tokens": 5}
    monkeypatch.setattr(infer, "_capture", dispatch)
    def engine(reference, *, root, ready, before_request, call, public_check):
        for sample in (0, 1):
            for step in ("extract", "code"):
                model = deepcopy(plan["models"][step])
                request = {"messages": [{"role": "user", "content": "Synthetic fixture " + "x" * state.engine_extra_bytes}],
                           "options": deepcopy(model["options"])}
                before_request(step, request, model)
                ready(step, model)
                response = call(step, {**request, "deployment": model["identity"]["deployment"]})
                assert response["attempts"] == 1 and response["sdk_max_retries"] == 0
                public_check(response)
        result = {"complete": True}
        evaluate.write_candidate(public / "result.json", result)
        return result
    monkeypatch.setattr(runner.sequential, "capture_validation", engine)
    monkeypatch.setattr(runner.sealed, "capture", engine)
    account = runner._account
    monkeypatch.setattr(runner, "_account", lambda *args, **kwargs: {})
    monkeypatch.setattr(runner, "resource_lock", lambda *args: nullcontext())
    def prepare(phase="validation", **kwargs):
        requests = kwargs.pop("requests_per_step", 2)
        value = runner.prepare(plan_reference, phase, environments, requests_per_step=requests,
            message_bytes_ceiling=1000, root=root, **kwargs)
        return value, runner.publish(value, root=root)
    return SimpleNamespace(root=root, settings=settings, environments=environments, plan=plan,
        plan_reference=plan_reference, models=models, loaded=loaded, source=source, commits=commits,
        events=events, calls=calls, local=local, public=public, pacing_paths=pacing_paths,
        managed_counts=managed_counts, state=state, prepare=prepare, account=account,
        cleanup_contract=cleanup_contract)


def test_prepare_is_metadata_only_and_binds_driver_settings_and_price(world):
    value, reference = world.prepare("sealed")
    assert "gold" not in world.events and not world.calls
    assert value["source_hashes"] == {world.source: hash_file(world.root / world.source)}
    assert value["settings_sha256"]["extract"] != value["settings_sha256"]["code"]
    admitted, _ = runner.admit(reference, root=world.root)
    assert admitted == value and reference["path"] in world.commits


@pytest.mark.parametrize("phase", ["validation", "sealed"])
def test_live_wiring_keeps_two_samples_and_distinct_mapped_settings(world, phase):
    _, reference = world.prepare(phase)
    result = runner.capture(reference, root=world.root)
    assert result["complete"] and len(world.calls) == 4
    assert [account for account, _ in world.calls] == ["account-a", "account-b"] * 2
    assert world.events.index("gold") < next(i for i, event in enumerate(world.events) if isinstance(event, tuple) and event[0] == "ready")
    assert {event[1] for event in world.events if isinstance(event, tuple) and event[0] == "scan"} == {"account-a", "account-b"}


def test_uncommitted_operation_stops_before_gold_or_cloud(world, monkeypatch):
    _, reference = world.prepare()
    def deny(root, path, raw):
        if path == reference["path"]: raise ValueError("uncommitted operation")
    monkeypatch.setattr(runner.workflow_gold, "_committed", deny)
    with pytest.raises(ValueError, match="uncommitted"):
        runner.capture(reference, root=world.root)
    assert "gold" not in world.events and not world.calls


@pytest.mark.parametrize("change", ["source", "price", "settings", "plan"])
def test_changed_operation_dependencies_stop_before_dispatch(world, change):
    _, reference = world.prepare()
    if change == "settings":
        world.settings[".env"] = replace(world.settings[".env"], account_name="changed-fixture")
    else:
        name = {"source": world.source, "price": runner.PRICE_PATH, "plan": world.plan_reference["path"]}[change]
        (world.root / name).write_bytes(b"changed")
    with pytest.raises(ValueError):
        runner.capture(reference, root=world.root)
    assert not world.calls and not any(isinstance(e, tuple) and e[0] == "client" for e in world.events)


def test_missing_gold_stops_before_lifecycle_or_client(world, monkeypatch):
    _, reference = world.prepare()
    monkeypatch.setattr(runner, "_cases", lambda *args: (_ for _ in ()).throw(FileNotFoundError("gold absent")))
    with pytest.raises(FileNotFoundError): runner.capture(reference, root=world.root)
    assert not any(isinstance(e, tuple) and e[0] in {"ready", "client"} for e in world.events)


def test_unready_host_stops_before_client_or_dispatch(world, monkeypatch):
    _, reference = world.prepare()
    monkeypatch.setattr(runner.heldout_capture, "lifecycle_identity", lambda *args, **kwargs: (_ for _ in ()).throw(ValueError("owner absent")))
    with pytest.raises(ValueError, match="owner absent"): runner.capture(reference, root=world.root)
    assert not world.calls and not any(isinstance(e, tuple) and e[0] == "client" for e in world.events)


def test_missing_quota_is_not_replaced_by_an_unpaced_transport(world):
    world.models["code"]["identity"]["rate_limits"] = []
    with pytest.raises(ValueError, match="quota omits"): world.prepare()
    assert not world.calls


def test_wrong_request_count_stops_before_live_lifecycle(world):
    _, reference = world.prepare()
    world.loaded["rows"] *= 2
    with pytest.raises(ValueError, match="request count"): runner.capture(reference, root=world.root)
    assert not any(isinstance(e, tuple) and e[0] == "ready" for e in world.events)


def test_actual_request_byte_ceiling_is_enforced_before_transport(world):
    _, reference = world.prepare()
    world.state.engine_extra_bytes = 2000
    with pytest.raises(ValueError, match="input-byte ceiling"): runner.capture(reference, root=world.root)
    assert not world.calls


def test_source_mutation_while_pacing_stops_before_transport(world):
    _, reference = world.prepare()
    world.state.on_pace = lambda: (world.root / world.source).write_bytes(b"changed while pacing")
    with pytest.raises(ValueError, match="changed before dispatch"): runner.capture(reference, root=world.root)
    assert not world.calls


def test_source_mutation_during_live_identity_lookup_stops_before_transport(world, monkeypatch):
    _, reference = world.prepare()
    def changed(setting, model, pack, role, **kwargs):
        (world.root / world.source).write_bytes(b"changed during identity lookup")
        return model["identity"]
    monkeypatch.setattr(runner.heldout_capture, "lifecycle_identity", changed)
    with pytest.raises(ValueError, match="changed before dispatch"):
        runner.capture(reference, root=world.root)
    assert not world.calls


def test_short_lifetime_fails_preflight_before_client(world):
    world.models["extract"]["delete_by"] = (datetime.now(UTC) + timedelta(seconds=900)).isoformat()
    _, reference = world.prepare()
    with pytest.raises(ValueError, match="hosting lifetime"): runner.capture(reference, root=world.root)
    assert not world.calls and not any(isinstance(e, tuple) and e[0] == "client" for e in world.events)


def test_realistic_calibration_can_use_explicit_planning_latency(world):
    value, _ = world.prepare(requests_per_step=160, latency_seconds=15)
    declared = value["workload"]
    model = world.models["extract"]
    workload = {"requests": declared["requests_per_step"], "message_bytes_ceiling": declared["message_bytes_ceiling"],
        "latency_seconds": declared["latency_seconds"], "rate_limits": model["identity"]["rate_limits"]}
    forecast = runner.measurement_host.forecast(workload, model["options"], 4 * 3600)
    assert forecast["required_seconds"] < 4 * 3600
    assert "not a completion guarantee" in value["note"]
    with pytest.raises(ValueError, match="hosting lifetime"):
        runner.measurement_host.forecast({**workload, "latency_seconds": 120}, model["options"], 4 * 3600)


def test_completed_engine_replay_needs_no_live_host_or_new_client(world, monkeypatch):
    _, reference = world.prepare()
    first = runner.capture(reference, root=world.root)
    prior = deepcopy(world.calls)
    def offline(reference, **kwargs):
        return json.loads((world.public / "result.json").read_bytes())
    monkeypatch.setattr(runner.sequential, "capture_validation", offline)
    def unexpected(*args, **kwargs): pytest.fail("A completed replay must stay offline")
    monkeypatch.setattr(runner.heldout_capture, "lifecycle_identity", unexpected)
    monkeypatch.setattr(runner.managed_transport, "client_context", unexpected)
    assert runner.capture(reference, root=world.root) == first
    assert world.calls == prior


def test_existing_answers_without_driver_admission_are_not_adopted(world):
    _, reference = world.prepare()
    target = world.local / "case-fixture/sample0/extract/answer.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="no prior admission"):
        runner.capture(reference, root=world.root)
    assert not world.calls


def test_live_identity_lookup_must_leave_request_headroom(world, monkeypatch):
    _, reference = world.prepare()
    expiry = datetime.fromisoformat(world.models["extract"]["delete_by"].replace("Z", "+00:00")).timestamp()
    monkeypatch.setattr(runner.time, "time", lambda: expiry - 149)
    with pytest.raises(ValueError, match="request headroom"):
        runner.capture(reference, root=world.root)
    assert not world.calls


def test_managed_cleanup_margin_is_reserved_before_dispatch(world, monkeypatch):
    world.plan["role"] = "base-managed"
    world.models["extract"]["lifecycle"] = {"kind": "round3.managed"}
    world.models["extract"]["identity"]["rate_limits"] = []
    _, reference = world.prepare()
    expiry = datetime.fromisoformat(world.models["extract"]["delete_by"].replace("Z", "+00:00")).timestamp()
    monkeypatch.setattr(runner.time, "time", lambda: expiry - 400)
    with pytest.raises(ValueError, match="request headroom"):
        runner.capture(reference, root=world.root)
    assert not world.calls


def test_managed_cleanup_contract_binds_all_three_committed_receipts(world, monkeypatch):
    model = deepcopy(world.models["extract"])
    name = "fsi-lab03-cleanup-fixture"
    model["identity"]["deployment"] = name
    def write(name, value):
        path = world.root / name
        evaluate.write_candidate(path, value)
        return {"path": name, "sha256": hash_file(path)}
    workload = {"name": name, "cleanup_seconds": 600}
    workload_ref = write(f"evidence/round3/managed/{name}/workload.json", workload)
    intent_ref = write(f"evidence/round3/managed/{name}/intent.json", {
        "name": name, "delete_by": model["delete_by"], "workload_reference": workload_ref})
    ready_ref = write(f"evidence/round3/managed/{name}/ready.json", {
        "delete_by": model["delete_by"], "t83_intent_reference": intent_ref})
    model["lifecycle"] = {"kind": "round3.managed", "receipt_reference": ready_ref}
    monkeypatch.setattr(runner.managed_owner, "load_workload", lambda ref, **kwargs: workload)
    seconds, refs = world.cleanup_contract(model, world.root)
    assert seconds == 600 and refs == [ready_ref, intent_ref, workload_ref]
    assert all(ref["path"] in world.commits for ref in refs)


def test_shared_serverless_incarnation_uses_one_pacing_path(world):
    world.environments["code"] = ".env"
    world.models["code"] = deepcopy(world.models["extract"])
    _, reference = world.prepare()
    runner.capture(reference, root=world.root)
    paths = [path for path in world.pacing_paths if path.name != "unused-pacing.json"]
    assert len(paths) == 2 and paths[0] == paths[1] and len(world.calls) == 4


def test_shared_managed_baseline_counts_both_steps_and_both_samples(world):
    world.plan["role"] = "base-managed"
    world.environments["code"] = ".env"
    world.models["extract"]["lifecycle"] = {"kind": "round3.managed"}
    world.models["extract"]["identity"]["rate_limits"] = []
    world.models["code"] = deepcopy(world.models["extract"])
    _, reference = world.prepare()
    runner.capture(reference, root=world.root)
    assert world.managed_counts == [4, 4] and len(world.calls) == 4
    assert not [path for path in world.pacing_paths if path.name != "unused-pacing.json"]


def test_unresolved_intent_blocks_entire_driver_without_retry(world):
    _, reference = world.prepare()
    world.local.mkdir(parents=True, exist_ok=True)
    (world.local / "fixture.intent.json").write_text("{}", encoding="utf-8")
    with pytest.raises(infer.PendingInferenceError): runner.capture(reference, root=world.root)
    assert not world.calls


def test_uncertain_transport_is_not_retried_by_the_driver(world):
    _, reference = world.prepare()
    world.state.transports_raise = True
    with pytest.raises(infer.PendingInferenceError): runner.capture(reference, root=world.root)
    assert world.events.count("pace") == 1


def test_submission_wrapper_cannot_claim_completion(world):
    world.plan["lab"] = "3D"
    world.loaded["rows"][0]["record"]["subtask"] = "submission"
    _, reference = world.prepare()
    result = runner.capture(reference, root=world.root)
    assert not result["complete"] and result["remaining"] == ["Two genuine appetite responses and independent appetite target"]


def test_accounting_counts_both_samples_and_is_idempotent(world, monkeypatch):
    value, _ = world.prepare()
    monkeypatch.setattr(infer, "price_for", lambda *args, **kwargs: ("fixture", {"input_per_million": 2, "output_per_million": 4}))
    checks = []
    first = world.account(value, world.plan, root=world.root, public_check=checks.append)
    before = (world.root / "evidence/SPEND.md").read_bytes()
    second = world.account(value, world.plan, root=world.root, public_check=checks.append)
    assert first == second and before == (world.root / "evidence/SPEND.md").read_bytes()
    assert sum(v["inference_estimate_usd"] for v in first["steps"].values()) == pytest.approx(.004256)
    assert len(checks) == 2 and before.count(b"<!-- T83 workflow inference") == 1


def test_accounting_scans_before_any_public_write(world, monkeypatch):
    value, _ = world.prepare()
    monkeypatch.setattr(infer, "price_for", lambda *args, **kwargs: ("fixture", {"input_per_million": 2, "output_per_million": 4}))
    def refuse(value): raise ValueError("private content")
    with pytest.raises(ValueError, match="private content"):
        world.account(value, world.plan, root=world.root, public_check=refuse)
    assert not (world.public / "operation-cost.json").exists()
    assert not (world.root / "evidence/SPEND.md").exists()


def test_cli_capture_names_exact_spec_and_returns_incomplete(world, monkeypatch, capsys):
    seen = []
    monkeypatch.setattr(runner, "capture", lambda ref: seen.append(ref) or {"complete": False})
    code = runner.main(["capture", "--operation", "workflow-live-fixture", "--operation-sha256", "a" * 64])
    assert code == 5 and json.loads(capsys.readouterr().out) == {"complete": False}
    assert seen == [{"path": "evidence/round3/workflows/workflow-live-fixture/operation.json", "sha256": "a" * 64}]


def test_cli_does_not_print_arbitrary_exception_details(world, monkeypatch, capsys):
    monkeypatch.setattr(runner, "capture", lambda ref: (_ for _ in ()).throw(ValueError("private-service-detail")))
    assert runner.main(["capture", "--operation", "workflow-live-fixture", "--operation-sha256", "a" * 64]) == 1
    output = capsys.readouterr().out
    assert "private-service-detail" not in output and json.loads(output)["error_type"] == "ValueError"
