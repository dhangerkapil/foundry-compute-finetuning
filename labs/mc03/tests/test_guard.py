import json
from pathlib import Path

from labs.mc02 import mc02
from labs.mc03 import guard
from labs.mc03.run_measurement import new_plan


def test_wrapper_checks_and_delegates_to_native_guard(tmp_path, monkeypatch):
    plan = new_plan("future93")
    source = tmp_path / "source-plan.json"
    source.write_text(json.dumps(plan.to_dict()), encoding="utf-8")
    out = tmp_path / "run"
    seen = []
    monkeypatch.setattr(guard, "enabled", lambda: True)
    monkeypatch.setattr(guard.mc02, "guard", lambda path: seen.append(path) or 0)
    assert guard.main(["--plan", str(source), "--out", str(out)]) == 0
    assert seen == [out.resolve()]
    ready = json.loads((out / "guard-ready.json").read_text())
    assert ready["nominal_lifetime_minutes"] + ready["cleanup_grace_minutes"] == 60
    assert json.loads((out / "plan.json").read_text()) == plan.to_dict()


def test_reused_waiter_survives_owner_startup_over_ten_minutes(tmp_path, monkeypatch):
    waits, invocations = [], []
    def sleep(seconds):
        waits.append(seconds)
        if sum(waits) > 600:
            (tmp_path / "lifecycle.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(mc02.time, "sleep", sleep)
    monkeypatch.setattr(mc02.managed, "main", lambda args: invocations.append(args) or 0)
    assert mc02.guard(tmp_path, wait_seconds=30) == 0
    assert sum(waits) == 630
    assert invocations == [["guard", "--plan", str(tmp_path / "plan.json"),
                            "--receipt", str(tmp_path / "lifecycle.json")]]
