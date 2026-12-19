"""Offline regressions for F759 (only an owned deployment is deleted) and F760
(calibration deadline admission and the independent sweep of every T79
deployment lifecycle) and F768 (a successful create's release checks the live
deployment is still the one created). The real deploy.create_deployment, delete_deployment
and cleanup registry functions run against an in-memory ARM; no cloud call."""
import json
import sys
import time
from argparse import Namespace
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "harness"))
import calibration_parity as c  # noqa: E402
import chain_r2  # noqa: E402
import finish_r2 as f  # noqa: E402
from fsi_ft import cleanup, deploy  # noqa: E402

SETTINGS = Namespace(subscription_id="sub", resource_group="rg", account_name="acct", tenant_id="t")
MODEL = "ft-model"
FOREIGN = {"properties": {"model": {"format": "Microsoft", "name": "someone-elses-model"}},
           "sku": {"name": "GlobalStandard", "capacity": 10}, "tags": {"workshop": "fsi-ft"}}


class Arm:
    """Deployments by name. put_error: raised by the PUT (put_creates: after the service accepted it)."""

    def __init__(self, live=None, put_error=None, put_creates=False, get_error=None):
        self.live, self.calls = dict(live or {}), []
        self.put_error, self.put_creates, self.get_error = put_error, put_creates, get_error

    def get(self, settings, name, **kw):
        self.calls.append(("GET", name))
        if self.get_error:
            raise self.get_error
        if name not in self.live:
            raise deploy.ArmError("absent", not_found=True)
        return self.live[name]

    def request(self, settings, method, path, body=None, **kw):
        name = path.rsplit("/", 1)[-1]
        self.calls.append((method, name))
        if method == "PUT":
            if self.put_error is None or self.put_creates:
                self.live[name] = {**body, "properties": {**body["properties"], "provisioningState": "Succeeded"},
                                   "systemData": {"createdAt": "2026-12-14T23:00:%02d+00:00" % len(self.calls)}}
            if self.put_error:
                raise self.put_error
        elif method == "DELETE":
            self.live.pop(name, None)
        return {}

    def sent(self, method):
        return [n for m, n in self.calls if m == method]


@pytest.fixture
def world(tmp_path, monkeypatch):
    evidence = tmp_path / "evidence" / "lab04" / "t79"
    (evidence / "main2" / "parity").mkdir(parents=True)
    job = {"fine_tuned_model": MODEL, "method": {"reinforcement": {"hyperparameters": {"reasoning_effort": "medium"}}}}
    (evidence / "main2" / "collect.json").write_text(json.dumps({"job": job}), encoding="utf-8")
    steps = {"Step 0": {"items": []}, "Step 19": {"items": [{"task_id": "t0", "status": "pass"}]}}
    (evidence / "main2" / "per-task.json").write_text(json.dumps({"steps": steps}), encoding="utf-8")
    for module in (f, c):
        monkeypatch.setattr(module, "EVIDENCE", evidence)
    monkeypatch.setattr(c, "ROOT", tmp_path)  # calibration main() changes into ROOT
    monkeypatch.chdir(tmp_path)

    def install(arm):
        monkeypatch.setattr(deploy, "get_deployment", arm.get)
        monkeypatch.setattr(deploy, "arm_request", arm.request)
        return arm
    return Namespace(evidence=evidence, install=install, tmp=tmp_path)


def registry():
    return [(r.name, r.status) for r in cleanup.read_registry()]


def parity(world, score=None, **kw):
    def fake_score(args):
        (score or (lambda a: None))(args)
        (world.evidence / ("test-" + args.key + ".json")).write_text(
            json.dumps({"rows": [{"id": "t0", "pass_at_1": True}]}), encoding="utf-8")
        return {"items": 1, "passed": 1}
    f.score_r2.score = fake_score
    args = Namespace(run="main2", owner_hours=3, capacity=10, window_minutes=180)
    return f.parity(args, SETTINGS, **kw)


@pytest.fixture(autouse=True)
def keep_score(monkeypatch):
    monkeypatch.setattr(f.score_r2, "score", f.score_r2.score)


def calibrate(world, monkeypatch, argv=("--tasks", "5", "--owner-hours", "2", "--window-minutes", "120"),
              clock=None, seconds_per_call=0):
    import azure.identity
    import fsi_ft.clients
    import fsi_ft.config
    asked = []

    class Raw:
        def to_dict(self):
            return {"output": "", "response_diagnostics": {"finish_reason": "length"}}

    def chat(settings, name, messages, **kw):
        asked.append(clock[0] if clock else None)
        if clock:
            clock[0] += seconds_per_call
        return Raw()
    monkeypatch.setattr(fsi_ft.clients, "chat", chat)
    monkeypatch.setattr(fsi_ft.clients, "make_client", lambda *a, **k: Namespace(close=lambda: None))
    monkeypatch.setattr(azure.identity, "AzureCliCredential", lambda **k: None)
    monkeypatch.setattr(fsi_ft.config.Settings, "load", staticmethod(lambda: SETTINGS))
    monkeypatch.setattr(sys, "argv", ["calibration_parity.py", "--run", "main2", *argv])
    c.main()
    return asked


# F759: a refused create never deletes the deployment that owns the name.

@pytest.mark.parametrize("which", ["parity", "parity-calibrated", "calibration"])
def test_a_refused_create_never_deletes_the_existing_deployment(world, monkeypatch, which):
    name = f.deployment_name("main2") + {"parity": "p", "parity-calibrated": "q", "calibration": "c"}[which]
    arm = world.install(Arm(live={name: FOREIGN}))
    with pytest.raises(deploy.DeploymentExists):
        if which == "calibration":
            calibrate(world, monkeypatch)
        elif which == "parity":
            parity(world)
        else:
            parity(world, role="developer", effort="low", tag="-calibrated", label=f.Q104_LABEL)
    assert arm.sent("PUT") == [] and arm.sent("DELETE") == []
    assert arm.live[name] is FOREIGN and registry() == []
    intent, created, deleted = (f.receipt(p) for p in f.lifecycle_paths("main2", which))
    assert intent["name"] == name and created["outcome"] == "refused"
    assert deleted["status"] == "not_owned" and deleted["create_outcome"] == "refused"
    # The independent sweep's release (finish_r2.py delete) leaves it alone too: nothing is pending.
    assert f.pending(f.lifecycle_paths("main2", which)) is None
    assert f.release(SETTINGS, f.lifecycle_paths("main2", which)) is None


def test_the_delete_action_never_deletes_after_a_refusal_even_without_a_delete_receipt(world):
    # The runner was stopped after the refusal but before its own release.
    name = f.deployment_name("main2") + "p"
    arm = world.install(Arm(live={name: FOREIGN}))
    with pytest.raises(deploy.DeploymentExists):
        f.create_owned(SETTINGS, f.lifecycle_paths("main2", "parity"), name, MODEL, 10, "2099-01-01T00:00:00+00:00")
    value = f.release(SETTINGS, f.lifecycle_paths("main2", "parity"))
    assert value["status"] == "not_owned" and arm.sent("DELETE") == [] and arm.live[name] is FOREIGN


def test_an_accepted_create_that_fails_later_is_deleted(world, monkeypatch):
    name = f.deployment_name("main2") + "p"
    arm = world.install(Arm())

    def wait_fails(*a, **k):
        raise TimeoutError("not ready")
    monkeypatch.setattr(deploy, "wait_for_deployment", wait_fails)
    with pytest.raises(TimeoutError):
        parity(world)
    assert arm.sent("PUT") == [name] and arm.sent("DELETE") == [name] and name not in arm.live
    created, deleted = (f.receipt(p) for p in f.lifecycle_paths("main2", "parity")[1:])
    assert created["outcome"] == "created" and deleted["status"] == "deleted"
    assert registry() == [(name, "deleted")]


def test_a_matching_deployment_left_by_an_earlier_attempt_is_adopted_and_deleted(world):
    name = f.deployment_name("main2") + "p"
    ours = {"properties": {"model": {"format": "Microsoft", "name": MODEL}, "provisioningState": "Succeeded"},
            "sku": {"name": "GlobalStandard", "capacity": 10}, "tags": {"workshop": "fsi-ft"}}
    arm = world.install(Arm(live={name: ours}))
    assert parity(world) == 0
    assert arm.sent("PUT") == [] and arm.sent("DELETE") == [name]


@pytest.mark.parametrize("live, put_creates, expected, deletes", [
    ("absent", False, "already_absent", False),     # the PUT never took effect
    ("ours", True, "deleted", True),                # accepted, but its reply was lost
    ("foreign", False, "not_owned", False),         # someone else's arrived meanwhile
])
def test_an_ambiguous_create_is_reconciled_by_a_live_lookup(world, live, put_creates, expected, deletes):
    name = f.deployment_name("main2") + "c"
    paths = f.lifecycle_paths("main2", "calibration")
    arm = world.install(Arm(put_error=deploy.ArmError("PUT timed out"), put_creates=put_creates))
    with pytest.raises(deploy.ArmError):
        f.create_owned(SETTINGS, paths, name, MODEL, 10, "2099-01-01T00:00:00+00:00")
    assert f.receipt(paths[1])["outcome"] == "unknown"
    if live == "foreign":
        arm.live[name] = FOREIGN
    value = f.release(SETTINGS, paths)
    assert value["status"] == expected and value["create_outcome"] == "unknown"
    assert bool(arm.sent("DELETE")) is deletes
    if live == "foreign":
        assert arm.live[name] is FOREIGN


def test_an_ambiguous_create_whose_lookup_fails_stays_open_for_the_sweep(world):
    name = f.deployment_name("main2") + "c"
    paths = f.lifecycle_paths("main2", "calibration")
    arm = world.install(Arm(put_error=deploy.ArmError("PUT timed out"), put_creates=True))
    with pytest.raises(deploy.ArmError):
        f.create_owned(SETTINGS, paths, name, MODEL, 10, "2099-01-01T00:00:00+00:00")
    arm.get_error = deploy.ArmError("throttled")
    with pytest.raises(deploy.ArmError):
        f.release(SETTINGS, paths)
    assert arm.sent("DELETE") == [] and registry() == [(name, "create_outcome_unknown")]
    assert f.pending(paths)["name"] == name  # the sweep tries again later
    arm.get_error = None
    assert f.release(SETTINGS, paths)["status"] == "deleted" and registry() == [(name, "deleted")]


# F768: a successful create is deleted only while the live deployment is still the one created.

REPLACEMENTS = {
    "different model": lambda ours: FOREIGN,
    "same spec, recreated": lambda ours: {**ours, "systemData": {"createdAt": "2026-12-15T01:00:00+00:00"}},
}


@pytest.mark.parametrize("replacement", list(REPLACEMENTS))
@pytest.mark.parametrize("which", ["parity", "calibration"])
def test_a_successful_create_replaced_under_the_same_name_is_left_alone(world, which, replacement):
    name = f.deployment_name("main2") + "p"
    paths = f.lifecycle_paths("main2", which)
    arm = world.install(Arm())
    f.create_owned(SETTINGS, paths, name, MODEL, 10, "2099-01-01T00:00:00+00:00")
    created = f.receipt(paths[1])
    assert created["outcome"] == "created" and created["created_at"] == arm.live[name]["systemData"]["createdAt"]
    other = arm.live[name] = REPLACEMENTS[replacement](arm.live[name])  # removed and replaced before the release
    value = f.release(SETTINGS, paths)
    assert value["status"] == "not_owned" and value["create_outcome"] == "created"
    assert arm.sent("DELETE") == [] and arm.live[name] is other
    # The run's own registry row closes, so neither the T79 sweep nor the harness sweep deletes the replacement.
    assert registry() == [(name, "not_owned")] and f.pending(paths) is None
    assert cleanup.cleanup(SETTINGS) == []


def test_a_successful_create_still_live_is_deleted(world):
    name = f.deployment_name("main2") + "p"
    paths = f.lifecycle_paths("main2", "parity")
    arm = world.install(Arm())
    f.create_owned(SETTINGS, paths, name, MODEL, 10, "2099-01-01T00:00:00+00:00")
    value = f.release(SETTINGS, paths)
    assert value["status"] == "deleted" and arm.sent("DELETE") == [name] and name not in arm.live
    assert registry() == [(name, "deleted")]


def test_a_successful_create_already_removed_is_already_absent(world):
    name = f.deployment_name("main2") + "p"
    paths = f.lifecycle_paths("main2", "parity")
    arm = world.install(Arm())
    f.create_owned(SETTINGS, paths, name, MODEL, 10, "2099-01-01T00:00:00+00:00")
    del arm.live[name]
    assert f.release(SETTINGS, paths)["status"] == "already_absent" and arm.sent("DELETE") == []
    assert registry() == [(name, "already_absent")]


def test_a_receipt_without_created_at_still_checks_the_spec(world):
    # Receipts written before F768 (or a create whose wait failed) have no created_at: the spec still decides.
    name = f.deployment_name("main2") + "p"
    paths = f.lifecycle_paths("main2", "tuned")
    arm = world.install(Arm(live={name: FOREIGN}))
    write(paths[0], {"at": "2026-12-14T22:00:00+00:00", "name": name, "model": MODEL, "model_format": "Microsoft",
                     "sku": "GlobalStandard", "capacity": 10, "delete_by": "2099-01-01T00:00:00+00:00"})
    write(paths[1], {"at": "2026-12-14T22:05:00+00:00", "name": name, "model": MODEL, "capacity": 10,
                     "delete_by": "2099-01-01T00:00:00+00:00", "state": "Succeeded"})
    value = f.release(SETTINGS, paths)
    assert value["status"] == "not_owned" and value["create_outcome"] == "created"
    assert arm.sent("DELETE") == [] and arm.live[name] is FOREIGN


# F760: deadline admission with a cleanup reserve.

def test_calibration_calls_stop_before_the_deadline_and_deletion_follows(world, monkeypatch):
    clock = [time.time()]
    monkeypatch.setattr(time, "time", lambda: clock[0])
    start = clock[0]
    arm = world.install(Arm())
    deleted_at = []
    real_delete = deploy.delete_deployment
    monkeypatch.setattr(deploy, "delete_deployment",
                        lambda *a, **k: deleted_at.append(clock[0]) or real_delete(*a, **k))
    asked = calibrate(world, monkeypatch, clock=clock, seconds_per_call=600)
    end = start + 7200 - f.RESERVE_SECONDS
    # Each call starts only if its estimated worst case ends RESERVE_SECONDS before the delete-by.
    assert asked and all(t + c.WORST_REQUEST_SECONDS <= end for t in asked)
    assert len(asked) == 5  # at 0, 600, ..., 2400 s; 3000 s + 2760 s would pass 5400 s
    assert deleted_at == [start + 3000] and deleted_at[0] < start + 7200 and arm.sent("DELETE")
    diagnosis = json.loads((world.evidence / "main2" / "parity" / "calibration-diagnosis.json").read_text())
    assert diagnosis["complete"] is False and diagnosis["decision"]["winner"] is None
    assert diagnosis["not_asked"] == 15 and diagnosis["deleted"]["status"] == "deleted"


def test_the_job_window_bounds_admission_when_it_ends_before_the_delete_by(world, monkeypatch):
    clock = [time.time()]
    monkeypatch.setattr(time, "time", lambda: clock[0])
    start = clock[0]
    world.install(Arm())
    asked = calibrate(world, monkeypatch, argv=("--tasks", "5", "--owner-hours", "8", "--window-minutes", "120"),
                      clock=clock, seconds_per_call=600)
    assert len(asked) == 5 and all(t + c.WORST_REQUEST_SECONDS <= start + 7200 - f.RESERVE_SECONDS for t in asked)


@pytest.mark.parametrize("which", ["calibration", "parity"])
def test_too_short_a_window_creates_nothing(world, monkeypatch, which):
    arm = world.install(Arm())
    with pytest.raises(SystemExit, match="nothing created"):
        if which == "calibration":
            calibrate(world, monkeypatch, argv=("--tasks", "5", "--owner-hours", "2", "--window-minutes", "60"))
        else:
            f.parity(Namespace(run="main2", owner_hours=3, capacity=10, window_minutes=60), SETTINGS)
    assert arm.calls == [] and f.pending(f.lifecycle_paths("main2", which)) is None


def test_parity_score_deadline_is_the_admission_end(world, monkeypatch):
    world.install(Arm())
    started = time.time()
    seen = []
    args = Namespace(run="main2", owner_hours=3, capacity=10, window_minutes=100)

    def fake_score(a):
        seen.append(a.deadline)
        (world.evidence / ("test-" + a.key + ".json")).write_text(
            json.dumps({"rows": [{"id": "t0", "pass_at_1": True}]}), encoding="utf-8")
        return {"items": 1, "passed": 1}
    monkeypatch.setattr(f.score_r2, "score", fake_score)
    assert f.parity(args, SETTINGS) == 0
    assert abs(seen[0] - (started + 100 * 60 - f.RESERVE_SECONDS)) < 5


# F760: the independent sweep releases every lifecycle, never under a running runner before its delete-by.

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


@pytest.fixture
def chain(tmp_path, monkeypatch):
    monkeypatch.setattr(chain_r2, "JOBS", tmp_path / "jobs")
    monkeypatch.setattr(chain_r2, "EVIDENCE", tmp_path / "evidence")
    calls = []
    monkeypatch.setattr(chain_r2, "python", lambda *a, **k: calls.append(a) or 0)
    return Namespace(tmp=tmp_path, calls=calls)


def register(tmp, job_id, command, status):
    write(tmp / "jobs" / job_id / "job.json", {"id": job_id, "task": "T79", "command": command, "status": status,
                                               "created": "2026-12-14T22:00:00"})


RUNNERS = {"parity": r"& .\.venv\Scripts\python.exe labs\lab04\r2\finish_r2.py parity --run main2 --owner-hours 3",
           "parity-calibrated": r"& .\.venv\Scripts\python.exe labs\lab04\r2\finish_r2.py parity-calibrated "
                                r"--owner-hours 3 --run main2 --window-minutes 180",
           "calibration": r"& .\.venv\Scripts\python.exe labs\lab04\r2\calibration_parity.py --tasks 5 --run main2"}


@pytest.mark.parametrize("which", list(RUNNERS))
@pytest.mark.parametrize("runner, delete_by, released", [
    (None, "2099-01-01T00:00:00+00:00", True),        # the runner ended (or was stopped) without its release
    ("running", "2099-01-01T00:00:00+00:00", False),  # still running and inside its delete-by
    ("running", "2020-01-01T00:00:00+00:00", True),   # past its delete-by, whatever the runner is doing
    ("completed", "2099-01-01T00:00:00+00:00", True),
])
def test_the_sweep_releases_each_diagnostic_lifecycle(chain, which, runner, delete_by, released):
    intent = f.lifecycle_paths("main2", which, root=chain.tmp / "evidence")[0]
    write(intent, {"at": "2026-12-14T22:57:12+00:00", "name": "fsi-lab04-tuned-79m2x", "delete_by": delete_by})
    if runner:
        register(chain.tmp, "J1", RUNNERS[which], runner)
    chain_r2.sweep("main2")
    expected = [(str(chain_r2.HERE / "finish_r2.py"), "delete", "--run", "main2", "--lifecycle", which)]
    assert chain.calls == (expected if released else [])


def test_the_sweep_skips_released_lifecycles_and_reads_only_its_own_runner(chain):
    paths = f.lifecycle_paths("main2", "calibration", root=chain.tmp / "evidence")
    write(paths[0], {"at": "2026-12-14T22:57:12+00:00", "name": "n", "delete_by": "2099-01-01T00:00:00+00:00"})
    # A running parity job does not hold back the calibration release.
    register(chain.tmp, "J1", RUNNERS["parity"], "running")
    register(chain.tmp, "J2", RUNNERS["parity-calibrated"], "running")
    chain_r2.sweep("main2")
    assert [a[-1] for a in chain.calls] == ["calibration"]
    chain.calls.clear()
    for status in ("not_owned", "already_absent", "deleted"):
        write(paths[2], {"at": "2026-12-14T23:00:00+00:00", "name": "n", "status": status})
        chain_r2.sweep("main2")
    write(paths[2], {"at": "2026-12-14T22:00:00+00:00", "name": "n", "status": "deleted"})  # older than the intent
    chain_r2.sweep("main2")
    assert [a[-1] for a in chain.calls] == ["calibration"]


def test_runner_patterns_keep_parity_and_calibrated_parity_apart(chain):
    register(chain.tmp, "J1", RUNNERS["parity"], "running")
    register(chain.tmp, "J2", RUNNERS["parity-calibrated"], "running")
    register(chain.tmp, "J3", RUNNERS["calibration"], "running")
    register(chain.tmp, "J4", RUNNERS["calibration"].replace("main2", "main22"), "running")
    assert [j["id"] for j in chain_r2.registry("parity", "main2")] == ["J1"]
    assert [j["id"] for j in chain_r2.registry("parity-calibrated", "main2")] == ["J2"]
    assert [j["id"] for j in chain_r2.registry("calibration", "main2")] == ["J3"]
