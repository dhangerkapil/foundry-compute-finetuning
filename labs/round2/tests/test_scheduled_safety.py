"""One-cycle safety tests use invented admissions and in-memory cloud doubles."""
from copy import deepcopy
import json
import subprocess
from types import SimpleNamespace

import pytest

from labs.round2 import scheduled_safety as s
from labs.round2.tests.test_guard import admission, cfg, sandbox, write


class Client:
    def __init__(self, response):
        self.responses = {response["id"]: response}
        self.calls, self.options = [], []
        self.after_get = lambda: None
        self.fine_tuning = SimpleNamespace(jobs=SimpleNamespace(retrieve=self.retrieve, cancel=self.cancel))

    def with_options(self, **options):
        self.options.append(options)
        assert options["max_retries"] == 0 and 0 < options["timeout"] <= 30
        return self

    def retrieve(self, job_id):
        self.calls.append(("GET", job_id))
        self.after_get()
        return deepcopy(self.responses[job_id])

    def cancel(self, job_id):
        self.calls.append(("CANCEL", job_id))
        return {"id": job_id, "status": "cancelled"}


@pytest.fixture
def world(sandbox, monkeypatch):
    _, response = admission(sandbox)
    monkeypatch.setattr(s, "enabled", lambda: None)
    monkeypatch.setattr(s.serving.run, "ROOT", sandbox)
    monkeypatch.setattr(s.serving.run, "LOCAL", sandbox / "outputs/round2")
    monkeypatch.setattr(s.serving.run, "PUBLIC", sandbox / "evidence/round2")
    ticks = [response["created_at"] + 29 * 3600 - 10]
    return SimpleNamespace(root=sandbox, settings=cfg(), client=Client(response), ticks=ticks,
                           until=ticks[0] + 10 * 3600, recipe=s.guard.recipe_hash(sandbox),
                           account=s.account_hash(cfg()), response=response)


def cycle(world, **kwargs):
    return s.cycle(world.settings, world.recipe, world.account, world.until, root=world.root,
                   client=world.client, clock=lambda: world.ticks[0], monotonic=lambda: world.ticks[0], **kwargs)


def test_live_nonterminal_jobs_are_allowed_without_overwriting_admission_guards(world):
    training_guard = world.root / "outputs/round2/guard.json"
    serving_guard = world.root / "outputs/round2/serving/guard.json"
    write(training_guard, {"fixture": "training admission guard"})
    write(serving_guard, {"fixture": "serving admission guard"})
    original = [p.read_bytes() for p in (training_guard, serving_guard)]
    result = cycle(world)
    assert result["status"] == "checked" and result["admission_authority"] is False
    assert world.client.calls == [("GET", "ftjob-test")]
    assert [p.read_bytes() for p in (training_guard, serving_guard)] == original
    assert (world.root / "outputs/round2/scheduled-safety.json").exists()


def test_due_exact_job_is_cancelled_once_through_existing_guard(world):
    world.ticks[0] += 10
    first = cycle(world)
    assert first["status"] == "checked"
    assert world.client.calls == [("GET", "ftjob-test"), ("CANCEL", "ftjob-test")]
    cycle(world)
    assert world.client.calls.count(("CANCEL", "ftjob-test")) == 1
    marker = world.root / "evidence/round2/training/a-extract-e1-lr03/operational-cancellation.json"
    assert json.loads(marker.read_bytes())["identity"]["cancel_at_epoch"] == world.response["created_at"] + 29 * 3600


@pytest.mark.parametrize("kind", ["recipe", "account", "admission"])
def test_changed_recipe_account_or_foreign_admission_has_no_cloud_calls(world, kind):
    if kind == "recipe":
        world.recipe = "wrong"
    elif kind == "account":
        world.account = "wrong"
    else:
        admission(world.root, account="foreign")
    result = cycle(world)
    assert result["status"] == "attention" and not world.client.calls


def test_changed_live_job_identity_is_never_cancelled(world):
    world.ticks[0] += 10
    world.client.responses["ftjob-test"]["training_file"] = "file-other"
    result = cycle(world)
    assert result["status"] == "attention" and world.client.calls == [("GET", "ftjob-test")]


def test_expired_horizon_reports_without_discovery_or_cloud(world, monkeypatch):
    world.ticks[0] = world.until
    monkeypatch.setattr(s.guard, "discover", lambda *args, **kwargs: pytest.fail("Expired cycle discovered jobs"))
    result = cycle(world)
    assert result["status"] == "expired" and not world.client.calls


def test_horizon_crossed_during_get_prevents_cancel_and_cancellation_intent(world):
    world.ticks[0] += 10
    world.client.after_get = lambda: world.ticks.__setitem__(0, world.until + 1)
    result = cycle(world)
    assert result["status"] == "expired" and world.client.calls == [("GET", "ftjob-test")]
    assert not (world.root / "evidence/round2/training/a-extract-e1-lr03/operational-cancellation.json").exists()


def test_cycle_time_budget_stops_without_sleep_or_more_calls(world):
    world.client.after_get = lambda: world.ticks.__setitem__(0, world.ticks[0] + 241)
    result = cycle(world)
    assert result["status"] == "partial" and world.client.calls == [("GET", "ftjob-test")]


def install_serving(world, monkeypatch, *, busy=False, foreign=False):
    cid = "a-extract-e1-lr03"
    intent = {"candidate_id": cid, "name": "fsi-r2-a-extract-e1-78a1", "job_id": "ftjob-test",
              "recipe_sha256": "foreign" if foreign else world.recipe, "account_sha256": world.account,
              "requested_epoch": world.ticks[0] - 7201, "delete_by_epoch": world.ticks[0] - 1}
    write(world.root / "evidence/round2/serving" / cid / "intent.json", intent)
    monkeypatch.setattr(s.serving, "load_intent", lambda *args: (deepcopy(intent), {}))
    calls = []
    def cleanup(settings, candidate, *, runner):
        calls.append(candidate)
        if busy:
            raise s.serving.ServingBusy("fixture live worker")
        command = ["az", "rest", "--method", "DELETE", "--url",
                   "https://management.azure.com" + s.deploy.account_path(settings) + "/deployments/" + intent["name"]]
        runner(command, timeout=300)
        return {"status": "deleted"}
    monkeypatch.setattr(s.serving, "cleanup", cleanup)
    return calls


def test_owned_serving_cleanup_uses_bounded_delete_only_runner(world, monkeypatch):
    calls = install_serving(world, monkeypatch)
    arm = []
    def runner(command, **kwargs):
        arm.append(command)
        assert 0 < kwargs["timeout"] <= 30
        return subprocess.CompletedProcess(command, 0, "{}", "")
    result = cycle(world, runner=runner)
    assert result["status"] == "checked" and len(calls) == len(arm) == 1
    assert result["serving"]["a-extract-e1-lr03"]["status"] == "deleted"


def test_foreign_serving_intent_never_reaches_cleanup(world, monkeypatch):
    calls = install_serving(world, monkeypatch, foreign=True)
    result = cycle(world, runner=lambda *args, **kwargs: pytest.fail("Foreign ARM call"))
    assert result["status"] == "attention" and not calls


def test_busy_serving_worker_is_not_forced_or_counted_as_terminal(world, monkeypatch):
    calls = install_serving(world, monkeypatch, busy=True)
    result = cycle(world)
    assert result["status"] == "checked" and calls
    assert result["serving"]["a-extract-e1-lr03"] == {"status": "busy"}


@pytest.mark.parametrize("method,path", [("PUT", "owned"), ("DELETE", "foreign")])
def test_runner_refuses_create_and_foreign_deployment_routes(world, method, path):
    window = s.Window(world.settings, world.root, world.recipe, world.account, world.until, 240,
                      lambda: world.ticks[0], lambda: world.ticks[0])
    runner = s.cleanup_runner(world.settings, {"name": "owned"}, window,
                              lambda *args, **kwargs: pytest.fail("Forbidden route dispatched"))
    command = ["az", "rest", "--method", method, "--url",
               "https://management.azure.com" + s.deploy.account_path(world.settings) + "/deployments/" + path]
    with pytest.raises(ValueError, match="GET/DELETE"):
        runner(command)


def test_enabled_check_precedes_any_work(world, monkeypatch):
    def disabled():
        raise RuntimeError("disabled fixture")
    monkeypatch.setattr(s, "enabled", disabled)
    with pytest.raises(RuntimeError, match="disabled fixture"):
        cycle(world)
    assert not world.client.calls


def test_overlapping_cycle_leaves_existing_summary_unchanged(world):
    path = world.root / "outputs/round2/scheduled-safety.json"
    write(path, {"fixture": "live cycle"})
    before = path.read_bytes()
    with s.serving.run.lock("scheduled-safety"):
        assert cycle(world)["status"] == "busy"
    assert path.read_bytes() == before and not world.client.calls


def test_two_unchanged_safety_cycles_touch_only_ignored_outputs(world):
    assert cycle(world)["status"] == "checked"
    def evidence():
        return {p.relative_to(world.root): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in (world.root / "evidence").rglob("*") if p.is_file()}
    before = evidence()
    for _ in range(2):
        world.ticks[0] += 1
        assert cycle(world)["status"] == "checked"
        assert evidence() == before
    saved = s.guard.read(world.root / "outputs/round2/scheduled-safety.json")
    assert saved["finished_at"] == s.datetime.fromtimestamp(world.ticks[0], s.UTC).isoformat()
