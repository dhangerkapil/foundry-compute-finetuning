"""Lab 3B gold on the joint rows: regenerated ingress, rules-derived tickets and the recorded ceiling."""
import json

from labs.lab03_agents import ceiling, gold, ingress, scenario

ROOT = gold.ROOT


def test_ingress_is_the_booking_record_and_gold_shows_no_difference():
    states = scenario.settlement_joint_states("optimizer")
    assert len(states) == 40 and all(s["state"]["live_matches_booking"] for s in states.values())
    cases = gold.cases("3B", "optimizer")
    assert [c["case_id"] for c in cases] == sorted(states, key=lambda i: int(i.rsplit("-", 1)[1]))
    for case in cases:
        assert set(case["context"]) - {"raw_text"} == {"expected_pset", "expected_counterparty_bic",
                                                       "expected_quantity", "market"}
        assert case["ticket_gold"]["differences"] == []
        assert case["ticket_gold"]["primary_code"] == case["code_gold"]["code"][0]


def test_a_superseded_quantity_gives_the_mismatch_and_its_abstention():
    case = next(c for c in gold.cases("3B", "optimizer", limit=5) if c["code_gold"]["code"][0] != "SBR-TDM-01")
    target = json.loads(json.dumps(case["extract_gold"]))
    target["quantity"]["value"] = str(int(case["context"]["expected_quantity"]) + 100)
    from labs.lab03_agents import tools
    out = tools.apply_rules(tools.family("3B", "settlement"), {"raw": json.dumps(target)},
                            {"raw": json.dumps(case["code_gold"])}, case["context"])
    assert out["ticket"]["differences"] == ["QUANTITY_MISMATCH"]
    assert "QUANTITY_MISMATCH_UNEXPLAINED" in out["abstentions"] and not out["ticket"]["stp"]


def test_the_recorded_ceiling_matches_a_fresh_count():
    recorded = json.loads((ROOT / "evidence/v2/hc5/3B/gold-stp-ceiling.json").read_text(encoding="utf-8"))
    assert recorded == json.loads(json.dumps(ceiling.joint_ceiling("3B"), sort_keys=True))
    assert recorded["release_policy_judgeable"] is False
