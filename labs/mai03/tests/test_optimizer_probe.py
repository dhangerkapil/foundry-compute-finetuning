"""Offline checks of the D1 Agent Optimizer probe (optimizer_probe.py). Nothing reaches Azure."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import optimizer_probe as p  # noqa: E402
import serving as s  # noqa: E402


def test_the_agent_runs_the_incumbent_and_gpt_5_4_optimizes_and_judges():
    body = p.job_body()
    config = body["optimization_configuration"]
    assert body["target_configuration"] == {"type": "foundry_agent", "name": p.AGENT}
    assert config["baseline_agent_configuration"]["current_model"] == s.NAME
    assert body["optimization_model_configuration"]["model"] == p.OPTIMIZATION_MODEL
    assert config["evaluation_configuration"]["evaluation_model"]["model"] == p.OPTIMIZATION_MODEL
    assert p.OPTIMIZATION_SPEC["model"] == "gpt-5.4"  # on the optimizer's supported list
    assert config["candidate_search_configuration"] == {"max_candidates": 1}
    assert config["agent_optimization_space"] == {"target_attributes": ["instructions"]}


def test_every_probe_resource_is_a_t92_workshop_name():
    for name in (p.AGENT, p.OPTIMIZATION_MODEL, p.AGENT_MODEL):
        assert name.startswith("fsi-mai03-") and name.endswith("-92a")
    assert p.OWNER == "T92"


def test_the_receipt_keeps_no_identity_ids():
    if not p.RECEIPT.exists():
        return
    text = p.RECEIPT.read_text("utf-8")

    def walk(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if key in p.scrub.__globals__["IDENTITY_KEYS"]:
                    assert item == "<redacted>", key
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)
    walk(json.loads(text))
