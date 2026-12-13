"""Evaluation-only batch behavior with no cloud, training, or bus calls."""
import json
from pathlib import Path

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.lab00 import managed_base
from labs.lab01 import batch, live
from labs.lab01.evaluate import receipt_identity


@pytest.fixture
def baseline(tmp_path, monkeypatch):
    monkeypatch.setattr(batch, "ROOT", tmp_path)
    monkeypatch.setattr(batch, "enabled", lambda: True)
    monkeypatch.setattr(batch.os, "chdir", lambda _: None)
    monkeypatch.setattr(batch.subprocess, "run", lambda *a, **k: pytest.fail("unexpected external command"))
    monkeypatch.setattr("fsi_ft.config.Settings.load", lambda _: pytest.fail("evaluation batch loaded cloud settings"))
    deny_submit = lambda *a, **k: pytest.fail("evaluation batch admitted training")
    monkeypatch.setattr(live, "submit", deny_submit)
    # Trap a direct import as well as a future call through live.
    monkeypatch.setattr(batch, "submit", deny_submit, raising=False)
    receipt = {
        "name": "fsi-lab01-base-fixture", "status": "ready", "account_sha256": "fixture",
        "created_at": "2026-12-11T00:00:00Z", "create_requested_at": "2026-12-11T00:00:00Z",
        "accepted_at": "2026-12-11T00:00:00Z", "request": {"fixture": True},
    }
    path = tmp_path / "outputs/base.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(receipt), encoding="utf-8")
    calls = []
    monkeypatch.setattr(batch, "evaluate", lambda *args: calls.append(args))
    monkeypatch.setattr(batch, "preflight_sweeps", lambda *args: None)
    monkeypatch.setattr(batch.sys, "argv", ["batch", "baseline", "--baseline-receipt", str(path)])
    return path, receipt, calls, tmp_path / "evidence/lab01/baseline-complete.json"


@pytest.mark.parametrize("compatibility_flag", [False, True])
def test_default_and_compatibility_baseline_are_evaluation_only(baseline, monkeypatch, compatibility_flag):
    path, receipt, calls, complete_path = baseline
    if compatibility_flag:
        monkeypatch.setattr(batch.sys, "argv", [*batch.sys.argv, "--no-submit"])
    batch.main()
    assert [call[0] for call in calls] == [*live.PACKS, "a-code", "b-code"]
    assert all(call[1:5] == ("base", "gpt-oss-20b", "10", receipt["name"]) for call in calls)
    assert all("--sweep" not in call[5] for call in calls[:4])
    assert all("--sweep" in call[5] for call in calls[4:])
    assert all(str(path) in call[5] for call in calls)
    complete = json.loads(complete_path.read_text(encoding="utf-8"))
    assert complete["admissions"] == "not_requested"
    assert complete["packs"] == list(live.PACKS)
    assert complete["coding_sweeps"] == ["a-code", "b-code"]
    assert complete["baseline_incarnation_sha256"] == canonical_hash(receipt_identity(receipt, receipt["name"]))


def test_transient_receipt_lock_retries_before_scoring(baseline, monkeypatch):
    path, _, calls, complete_path = baseline
    original = Path.read_text
    reads, pauses = [], []

    def locked_once(target, *args, **kwargs):
        if target == path:
            reads.append(target)
            if len(reads) == 1:
                raise PermissionError("observer is replacing receipt")
        return original(target, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", locked_once)
    monkeypatch.setattr(managed_base.time, "sleep", pauses.append)
    batch.main()
    assert len(reads) == 2 and pauses == [.25]
    assert len(calls) == 6 and complete_path.exists()


def test_persistent_receipt_lock_stops_after_bounded_retries(baseline, monkeypatch):
    path, _, calls, complete_path = baseline
    original = Path.read_text
    reads, pauses = [], []

    def locked(target, *args, **kwargs):
        if target == path:
            reads.append(target)
            raise PermissionError("receipt remains unavailable")
        return original(target, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", locked)
    monkeypatch.setattr(managed_base.time, "sleep", pauses.append)
    with pytest.raises(PermissionError, match="remains unavailable"):
        batch.main()
    assert len(reads) == 8 and sum(pauses) == 7
    assert calls == [] and not complete_path.exists()


def test_failed_sweep_does_not_publish_completion(baseline, monkeypatch):
    _, _, calls, complete_path = baseline

    def fail_last_sweep(*args):
        calls.append(args)
        if args[0] == "b-code" and "--sweep" in args[5]:
            raise RuntimeError("mock evaluation failed")

    monkeypatch.setattr(batch, "evaluate", fail_last_sweep)
    with pytest.raises(RuntimeError, match="mock evaluation failed"):
        batch.main()
    assert len(calls) == 6 and not complete_path.exists()


def test_refused_time_preflight_makes_no_sweep_calls(baseline, monkeypatch):
    _, _, calls, complete_path = baseline

    def refuse(*args):
        assert [call[0] for call in calls] == list(live.PACKS)
        raise RuntimeError("insufficient sweep time")

    monkeypatch.setattr(batch, "preflight_sweeps", refuse)
    with pytest.raises(RuntimeError, match="insufficient sweep time"):
        batch.main()
    assert len(calls) == 4 and not complete_path.exists()
