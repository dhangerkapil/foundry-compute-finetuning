"""Example-report tests use invented rows, never workshop dataset contents."""
from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
import random

import mistune
import pytest

from fsi_ft.evaluate import extraction_metrics
from labs.round2 import evaluate
from labs.round2 import report_details as details
from labs.round2.tests.test_evaluate import record


def make_row(i, split, role, correct, *, output=None, error=None, second=None, pack="a-code"):
    value = record(i, split=split, pack=pack)
    value["id"] = split + "-" + value["id"]
    value["source_sha256"] = "fixture-source-" + split
    samples = []
    for index in (0, 1):
        text = json.dumps({"code": "A" if correct else "B"})
        if index == 0 and output is not None:
            text = output
        if index == 1 and second is not None:
            text = second
        samples.append({"output": text, "error": error if index == 0 else None,
            "sample_id": f"{role}-{split}-{i}-{index}", "sample_index": index,
            "request_sha256": f"fixture-request-{role}-{split}-{i}-{index}",
            "captured_at": "2026-12-11T00:30:00Z", "attempts": 1, "sdk_max_retries": 0,
            "finish_reason": "stop"})
    return evaluate.score_samples(value, samples, "code")


def world(n=8, mode="mixed"):
    data = {role: {} for role in details.ROLES}
    for role in details.ROLES:
        for split in details.SPLITS:
            rows = []
            for i in range(n):
                if mode == "mixed":
                    correct = i in (0, 1, 2, 3, 4, 7) if role == "round2" else i in (5, 7)
                elif mode == "wins":
                    correct = role == "round2"
                else:
                    correct = False
                rows.append(make_row(i, split, role, correct))
            data[role][split] = rows
    return data


def examples(manifest, reference="base20b"):
    groups = manifest["comparisons"][reference]["selected"]
    return groups["wins"] + groups["non_improvements"]


def test_five_wins_two_regressions_and_full_counts_for_both_references():
    data = world()
    before = deepcopy(data)
    result = details.build(data, pack="a-code", fixture=True)
    assert data == before
    assert result["fixture"] is True
    assert "SYNTHETIC FIXTURE" in result["evidence_label"]
    for reference in details.REFERENCES:
        comparison = result["comparisons"][reference]
        assert comparison["shortage"] == {"wins": 0, "non_improvements": 0}
        assert [item["split"] for item in comparison["selected"]["wins"]] == ["realistic"] * 5
        negatives = comparison["selected"]["non_improvements"]
        assert [item["category"] for item in negatives] == ["regression", "regression"]
        assert [item["split"] for item in negatives] == ["realistic", "sealed-v2"]
        for split in details.SPLITS:
            assert comparison["available_by_split"][split] == {"total": 8, "win": 5,
                "regression": 1, "unchanged_correct": 1, "unchanged_incorrect": 1, "non_improvement": 3}
        assert comparison["available_totals"]["total"] == 24
        for item in examples(result, reference):
            assert set(item["models"]) == set(details.ROLES)
            assert set(item["comparisons"]) == set(details.REFERENCES)
            for role in details.ROLES:
                saved = next(row for row in data[role][item["split"]] if row["id"] == item["id"])
                assert item["models"][role]["first_sample"] == saved["samples"][0]
    result["comparisons"]["base20b"]["selected"]["wins"][0]["models"]["round2"]["first_sample"]["output"] = "changed"
    assert data == before


def test_selection_is_independent_of_input_role_split_and_row_order():
    data = world()
    expected = details.build(data, pack="a-code")
    rng = random.Random(48)
    shuffled = {role: {split: deepcopy(data[role][split]) for split in reversed(details.SPLITS)}
                for role in reversed(details.ROLES)}
    for splits in shuffled.values():
        for rows in splits.values():
            rng.shuffle(rows)
    actual = details.build(shuffled, pack="a-code")
    assert actual == expected
    assert details.markdown(actual) == details.markdown(expected)


def test_synthetic_fallback_is_explicit_and_counts_still_include_every_split():
    data = world(n=2, mode="wins")
    result = details.build(data, pack="a-code")
    for reference in details.REFERENCES:
        selected = result["comparisons"][reference]["selected"]["wins"]
        assert [row["split"] for row in selected] == ["realistic", "realistic", "sealed-v2", "sealed-v2", "test"]
        assert selected[-1]["synthetic_test"] is True
        assert selected[-1]["split_label"] == "Synthetic test"
        assert result["comparisons"][reference]["shortage"]["non_improvements"] == 2
    text = details.markdown(result)
    assert "**Synthetic test**" in text
    assert "Shown: 0 of 2 requested. Shortfall: 2." in text
    assert "none were fabricated" in text
    assert "Sealed-v2; not human gold" in text


@pytest.mark.parametrize("mode,shortage", [("wins", {"wins": 2, "non_improvements": 2}),
                                         ("unchanged", {"wins": 5, "non_improvements": 0})])
def test_shortages_do_not_relabel_or_invent_examples(mode, shortage):
    result = details.build(world(n=1, mode=mode), pack="a-code", fixture=True)
    for reference in details.REFERENCES:
        comparison = result["comparisons"][reference]
        assert comparison["shortage"] == shortage
        for group, values in comparison["selected"].items():
            assert len(values) == details.TARGETS[group] - shortage[group]
            assert len({(v["split"], v["id"]) for v in values}) == len(values)


def test_each_reference_gets_its_own_category_and_negative_cases():
    data = world(n=2, mode="wins")
    data["round1"] = deepcopy(data["round2"])
    result = details.build(data, pack="a-code")
    assert len(result["comparisons"]["base20b"]["selected"]["wins"]) == 5
    assert result["comparisons"]["round1"]["selected"]["wins"] == []
    assert result["comparisons"]["round1"]["shortage"]["wins"] == 5
    assert all(row["category"] == "unchanged_correct" for row in
               result["comparisons"]["round1"]["selected"]["non_improvements"])
    assert all(row["comparisons"]["round1"] == "unchanged_correct" for row in
               result["comparisons"]["base20b"]["selected"]["wins"])


def test_first_error_and_empty_survive_when_second_sample_is_correct():
    data = world(n=2, mode="unchanged")
    error = {"type": "TimeoutError", "message": "Saved request failure"}
    data["round2"]["realistic"][0] = make_row(0, "realistic", "round2", False,
        output="partial saved output", error=error, second='{"code":"A"}')
    data["round2"]["realistic"][1] = make_row(1, "realistic", "round2", False,
        output=" \n", second='{"code":"A"}')
    assert data["round2"]["realistic"][0]["output"] == ""
    result = details.build(data, pack="a-code")
    rows = result["comparisons"]["base20b"]["selected"]["non_improvements"]
    first, empty = [row["models"]["round2"] for row in rows]
    assert first["first_sample"]["output"] == "partial saved output"
    assert first["first_sample"]["error"] == error
    assert first["failures"] == {"incorrect": True, "empty": False, "invalid": True, "request_error": True}
    assert first["first_sample"]["sample_id"] == "round2-realistic-0-0"
    assert empty["first_sample"]["output"] == " \n"
    assert empty["failures"] == {"incorrect": True, "empty": True, "invalid": True, "request_error": False}
    assert all(not row["models"]["round2"]["correct"] for row in rows)


class Cells(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells, self.tags, self.active = [], [], None

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        if tag == "td":
            self.active = ""

    def handle_data(self, data):
        if self.active is not None:
            self.active += data

    def handle_endtag(self, tag):
        if tag == "td" and self.active is not None:
            self.cells.append(self.active)
            self.active = None


def test_saved_markup_and_whitespace_render_as_text_without_changing_manifest():
    raw = '  <script>alert("x")</script>\r\n```\n| **bold** [x](https://invalid) ` \\ & ~~end~~ &copy; &amp; &#10; <https://invalid> \\|  '
    data = world(n=2, mode="unchanged")
    data["round2"]["realistic"][0] = make_row(0, "realistic", "round2", False, output=raw)
    for role in details.ROLES:
        data[role]["realistic"][0]["input"] = raw
    result = details.build(data, pack="a-code", fixture=True)
    restored = json.loads(json.dumps(result))
    assert examples(restored)[0]["models"]["round2"]["first_sample"]["output"] == raw
    text = details.markdown(result)
    assert "````text\n" + raw + "\n````" in text
    parsed = Cells()
    parsed.feed(mistune.create_markdown(escape=True, plugins=["table"])(text))
    assert "script" not in parsed.tags
    assert json.dumps(raw, ensure_ascii=False) in parsed.cells


@pytest.mark.parametrize("pack", ["a-extract", "b-extract"])
def test_extraction_examples_do_not_call_partial_field_f1_gains_exact_wins(pack):
    gold = {"amount": "100", "currency": "USD"}
    schema = {"type": "object", "properties": {key: {"type": "string"} for key in gold},
              "required": list(gold), "additionalProperties": False}
    data = {role: {split: [] for split in details.SPLITS} for role in details.ROLES}
    for role in details.ROLES:
        for split in details.SPLITS:
            for i in range(2):
                value = record(i, split=split, pack=pack)
                value.update(id=f"{split}-{i}", gold=deepcopy(gold), schema=deepcopy(schema))
                output = {"amount": "wrong", "currency": "wrong"} if role != "round2" else (
                    {"amount": "100", "currency": "wrong"} if i == 0 else gold)
                sample = {"output": json.dumps(output), "error": None,
                          "sample_id": f"{role}-{split}-{i}-first", "sample_index": 0}
                data[role][split].append(evaluate.score_samples(value, [sample], "extract"))
    base = data["base20b"]["realistic"][0]
    partial = data["round2"]["realistic"][0]
    assert extraction_metrics([gold], [partial["output"]])["field_f1"] > extraction_metrics(
        [gold], [base["output"]])["field_f1"]
    assert base["correct"] is partial["correct"] is False
    result = details.build(data, pack=pack, fixture=True)
    for reference in details.REFERENCES:
        comparison = result["comparisons"][reference]
        for split in details.SPLITS:
            assert comparison["available_by_split"][split] == {"total": 2, "win": 1,
                "regression": 0, "unchanged_correct": 0, "unchanged_incorrect": 1, "non_improvement": 1}
        negatives = comparison["selected"]["non_improvements"]
        assert all(row["category"] == "unchanged_incorrect" and row["id"].endswith("-0")
                   for row in negatives)
        assert all(row["id"].endswith("-1") for row in comparison["selected"]["wins"])
        assert negatives[0]["gold"] == gold
        assert negatives[0]["models"]["round2"]["first_sample"]["output"] == partial["samples"][0]["output"]
    assert "not field F1" in details.markdown(result)


@pytest.mark.parametrize("mutation,match", [
    ("duplicate", "unique IDs"), ("missing_id", "same complete item IDs"),
    ("missing_split", "all three evaluation splits"), ("empty_split", "nonempty"),
    ("input", "metadata or input"), ("gold", "gold or source"),
    ("sample_index", "first sample"), ("output", "explicit string"),
    ("sample_id", "sample needs its ID"), ("score", "boolean scores"),
    ("empty_flag", "empty flag"), ("pack", "pack or split")])
def test_incomplete_or_mismatched_saved_rows_are_rejected(mutation, match):
    data = world()
    rows = data["base20b"]["realistic"]
    if mutation == "duplicate":
        rows.append(deepcopy(rows[0]))
    elif mutation == "missing_id":
        rows.pop()
    elif mutation == "missing_split":
        del data["round1"]["test"]
    elif mutation == "empty_split":
        rows.clear()
    elif mutation in ("input", "gold", "pack"):
        rows[0][mutation] = "different"
    elif mutation in ("sample_index", "output", "sample_id"):
        rows[0]["samples"][0][mutation] = {"sample_index": 1, "output": None, "sample_id": ""}[mutation]
    elif mutation == "score":
        rows[0]["correct"] = 1
    else:
        rows[0]["empty"] = True
    with pytest.raises(ValueError, match=match):
        details.build(data, pack="a-code")


def test_no_file_network_or_dataset_loading(monkeypatch):
    data = world()
    def forbidden(*args, **kwargs):
        raise AssertionError("Example reporting must use only the provided saved rows")
    monkeypatch.setattr("builtins.open", forbidden)
    monkeypatch.setattr(Path, "read_text", forbidden)
    monkeypatch.setattr(Path, "read_bytes", forbidden)
    monkeypatch.setattr("socket.socket", forbidden)
    monkeypatch.setattr(evaluate, "load_records", forbidden)
    result = details.build(data, pack="a-code", fixture=True)
    assert "Round 2 examples" in details.markdown(result)
