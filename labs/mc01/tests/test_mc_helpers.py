"""Offline checks of the MC-1 and MC-2 helpers. Nothing reaches Azure."""
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / "mc02"))
import mc01  # noqa: E402
import mc02  # noqa: E402


class S:
    pass


@pytest.fixture(autouse=True)
def plain_json(monkeypatch):
    monkeypatch.setattr(mc01.managed, "sanitized", lambda v, s: v)


def receipt(tmp_path, **data):
    r = mc01.Receipt(tmp_path / "r.json", S(), mc01.plan("fsi-mc01-gptoss20b-abc123", 3.95))
    r.data.update(data)
    return r


def live(created, model=mc01.MODEL, accel=mc01.ACCELERATOR):
    return {"properties": {"model": model, "acceleratorType": accel}, "systemData": {"createdAt": created}}


def test_owned_needs_accepted_create_same_model_and_create_window(tmp_path):
    window = {"create_requested_at": "2026-12-14T22:00:00+00:00", "create_accepted_at": "2026-12-14T22:00:05+00:00"}
    r = receipt(tmp_path, **window)
    assert mc01.owned(r, live("2026-12-14T22:00:03Z"))
    assert not mc01.owned(r, live("2026-12-14T21:00:00Z"))  # an earlier deployment with the same name
    assert not mc01.owned(r, live("2026-12-14T22:00:03Z", model="other"))
    assert not mc01.owned(r, live("2026-12-14T22:00:03Z", accel="H100_80GB"))
    assert not mc01.owned(receipt(tmp_path), live("2026-12-14T22:00:03Z"))  # this receipt sent no create


def test_create_refuses_without_both_billable_switches(tmp_path):
    with pytest.raises(BaseException):
        mc01.create(S(), None, receipt(tmp_path), execute=True, approve_billable=False)


def test_delete_without_a_create_touches_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(mc01, "backend", lambda *a: pytest.fail("no backend call expected"))
    assert mc01.delete(S(), None, receipt(tmp_path))["status"] == "nothing_created"


def test_mc02_plan_names_base_and_budget():
    plan = mc02.new_plan("ab12c")
    assert plan.target == "fsi-mc02-lora-ab12c"
    assert [a.name for a in plan.adapters] == ["fsi-mc02-rft10-ab12c", "fsi-mc02-rft5-ab12c"]
    assert plan.base_model == mc02.BASE_MODEL and plan.gpus == 2
    assert plan.estimate_usd() <= plan.max_usd


def gate_rows(plan, cases, **cand):
    return [{"arm": arm, "case_id": c, "repeat_id": rep, "score": 1.0 if (arm != "base" or i) else 0.0,
             "parsed": True, "schema_valid": True, "error": None, "latency_seconds": 0.5,
             "input_safety": {"passed": True}, "output_safety": {"passed": True}, **(cand if arm != "base" else {})}
            for arm in ["base", *(a.name for a in plan.adapters)] for i, c in enumerate(cases) for rep in ("1", "2")]


def test_mc01_quota_reads_sdk_current_value_and_checks_free_gpus():
    rows = [mc01.quota_row({"name": {"value": "ManagedCompute.Global.A100_80GB"}, "currentValue": 7, "limit": 8,
                            "unit": "AcceleratorCount"}),
            mc01.quota_row({"name": {"value": "ManagedCompute.DataZone.A100_80GB"}, "currentValue": 0, "limit": 0})]
    assert rows[0]["used"] == 7 and rows[0]["free"] == 1 and rows[1]["limit"] == 0
    assert mc01.quota_check(rows, needed=1)["ok"]
    assert not mc01.quota_check(rows, needed=2)["ok"]
    assert not mc01.quota_check(rows, sku="DataZoneManagedCompute", needed=1)["ok"]


def test_mc01_step2_resumes_an_active_receipt_instead_of_refusing(tmp_path, monkeypatch):
    first, resumed = mc01.start_or_resume(tmp_path, S(), 3.95)
    assert not resumed
    first.data["status"] = "active"
    first.save()
    again, resumed = mc01.start_or_resume(tmp_path, S(), 3.95)
    assert resumed and again.data["plan"]["name"] == first.data["plan"]["name"]


def test_mc02_adapter_setting_parses_and_rejects_bad_values():
    assert mc02.adapter_models("sft=model_a, rft=model_b") == (("sft", "model_a"), ("rft", "model_b"))
    assert mc02.adapter_models("") == mc02.BUILD_ADAPTERS
    for bad in ("sft", "a=x,a=y", ",".join(f"l{i}=m{i}" for i in range(9)),
                "my sft=model_a", "v1.0=model_a", "-sft=model_a", "a" * 21 + "=model_a"):
        with pytest.raises(ValueError):
            mc02.adapter_models(bad)
    assert mc02.adapter_models("rft-5=m," + "a" * 20 + "=n")[1][0] == "a" * 20
    assert [a.name for a in mc02.new_plan("ab12c", "sft=model_a").adapters] == ["fsi-mc02-sft-ab12c"]


def test_mc02_schema_check_is_stricter_than_parsing():
    assert mc02.schema_check('{"code": "DSP-AC-04"}', "dispute")["schema_valid"]
    assert not mc02.schema_check('{"code": "DSP-AC-04", "note": "x"}', "dispute")["schema_valid"]
    assert not mc02.schema_check('{"code": "NOT-A-CODE"}', "dispute")["schema_valid"]
    assert not mc02.schema_check('Sure! {"code": "DSP-AC-04"}', "dispute")["schema_valid"]


def test_mc02_g4_fails_on_schema_invalid_answers_and_holds_without_schema_evidence():
    plan = mc02.new_plan("ab12c")
    cases = ["a-code-test-0000", "a-code-test-0001", "a-code-test-0002"]
    for g in mc02.score_gates(gate_rows(plan, cases, schema_valid=False), plan, cases, spend_usd=10.0)["candidates"].values():
        assert g["G4"]["status"] == "fail" and g["decision"]["decision"] == "reject"
    rows = [{k: v for k, v in r.items() if k != "schema_valid"} for r in gate_rows(plan, cases)]
    for g in mc02.score_gates(rows, plan, cases, spend_usd=10.0)["candidates"].values():
        assert g["G4"]["status"] == "not_evaluated" and g["decision"]["decision"] == "hold"


def test_mc02_gates_run_on_two_repeats_of_the_same_cases():
    plan = mc02.new_plan("ab12c")
    cases = ["a-code-test-0000", "a-code-test-0001", "a-code-test-0002"]
    rows = [{"arm": arm, "case_id": c, "repeat_id": rep, "score": 1.0 if (arm != "base" or i) else 0.0,
             "parsed": True, "schema_valid": True, "error": None, "latency_seconds": 0.5,
             "input_safety": {"passed": True}, "output_safety": {"passed": True}}
            for arm in ["base", *(a.name for a in plan.adapters)] for i, c in enumerate(cases) for rep in ("1", "2")]
    out = mc02.score_gates(rows, plan, cases, spend_usd=10.0)
    assert set(out["candidates"]) == {a.name for a in plan.adapters}
    for g in out["candidates"].values():
        assert g["G4"]["status"] == "pass"
        assert g["decision"]["decision"] in {"promote", "reject", "hold"}
