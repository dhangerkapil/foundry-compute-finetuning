"""Offline checks for the T79 post-hoc parity check (finish_r2.py parity, Q103)."""
import json
import sys
from argparse import Namespace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "harness"))
import finish_r2 as f  # noqa: E402
from fsi_ft import cleanup, deploy  # noqa: E402


def setup(tmp_path, monkeypatch, score_error=None):
    evidence = tmp_path / "evidence"
    (evidence / "main2").mkdir(parents=True)
    job = {"fine_tuned_model": "ft-model", "method": {"reinforcement": {"hyperparameters": {"reasoning_effort": "medium"}}}}
    (evidence / "main2" / "collect.json").write_text(json.dumps({"job": job}), encoding="utf-8")
    service = {"t0": "pass", "t1": "pass", "t2": "fail", "t3": "fail"}
    steps = {"Step 0": {"items": []},
             "Step 19": {"items": [{"task_id": k, "status": v} for k, v in service.items()]}}
    (evidence / "main2" / "per-task.json").write_text(json.dumps({"steps": steps}), encoding="utf-8")
    monkeypatch.setattr(f, "EVIDENCE", evidence)
    monkeypatch.chdir(tmp_path)
    calls = []
    monkeypatch.setattr(deploy, "create_deployment", lambda settings, name, **kw: (
        calls.append(("create", name, kw["model"])), kw["on_created"]({}), {"properties": {"provisioningState": "Succeeded"}})[-1])
    monkeypatch.setattr(deploy, "delete_deployment", lambda settings, name, **kw: (
        calls.append(("delete", name)), {"status": "deleted"})[-1])
    monkeypatch.setattr(cleanup, "record_resource", lambda name, kind, **kw: calls.append(("register", name, kw["owner_task"])))
    monkeypatch.setattr(cleanup, "read_registry", lambda: [])

    def score(args):
        calls.append(("score", args.deployment, args.reasoning_effort, args.max_tokens, args.key))
        if score_error:
            raise score_error
        passed = {"t0": True, "t1": False, "t2": True, "t3": False}
        (evidence / ("test-" + args.key + ".json")).write_text(json.dumps(
            {"rows": [{"id": k, "pass_at_1": v} for k, v in passed.items()]}), encoding="utf-8")
        return {"items": 4, "passed": 2}
    monkeypatch.setattr(f.score_r2, "score", score)
    return evidence, calls


def test_parity_uses_the_jobs_effort_and_its_own_deployment(tmp_path, monkeypatch):
    evidence, calls = setup(tmp_path, monkeypatch)
    assert f.parity(Namespace(run="main2", owner_hours=3, capacity=10, window_minutes=180), settings=None) == 0
    assert calls[0] == ("create", "fsi-lab04-tuned-79m2p", "ft-model")
    assert ("score", "fsi-lab04-tuned-79m2p", "medium", 16000, "tuned-main2-parity-medium") in calls
    assert calls[-1] == ("delete", "fsi-lab04-tuned-79m2p")
    card = json.loads((evidence / "main2" / "parity" / "scorecard.json").read_text(encoding="utf-8"))
    assert card["agreement"] == {"both_pass": 1, "service_only": 1, "deployed_only": 1, "neither": 1}
    assert card["reasoning_effort"] == "medium" and "never in its place" in card["label"]
    # The pre-registered receipts in the run folder are never written.
    assert sorted(p.name for p in (evidence / "main2").iterdir()) == ["collect.json", "parity", "per-task.json"]


def test_parity_deletes_the_deployment_when_scoring_fails(tmp_path, monkeypatch):
    evidence, calls = setup(tmp_path, monkeypatch, score_error=RuntimeError("boom"))
    with pytest.raises(RuntimeError):
        f.parity(Namespace(run="main2", owner_hours=3, capacity=10, window_minutes=180), settings=None)
    assert calls[-1] == ("delete", "fsi-lab04-tuned-79m2p")
    assert json.loads((evidence / "main2" / "parity" / "deployment-delete.json").read_text())["status"] == "deleted"
    assert not (evidence / "main2" / "parity" / "scorecard.json").exists()


def test_calibration_diagnosis_reads_only_the_frozen_calibration_split_and_changes_only_the_role():
    import calibration_parity as c
    rows = c.calibration(5)
    assert len(rows) == 5 and all("-val-" in r["id"] for r in rows)
    messages = [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}]
    assert c.with_role(messages, "developer") == [{"role": "developer", "content": "s"}, {"role": "user", "content": "u"}]
    assert messages[0]["role"] == "system"


def test_calibration_decision_rule_is_the_pre_registered_one():
    import calibration_parity as c

    def rows(cells):
        out = []
        for (role, effort), n in cells.items():
            out += [{"role": role, "effort": effort, "finish_reason": "stop" if i < n else "length",
                     "answer_chars": 10 if i < n else 0} for i in range(5)]
        return out
    base = {("system", "medium"): 0, ("system", "low"): 0, ("developer", "medium"): 0, ("developer", "low"): 0}
    assert c.decide(rows(base))["winner"] is None
    assert c.decide(rows(base | {("developer", "low"): 4}))["winner"] == {"role": "developer", "reasoning_effort": "low"}
    # A tie goes to the earlier cell in the fixed order; more answers beat the order.
    tie = base | {("developer", "low"): 5, ("system", "low"): 5}
    assert c.decide(rows(tie))["winner"] == {"role": "developer", "reasoning_effort": "low"}
    more = base | {("developer", "medium"): 4, ("system", "low"): 5}
    assert c.decide(rows(more))["winner"] == {"role": "system", "reasoning_effort": "low"}
    # The comparison setting answering 2 of 5 means no winner; 3 of 5 never wins.
    assert c.decide(rows(base | {("system", "medium"): 2, ("developer", "low"): 5}))["winner"] is None
    assert c.decide(rows(base | {("developer", "medium"): 3}))["winner"] is None
    # Content cut off at the token limit does not count as an answer.
    cut = [{"role": "developer", "effort": "low", "finish_reason": "length", "answer_chars": 50}] * 5
    assert c.decide(rows(base) + cut)["answered"]["developer/low"] == 0


def test_calibrated_rescoring_takes_role_and_effort_from_the_diagnosis_only(tmp_path, monkeypatch):
    evidence, calls = setup(tmp_path, monkeypatch)
    (evidence / "main2" / "parity").mkdir()
    diagnosis = evidence / "main2" / "parity" / "calibration-diagnosis.json"
    diagnosis.write_text(json.dumps({"complete": False, "decision": {"winner": None}}), encoding="utf-8")
    assert f.calibrated_setting("main2") is None
    diagnosis.write_text(json.dumps({"complete": True, "decision": {"winner": None}}), encoding="utf-8")
    assert f.calibrated_setting("main2") is None
    diagnosis.write_text(json.dumps({"complete": True, "decision": {
        "winner": {"role": "developer", "reasoning_effort": "low"}}}), encoding="utf-8")
    role, effort = f.calibrated_setting("main2")
    assert f.parity(Namespace(run="main2", owner_hours=3, capacity=10, window_minutes=180), settings=None, role=role, effort=effort,
                    tag="-calibrated", label=f.Q104_LABEL) == 0
    assert calls[0] == ("create", "fsi-lab04-tuned-79m2q", "ft-model")
    assert ("score", "fsi-lab04-tuned-79m2q", "low", 16000, "tuned-main2-parity-low-developer") in calls
    assert calls[-1] == ("delete", "fsi-lab04-tuned-79m2q")
    card = json.loads((evidence / "main2" / "parity" / "scorecard-calibrated.json").read_text(encoding="utf-8"))
    assert card["message_role"] == "developer" and card["reasoning_effort"] == "low" and "Q104" in card["label"]
    # The Q103 check's receipts are separate and untouched.
    assert not (evidence / "main2" / "parity" / "scorecard.json").exists()
    assert (evidence / "main2" / "parity" / "deployment-delete-calibrated.json").exists()


def test_score_changes_only_the_system_message_role(monkeypatch):
    import score_r2
    rows = [{"id": "t0", "messages": [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}]}]
    monkeypatch.setattr(score_r2, "frozen_test", lambda: (rows, {}))
    seen = []

    class Stop(Exception):
        pass

    def fake_settings():
        seen.append(None)
        raise Stop
    import fsi_ft.config
    monkeypatch.setattr(fsi_ft.config.Settings, "load", staticmethod(fake_settings))
    with pytest.raises(Stop):
        score_r2.score(Namespace(role="developer", max_tokens=1, reasoning_effort=None))
    assert rows[0]["messages"][0]["role"] == "system"  # the frozen rows themselves are never changed
