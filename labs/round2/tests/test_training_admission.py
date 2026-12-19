"""Long admission uses a live short guard plus the actual local scheduler.

All receipts and scheduler files below live in a temporary invented repo.
There are no Azure calls and no changes to the real BuildCoordinator configuration.
"""
from datetime import UTC, datetime, timedelta
import hashlib
import json
from types import SimpleNamespace

import pytest

from labs.round2 import run
from labs.round2.tests.test_lifecycle_review import cfg, input_receipt


@pytest.fixture
def coverage(tmp_path, monkeypatch):
    source_root = run.ROOT
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(run, "PUBLIC", tmp_path / "evidence/round2")
    monkeypatch.setattr(run, "LOCAL", tmp_path / "outputs/round2")
    monkeypatch.setattr(run, "enabled", lambda: None)
    monkeypatch.setattr(run, "inputs", input_receipt)
    spec = run.prepare()
    sources = {}
    for name in ("scheduled_safety", "guard", "serving", "training_deadline"):
        source = tmp_path / "labs/round2" / (name + ".py")
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text((source_root / "labs/round2" / source.name).read_text(encoding="utf-8"),
                          encoding="utf-8", newline="\n")
        sources[name] = hashlib.sha256(source.read_text(encoding="utf-8").encode()).hexdigest()
    now = datetime(2026, 12, 12, 2, 0, tzinfo=UTC)
    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return now if tz is not None else now.replace(tzinfo=None)
    monkeypatch.setattr(run, "datetime", FixedDateTime)
    recipe = run.hash_file(run.PUBLIC / "recipe.json")
    account = run.account_hash(cfg())
    guard = {"task": "T78", "status": "running", "ready_for_admission": True,
             "recipe_sha256": recipe, "account_sha256": account, "at": now.isoformat(),
             "started_at_epoch": now.timestamp(),
             "deadline_epoch": now.timestamp() + 23 * 3600,
             "source_sha256": sources["guard"], "deadline_source_sha256": sources["training_deadline"]}
    run.save(run.LOCAL / "guard.json", guard)
    until = int(now.timestamp()) + 49 * 3600
    cycle = {"task": "T78", "status": "checked", "admission_authority": False,
             "recipe_sha256": recipe, "account_sha256": account, "until_epoch": until,
             "started_at": (now - timedelta(seconds=45)).isoformat(),
             "finished_at": (now - timedelta(seconds=30)).isoformat(),
             "alerts": [], "errors": [], "uncovered_training_deadlines": [], "sources_sha256": sources}
    run.save(run.LOCAL / "scheduled-safety.json", cycle)
    command = (rf".venv\Scripts\python.exe -m labs.round2.scheduled_safety --recipe-sha256 {recipe} "
               f"--account-sha256 {account} --until-epoch {until} --cycle-seconds 240")
    registration = {"id": "M-fixture", "enabled": True, "precheck": "always", "every_minutes": 5,
                    "command": command}
    config = {"monitors": {run.SAFETY_MONITOR: registration}}
    observed = {"last_run": (now - timedelta(seconds=29)).isoformat(), "last_result": {"rc": 0,
                "output": json.dumps({"status": "checked", "until_epoch": until, "errors": 0, "alerts": 0})}}
    state = {"watch": {"last_tick": now.isoformat(), "monitors": {run.SAFETY_MONITOR: observed}}}
    coord = tmp_path / ".agents/coord"
    run.save(coord / "config.json", config)
    run.save(coord / "state.json", state)
    (coord / "enabled").write_text("fixture enabled", encoding="utf-8")
    return SimpleNamespace(root=tmp_path, coord=coord, now=now, spec=spec, guard=guard, cycle=cycle,
                           config=config, registration=registration, state=state, observed=observed)


def persist(world):
    run.save(run.LOCAL / "guard.json", world.guard)
    run.save(run.LOCAL / "scheduled-safety.json", world.cycle)
    run.save(world.coord / "config.json", world.config)
    run.save(world.coord / "state.json", world.state)


def check():
    return run.check_guard(cfg(), required_seconds=48 * 3600)


def test_scheduler_covers_full_candidate_beyond_live_short_guard(coverage):
    before = {path: path.read_bytes() for path in coverage.coord.iterdir()}
    result = check()
    assert result["kind"] == "scheduled" and result["until_epoch"] == coverage.cycle["until_epoch"]
    assert result["monitor_id"] == "M-fixture"
    assert {path: path.read_bytes() for path in coverage.coord.iterdir()} == before


@pytest.mark.parametrize("change", [
    {"enabled": False}, {"enabled": "true"}, {"precheck": "changes"},
    {"every_minutes": 10}, {"every_minutes": True}, {"id": None},
])
def test_disabled_or_changed_monitor_registration_fails(coverage, change):
    coverage.registration.update(change)
    persist(coverage)
    with pytest.raises(ValueError, match="disabled, stale or too short"):
        check()


def test_missing_or_disabled_repository_fails(coverage):
    (coverage.coord / "enabled").unlink()
    with pytest.raises(ValueError, match="enabled repository"):
        check()


@pytest.mark.parametrize("change", ["recipe", "account", "module", "interpreter", "horizon", "cycle", "extra"])
def test_changed_monitor_command_fails(coverage, change):
    command = coverage.registration["command"]
    if change in {"recipe", "account"}:
        command = command.replace(coverage.cycle[change + "_sha256"], "f" * 64)
    elif change == "module": command = command.replace("labs.round2.scheduled_safety", "other.module")
    elif change == "interpreter": command = command.replace(r".venv\Scripts\python.exe", "python.exe")
    elif change == "horizon": command = command.replace(str(coverage.cycle["until_epoch"]), "9999999999")
    elif change == "cycle": command = command.replace("--cycle-seconds 240", "--cycle-seconds 270")
    else: command += " && unrelated-command"
    coverage.registration["command"] = command
    persist(coverage)
    with pytest.raises(ValueError, match="command"):
        check()


@pytest.mark.parametrize("field,value", [
    ("status", "attention"), ("status", "partial"), ("task", "foreign"),
    ("admission_authority", True), ("recipe_sha256", "other"), ("account_sha256", "other"),
    ("errors", [{"error": "incomplete"}]), ("alerts", [{"alert": "uncovered"}]),
    ("uncovered_training_deadlines", ["ftjob-fixture"]),
])
def test_failed_or_mismatched_cycle_fails(coverage, field, value):
    coverage.cycle[field] = value
    persist(coverage)
    with pytest.raises(ValueError, match="fresh successful"):
        check()


@pytest.mark.parametrize("target", ["start", "finish", "scheduler", "watcher"])
@pytest.mark.parametrize("offset", [-601, 1])
def test_stale_or_future_times_fail(coverage, target, offset):
    value = (coverage.now + timedelta(seconds=offset)).isoformat()
    if target == "start": coverage.cycle["started_at"] = value
    elif target == "finish": coverage.cycle["finished_at"] = value
    elif target == "scheduler": coverage.observed["last_run"] = value
    else: coverage.state["watch"]["last_tick"] = value
    persist(coverage)
    with pytest.raises(ValueError):
        check()


@pytest.mark.parametrize("source", ["guard", "serving", "scheduled_safety", "training_deadline"])
def test_cycle_rejects_changed_source_before_another_successful_cycle(coverage, source):
    path = coverage.root / "labs/round2" / (source + ".py")
    path.write_text(path.read_text(encoding="utf-8") + "\n# fixture source change\n", encoding="utf-8")
    with pytest.raises(ValueError, match="current.*source|current deadline"):
        check()


def test_changed_scheduler_result_and_detached_cycle_are_refused(coverage):
    coverage.observed["last_result"]["output"] = '{"status":"expired"}'
    persist(coverage)
    with pytest.raises(ValueError, match="scheduler result"):
        check()
    coverage.observed["last_result"]["output"] = json.dumps({"status": "checked",
        "until_epoch": coverage.cycle["until_epoch"], "errors": 0, "alerts": 0})
    coverage.observed["last_run"] = (coverage.now - timedelta(seconds=31)).isoformat()
    persist(coverage)
    with pytest.raises(ValueError, match="completed run"):
        check()


@pytest.mark.parametrize("value", [True, None, float("nan"), float("inf"), -1, 0])
def test_nonfinite_or_nonpositive_requested_lifetime_fails(coverage, value):
    if value is None:
        coverage.guard["deadline_epoch"] = None
        persist(coverage)
        with pytest.raises(ValueError):
            check()
    else:
        with pytest.raises(ValueError):
            run.check_guard(cfg(), required_seconds=value)


def test_fixed_horizon_needs_full_lifetime_plus_five_minutes(coverage):
    required = 48 * 3600
    original = coverage.cycle["until_epoch"]
    boundary = int(coverage.now.timestamp()) + required + 300
    coverage.cycle["until_epoch"] = boundary
    coverage.registration["command"] = coverage.registration["command"].replace(str(original), str(boundary))
    coverage.observed["last_result"]["output"] = json.dumps({"status": "checked", "until_epoch": boundary,
                                                              "errors": 0, "alerts": 0})
    persist(coverage)
    assert check()["until_epoch"] == boundary
    coverage.cycle["until_epoch"] -= 1
    persist(coverage)
    with pytest.raises(ValueError, match="too short"):
        check()


@pytest.mark.parametrize("change", [
    {"status": "stopped"}, {"ready_for_admission": False}, {"account_sha256": "other"},
    {"source_sha256": "other"}, {"task": "foreign"}, {"deadline_epoch": 1},
])
def test_scheduler_cannot_replace_required_live_short_guard(coverage, change):
    coverage.guard.update(change)
    persist(coverage)
    with pytest.raises(ValueError, match="guard|Guard"):
        check()


def test_full_continuous_coverage_needs_no_scheduler(coverage):
    coverage.guard["deadline_epoch"] = coverage.now.timestamp() + 49 * 3600
    persist(coverage)
    (coverage.coord / "enabled").unlink()
    (run.LOCAL / "scheduled-safety.json").unlink()
    assert run.check_guard(cfg(), required_seconds=8 * 3600)["kind"] == "continuous"


def test_nominal_49_hour_guard_never_bypasses_scheduler_for_long_training(coverage):
    coverage.guard["deadline_epoch"] = coverage.now.timestamp() + 49 * 3600
    persist(coverage)
    assert check()["kind"] == "scheduled"
    (coverage.coord / "enabled").unlink()
    with pytest.raises(ValueError, match="enabled repository"):
        check()


def test_effective_guard_expiry_stays_anchored_to_original_start(coverage):
    coverage.guard["deadline_epoch"] = coverage.now.timestamp() + 49 * 3600
    coverage.guard["started_at_epoch"] = coverage.now.timestamp() - 23 * 3600 + 299
    persist(coverage)
    with pytest.raises(ValueError, match="effective process expiry"):
        check()


def test_scheduler_failure_stops_before_upload_or_submission(coverage, monkeypatch):
    run.save(run.PUBLIC / "allowance.json", {"task": "T78", "training_usd": 400,
        "recipe_sha256": run.hash_file(run.PUBLIC / "recipe.json")})
    coverage.registration["enabled"] = False
    persist(coverage)
    # Avoid the polling delay, while retaining the real admission check.
    monkeypatch.setattr(run, "await_guard", lambda settings, **kwargs: run.check_guard(settings, **kwargs))
    monkeypatch.setattr(run.jobs, "upload_file", lambda *a, **k: pytest.fail("Upload dispatched"))
    monkeypatch.setattr(run.jobs, "submit_sft", lambda *a, **k: pytest.fail("Training dispatched"))
    with pytest.raises(ValueError, match="disabled"):
        run.submit(cfg(), "a-extract", 1)
    assert not (run.PUBLIC / "training-reservations.json").exists()
