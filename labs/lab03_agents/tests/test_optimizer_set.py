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


class _Reply:
    def __init__(self, status, body=None):
        self.status_code, self._body, self.text = status, body, json.dumps(body)

    def json(self):
        return self._body


def test_register_uploads_then_points_the_dataset_at_the_blob_and_retries_408(tmp_path):
    # F1048: the 3B and 3C route (startPendingUpload, blob PUT, PATCH), with the 408 the first 3B request hit.
    path = tmp_path / "optimizer-3a.jsonl"
    path.write_bytes(b'{"name": "a"}\n{"name": "b"}\n')
    replies = iter([_Reply(408), _Reply(200, {"blobReference": {
        "blobUri": "https://store/container", "credential": {"sasUri": "https://store/container?sig=secret"}}}),
        _Reply(201), _Reply(200, {"name": "lab03-opt-3a"})])
    sent = []

    def request(method, url, **kwargs):
        sent.append((method, url, kwargs))
        return next(replies)

    out = optimizer_set.register(path, "lab03-opt-3a:1", project_endpoint="https://p/api/projects/x/",
                                 token=lambda: "t", request=request, sleep=lambda s: None)
    assert out == {"dataset": "lab03-opt-3a:1", "rows": 2, "sha256": __import__("hashlib").sha256(path.read_bytes()).hexdigest()}
    assert [(m, u.split("?")[0]) for m, u, _ in sent] == [
        ("POST", "https://p/api/projects/x/datasets/lab03-opt-3a/versions/1/startPendingUpload")] * 2 + [
        ("PUT", "https://store/container/lab03-opt-3a.jsonl"),
        ("PATCH", "https://p/api/projects/x/datasets/lab03-opt-3a/versions/1")]
    assert sent[2][1].endswith("?sig=secret") and sent[2][2]["content"] == path.read_bytes()
    assert json.loads(sent[3][2]["content"]) == {"type": "uri_file",
                                                 "dataUri": "https://store/container/lab03-opt-3a.jsonl"}


def test_register_stops_on_a_refusal_without_printing_the_signature(tmp_path):
    path = tmp_path / "rows.jsonl"
    path.write_bytes(b"{}\n")
    replies = iter([_Reply(200, {"blobReference": {"blobUri": "https://s/c", "credential": {"sasUri": "https://s/c?sig=x"}}}),
                    _Reply(403, {"error": "denied"})])
    try:
        optimizer_set.register(path, "d:1", project_endpoint="https://p", token=lambda: "t",
                               request=lambda m, u, **k: next(replies), sleep=lambda s: None)
    except SystemExit as stop:
        assert "403" in str(stop) and "sig=" not in str(stop)
    else:
        raise AssertionError("a refused upload must stop")
