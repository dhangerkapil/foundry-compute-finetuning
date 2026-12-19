"""The committed gold ceiling is reproducible from the non-sealed splits."""
import json
from pathlib import Path

from labs.lab03_agents import ceiling

ROOT = Path(__file__).resolve().parents[3]


def test_committed_ceiling_matches_a_fresh_count():
    committed = json.loads((ROOT / "evidence/v2/hc5/gold-stp-ceiling.json").read_text(encoding="utf-8"))
    assert ceiling.ceiling() == committed


def test_optimizer_split_cannot_reach_a_thirty_case_floor():
    splits = ceiling.ceiling()["splits"]
    assert splits["3D fnol optimizer"]["gold_straight_through"] < 30
    assert splits["3A dispute optimizer"]["gold_straight_through"] < 30


def test_dispute_ingress_uses_each_transactions_own_notice_and_no_guessed_cycle():
    from labs.lab03_agents.ingress import ingress
    meta = {"id": "x", "meta": {"locale": "US", "notice": {"date": "2026-05-02"},
                                "transaction_codes": ["DSP-GS-06", "DSP-AP-01"],
                                "rules": {"transactions": [{"code": "DSP-GS-06"},
                                                           {"code": "DSP-AP-01", "notice_date": "2026-05-09"}]}}}
    assert ingress("3A", "dispute", meta) == {"locale": "US", "transaction_notice_dates": ["2026-05-02", "2026-05-09"]}
