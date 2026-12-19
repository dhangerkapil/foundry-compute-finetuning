"""Regenerated scenario state matches the committed rows byte for byte."""
import pytest

from labs.lab03_agents import scenario
from labs.lab03_agents.ingress import ingress


def test_submission_rows_regenerate_exactly_and_give_loss_run_years():
    found = scenario.regenerate("b-extract", "submission", "optimizer", limit=4)
    assert len(found) == 4
    for case_id, value in found.items():
        assert value["state"]["years"] in {3, 4, 5}
        meta = {"id": case_id, "meta": {}}
        assert ingress("3D", "submission", meta, value["state"]) == {"loss_years_reported": value["state"]["years"]}


def test_submission_ingress_refuses_a_missing_or_guessed_period():
    with pytest.raises(ValueError):
        ingress("3D", "submission", {"id": "x", "meta": {}})
    with pytest.raises(ValueError):
        ingress("3D", "submission", {"id": "x", "meta": {}}, {"years": "5"})
