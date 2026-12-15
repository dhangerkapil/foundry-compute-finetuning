"""The optimizer dataset uses the optimizer split only, sends no gold in the query, and is deterministic."""
import json

from labs.lab03_agents import optimizer_set


def test_rows_are_optimizer_only_with_gold_in_criteria_not_queries():
    rows = optimizer_set.rows("3D", limit=2)
    assert len(rows) == 4 and all("-optimizer-" in r["name"] for r in rows)
    for row in rows:
        query = json.loads(row["query"])
        assert set(query) == {"case_id", "lab", "subtask", "ingress", "packet"}
        names = [c["name"] for c in row["criteria"]]
        assert names[:4] == ["release_decision", "flags", "queue", "used_tools"] and "codes" in names
    assert optimizer_set.rows("3D", limit=2) == rows


def test_dispute_rows_carry_one_criterion_per_transaction():
    for row in optimizer_set.rows("3A", limit=3):
        query = json.loads(row["query"])
        count = len(query["ingress"]["transaction_notice_dates"])
        assert sum(c["name"].startswith("transaction_") for c in row["criteria"]) == count


def test_each_row_carries_its_criteria_as_the_task_level_rubric():
    for lab in ("3A", "3D"):
        for row in optimizer_set.rows(lab, limit=2):
            assert row["test_case_rubric"] == [{"id": c["name"], "description": c["instruction"], "weight": 1}
                                               for c in row["criteria"]]
            assert 1 <= len(row["test_case_rubric"]) <= optimizer_set.RUBRIC_LIMIT
