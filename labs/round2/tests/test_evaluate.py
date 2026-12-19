"""Contract tests use invented fixtures, never workshop held-out item contents."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

import pytest

from labs.round2 import evaluate as e


SCHEMA = {"type": "object", "properties": {"code": {"enum": ["A", "B", "UNKNOWN"]}},
          "required": ["code"], "additionalProperties": False}


def record(i=0, *, split="val", pack="a-code"):
    return {"id": f"item-{i:04}", "pack": pack, "split": split, "source_sha256": "fixture-source",
            "variant": "round2" if split == "val" else None,
            "subtask": "fixture", "difficulty": "fixture",
            "messages": [{"role": "system", "content": "Return a code."},
                         {"role": "user", "content": f"Invented document {i}"}],
            "input": f"Invented document {i}", "gold": {"code": "A"}, "schema": deepcopy(SCHEMA)}


def scored(i=0, output='{"code":"A"}', *, split="val", second=None):
    second = output if second is None else second
    return e.score_samples(record(i, split=split), [
        {"sample_id": f"{i}-first", "output": output},
        {"sample_id": f"{i}-second", "output": second}], "code")


def cohort(n=200, *, split="val", errors=0, invalid=0):
    return [scored(i, "" if i < invalid else '{"code":"B"}' if i < errors else '{"code":"A"}',
                   split=split) for i in range(n)]


def candidate(name, rows, *, epochs=1, lr=.3, status="complete"):
    return {"candidate_id": name, "pack": "a-code", "epochs": epochs,
            "learning_rate_multiplier": lr, "status": status, "rows": rows}


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data) + "\n", encoding="utf-8")


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fixture(root, *, split="val", variant="round2"):
    pack = root / "data/packs/a-code"
    schema = root / "data/schemas/a-code.fixture.schema.json"
    prompt = root / "data/prompts/a-code.fixture.system.txt"
    write_json(schema, SCHEMA)
    prompt.parent.mkdir(parents=True, exist_ok=True)
    prompt.write_text("Return a code.\n", encoding="utf-8")
    original = {"pack": "a-code", "taxonomies": {}, "counts": {}, "sha256": {
        "../../schemas/a-code.fixture.schema.json": digest(schema),
        "../../prompts/a-code.fixture.system.txt": digest(prompt)}}
    n = e.SIZES[split]
    metadata, rows = [], []
    expected_split = ("r2-val" if variant == "round2" else "r2c-val") if split == "val" else split
    for i in range(n):
        r = record(i, split=split)
        metadata.append({"id": r["id"], "pack": "a-code", "split": expected_split,
                         "subtask": "fixture", "difficulty": "fixture", "target": r["gold"]})
        rows.append({"messages": [*r["messages"], {"role": "assistant", "content": json.dumps(r["gold"])}]})
    if split == "sealed-v2":
        folder = pack / "sealed-v2"
        write_jsonl(folder / "sealed.jsonl", rows)
        write_jsonl(folder / "sealed.meta.jsonl", metadata)
        write_jsonl(folder / "src.jsonl", [{"fixture": True} for _ in rows])
        paths = [folder / name for name in ("src.jsonl", "sealed.jsonl", "sealed.meta.jsonl")]
        index = root / "data/packs/SEALED-V2.sha256"
        index.write_text("".join(f"{digest(p)}  {p.relative_to(root).as_posix()}\n" for p in paths), encoding="utf-8")
    else:
        folder = pack / variant if split == "val" else pack
        write_jsonl(folder / f"{split}.jsonl", rows)
        write_jsonl(folder / f"{split}.meta.jsonl", metadata)
        manifest = {"pack": "a-code", "round": 2, "counts": {split: {"total": n}}, "sha256": {
            f"{split}.jsonl": digest(folder / f"{split}.jsonl"),
            f"{split}.meta.jsonl": digest(folder / f"{split}.meta.jsonl")}}
        if split == "val":
            write_json(folder / "manifest.json", manifest)
        else:
            original["sha256"].update(manifest["sha256"])
            original["counts"].update(manifest["counts"])
    write_json(pack / "manifest.json", original)
    return folder


@pytest.mark.parametrize("split,variant", [("val", "round2"), ("val", "round2-c"),
    ("test", "round2"), ("realistic", "round2"), ("sealed-v2", "round2")])
def test_loader_checks_each_format_and_never_sends_gold(tmp_path, split, variant):
    fixture(tmp_path, split=split, variant=variant)
    rows = e.load_records("a-code", split, variant, root=tmp_path)
    assert len(rows) == e.SIZES[split]
    assert all([m["role"] for m in r["messages"]] == ["system", "user"] for r in rows)
    assert all(r["gold"] == {"code": "A"} for r in rows)
    assert len({r["source_sha256"] for r in rows}) == 1


def test_validation_loader_does_not_read_other_splits(tmp_path, monkeypatch):
    fixture(tmp_path)
    original = Path.read_bytes
    def guarded(path):
        assert "sealed-v2" not in str(path)
        assert path.name not in {"test.jsonl", "realistic.jsonl", "train.jsonl"}
        return original(path)
    monkeypatch.setattr(Path, "read_bytes", guarded)
    assert len(e.load_records("a-code", "val", root=tmp_path)) == 200


def test_loader_rejects_changed_hash_before_parsing(tmp_path):
    folder = fixture(tmp_path)
    (folder / "val.jsonl").write_text("not JSON\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Frozen hash changed"):
        e.load_records("a-code", "val", root=tmp_path)


def test_loader_rejects_changed_metadata_gold_even_with_fresh_manifest(tmp_path):
    folder = fixture(tmp_path)
    path = folder / "val.meta.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    rows[0]["target"]["code"] = "B"
    write_jsonl(path, rows)
    manifest = json.loads((folder / "manifest.json").read_text())
    manifest["sha256"][path.name] = digest(path)
    write_json(folder / "manifest.json", manifest)
    with pytest.raises(ValueError, match="Gold and metadata disagree"):
        e.load_records("a-code", "val", root=tmp_path)


def test_reasoning_is_not_promoted_and_second_answer_does_not_repair_first():
    row = e.score_samples(record(), [
        {"sample_id": "one", "output": "", "diagnostics": {"reasoning_content": '{"code":"A"}'}},
        {"sample_id": "two", "output": '{"code":"A"}'}], "code")
    assert row["empty"] and row["invalid"] and not row["correct"]
    assert row["output"] == "" and row["agreement_score"] == 0


def test_error_response_cannot_contribute_a_successful_partial_answer():
    sample = {"sample_id": "one", "output": '{"code":"A"}', "error": {"type": "transport"}}
    row = e.score_samples(record(), [sample], "code")
    assert row["invalid"] and not row["correct"]
    assert row["samples"][0]["output"] == sample["output"]
    assert e.summarize([row], "code")["accuracy"] == 0


def test_request_errors_are_separate_from_empty_and_still_fail_full_validation_gate():
    rows = cohort()
    rows[0] = e.score_samples(record(0), [{"sample_id": "error-0", "output": "",
        "error": {"type": "RateLimitError", "status_code": 429}}], "code")
    rows[1] = e.score_samples(record(1), [{"sample_id": "empty-1", "output": "  ", "error": None}], "code")
    assert not rows[0]["empty"] and rows[0]["invalid"] and not rows[0]["correct"]
    assert rows[1]["empty"] and rows[1]["invalid"] and not rows[1]["correct"]
    result = e.summarize(rows, "code")
    assert result["first_attempt_n"] == 200
    assert result["request_error_n"] == result["empty_n"] == 1
    assert result["empty_rate"] == .005
    assert result["invalid_n"] == 2 and result["invalid_rate"] == .01
    assert result["empty_or_invalid_n"] == 2 and not result["invalid_below_one_percent"]
    selected = e.select_candidate([candidate("errors", rows)], [r["id"] for r in rows], required_epochs=None)
    assert selected["status"] == "no_eligible_candidate"


@pytest.mark.parametrize("output", ["", "  ", '{"code":"UNKNOWN"}', '{"wrong":"A"}',
    '{"code":"A","code":"A"}', "not JSON"])
def test_invalid_and_abstaining_agreements_are_never_accepted(output):
    assert scored(output=output)["agreement_score"] == 0


def test_agreement_ignores_gold_and_uses_semantic_json_equality():
    r = record()
    samples = [{"sample_id": "one", "output": '{ "code": "B" }'},
               {"sample_id": "two", "output": '{"code":"B"}'}]
    row = e.score_samples(r, samples, "code")
    assert row["agreement_score"] == 1 and not row["correct"]
    r["gold"] = {"code": "B"}
    assert e.score_samples(r, samples, "code")["agreement_score"] == 1


def test_reusing_one_request_for_agreement_is_rejected():
    samples = [{"sample_id": "one", "output": '{"code":"A"}', "request_id": "same"},
               {"sample_id": "two", "output": '{"code":"A"}', "request_id": "same"}]
    with pytest.raises(ValueError, match="One service response"):
        e.score_samples(record(), samples, "code")


def test_gate_calibration_is_validation_only_and_requires_full_unique_set():
    for rows in [cohort(199), cohort(200, split="test"), [scored()] * 200]:
        with pytest.raises(ValueError):
            e.calibrate_gate(rows)
    rows = cohort()
    rows[-1]["split"] = "sealed-v2"
    with pytest.raises(ValueError):
        e.calibrate_gate(rows)


def test_gate_is_frozen_even_if_test_precision_fails():
    gate = e.calibrate_gate(cohort())
    assert gate["threshold"] == 1
    assert gate["precision_ci95"]["low"] < .99
    before = deepcopy(gate)
    result = e.gate_metrics(cohort(20, split="realistic", errors=1), gate)
    assert result["coverage"] == 1 and result["precision"] == .95
    assert result["auto_share_at_99pct_precision"] == 0
    assert gate == before
    gate["threshold"] = None
    with pytest.raises(ValueError, match="Gate is changed"):
        e.gate_metrics(cohort(20, split="realistic"), gate)


def test_gate_accepts_none_after_low_validation_precision():
    gate = e.calibrate_gate(cohort(errors=3))
    assert gate["threshold"] is None
    metrics = e.gate_metrics(cohort(20, split="realistic"), gate)
    assert metrics["accepted_n"] == 0
    assert metrics["precision"] is None and metrics["precision_ci95"]["low"] is None


def test_summary_reports_first_attempt_empty_invalid_and_wilson():
    rows = cohort(20, split="realistic", invalid=2)
    result = e.summarize(rows, "code")
    assert result["empty_rate"] == .1 and result["invalid_rate"] == .1
    assert result["schema_valid_rate"] == .9
    assert result["invalid_rate_ci95"]["low"] < .1 < result["invalid_rate_ci95"]["high"]


def test_selection_records_failures_and_rejects_two_invalid_in_200():
    good = cohort(errors=10, invalid=1)
    high_score_bad_format = cohort(invalid=2)
    result = e.select_candidate([
        candidate("ep1", good), candidate("ep2", high_score_bad_format, epochs=2),
        candidate("ep3", [], epochs=3, status="failed")], [r["id"] for r in good])
    assert result["selected_candidate_id"] == "ep1"
    assert len(result["runs"]) == 3
    assert result["runs"][1]["reason"] == "first-attempt invalid rate is not below 1%"
    assert not result["runs"][2]["eligible"]


def test_selection_tie_break_and_no_eligible_status():
    rows = cohort()
    ids = [r["id"] for r in rows]
    result = e.select_candidate([candidate("ep3", rows, epochs=3),
                                 candidate("ep1", rows)], ids, required_epochs=None)
    assert result["selected_candidate_id"] == "ep1"
    result = e.select_candidate([candidate("invalid", cohort(invalid=2))], ids, required_epochs=None)
    assert result["status"] == "no_eligible_candidate" and result["selected_candidate_id"] is None


def test_extraction_selection_prefers_field_f1_over_record_exact_match():
    def extract_rows(exact, partial):
        rows = []
        for i in range(200):
            r = record(i, pack="a-extract")
            r["schema"] = {"type": "object", "properties": {
                "x": {"type": "string"}, "y": {"type": "string"}},
                "required": ["x", "y"], "additionalProperties": False}
            r["gold"] = {"x": "X", "y": "Y"}
            value = {"x": "X" if i < exact + partial else "wrong",
                     "y": "Y" if i < exact else "wrong"}
            rows.append(e.score_samples(r, [{"sample_id": str(i), "output": json.dumps(value)}], "extract"))
        return rows
    a, b = extract_rows(100, 0), extract_rows(80, 120)
    ca, cb = candidate("higher-exact", a), candidate("higher-field-f1", b, epochs=2)
    ca["pack"] = cb["pack"] = "a-extract"
    result = e.select_candidate([ca, cb], [r["id"] for r in a], required_epochs=None)
    assert result["selected_candidate_id"] == "higher-field-f1"
    assert result["primary_metric"] == "field_f1"
    assert result["runs"][0]["exact_match"] > result["runs"][1]["exact_match"]
    assert result["runs"][0]["primary_value"] < result["runs"][1]["primary_value"]


@pytest.mark.parametrize("rows", [cohort(199), cohort(200, split="test"), [scored()] * 200])
def test_selection_refuses_incomplete_duplicate_or_heldout_rows(rows):
    with pytest.raises(ValueError):
        e.select_candidate([candidate("bad", rows)], [f"item-{i:04}" for i in range(200)], required_epochs=None)


def test_selection_refuses_different_sources_and_too_many_learning_rates():
    a, b = cohort(), cohort()
    for row in b:
        row["source_sha256"] = "different-source"
    ids = [r["id"] for r in a]
    with pytest.raises(ValueError, match="different validation sources"):
        e.select_candidate([candidate("a", a), candidate("b", b)], ids, required_epochs=None)
    with pytest.raises(ValueError, match="At most two"):
        e.select_candidate([candidate(str(lr), a, lr=lr) for lr in (.2, .3, .5)], ids, required_epochs=None)


def test_final_selection_requires_terminal_complete_epoch_grid():
    rows = cohort()
    ids = [r["id"] for r in rows]
    with pytest.raises(ValueError, match="complete predeclared epoch grid"):
        e.select_candidate([candidate("ep1", rows)], ids)
    grid = [candidate(f"ep{ep}", rows, epochs=ep) for ep in (1, 2, 3)]
    grid[2]["status"] = "running"
    with pytest.raises(ValueError, match="every candidate is complete or failed"):
        e.select_candidate(grid, ids)
    grid[2].update(status="failed", rows=[])
    assert e.select_candidate(grid, ids)["selected_candidate_id"] == "ep1"


def test_request_tie_prefers_medium_before_high_regardless_of_id():
    rows = cohort()
    high, medium = candidate("aaa-high", rows), candidate("zzz-medium", rows)
    high["request_options"] = {"reasoning_effort": "high", "max_completion_tokens": 8192}
    medium["request_options"] = {"reasoning_effort": "medium", "max_completion_tokens": 8192}
    result = e.select_candidate([high, medium], [r["id"] for r in rows], required_epochs=None)
    assert result["selected_candidate_id"] == "zzz-medium"


def test_selection_chooses_fewer_epochs_when_paired_delta_to_best_includes_zero():
    grid = [candidate(f"ep{ep}", cohort(errors=5-ep), epochs=ep) for ep in (1, 2, 3)]
    result = e.select_candidate(grid, [f"item-{i:04}" for i in range(200)])
    assert result["point_best_candidate_id"] == "ep3"
    assert result["selected_candidate_id"] == "ep1"
    first = result["runs"][0]
    interval = first["paired_primary_delta_to_best"]
    assert interval["confidence"] == .95 and interval["ci_low"] <= 0 <= interval["ci_high"]
    assert first["within_best_validation_ci"]
    assert "Exploratory" in first["comparison_scope"]


def test_selection_does_not_prefer_shorter_run_when_paired_primary_gain_excludes_zero():
    grid = [candidate("ep1", cohort(errors=100)), candidate("ep2", cohort(errors=50), epochs=2),
            candidate("ep3", cohort(), epochs=3)]
    result = e.select_candidate(grid, [f"item-{i:04}" for i in range(200)])
    assert result["selected_candidate_id"] == "ep3"
    assert not result["runs"][0]["within_best_validation_ci"]
    assert result["runs"][0]["paired_primary_delta_to_best"]["ci_low"] > 0


def test_paired_comparison_aligns_ids_and_reports_fixed_gate_coverage():
    a, b = cohort(20, split="realistic", errors=2), cohort(20, split="realistic")
    gate = e.calibrate_gate(cohort())
    result = e.compare_rows(a, list(reversed(b)), "code", base_gate=gate, tuned_gate=gate, resamples=100)
    assert result["accuracy"]["difference"] == pytest.approx(.1)
    assert result["accuracy"]["confidence"] == .95
    assert result["acceptance_coverage"]["difference"] == 0
    assert result["correctly_accepted_share"]["difference"] == pytest.approx(.1)
    b[0]["gold"] = {"code": "B"}
    with pytest.raises(ValueError, match="Paired item"):
        e.compare_rows(a, b, "code", resamples=10)
