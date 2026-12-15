"""Offline parity and adversarial checks for the standalone UC2 RFT grader."""

from __future__ import annotations

import ast
from copy import deepcopy
import json

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.hc4 import r0, rft_grader


@pytest.fixture(scope="module")
def optimizer_cases():
    return [(pack, case) for pack in ("a-code", "b-code")
            for case in r0.load_records(pack, split="optimizer")]


def reward(output, reference):
    return rft_grader.grade({"output_text": output}, {"reference_coding": reference})


def rebound(case):
    case["binding_sha256"] = canonical_hash({k: v for k, v in case.items() if k != "binding_sha256"})
    return case


def test_payload_is_standalone_stdlib_python_and_keeps_documented_shape(optimizer_cases):
    payload = rft_grader.grader_config()
    assert set(payload) == {"name", "type", "source"} and payload["type"] == "python"
    tree = ast.parse(payload["source"])
    imports = [node for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))]
    assert len(imports) == 1 and isinstance(imports[0], ast.Import)
    assert [name.name for name in imports[0].names] == ["json"]
    isolated = {}
    exec(compile(payload["source"], "<standalone-test>", "exec"), isolated)
    case = optimizer_cases[0][1]
    reference = rft_grader.reference_for_record(case)
    assert isolated["grade"]({"output_text": json.dumps(case["gold"])}, {"reference_coding": reference}) == 1


def test_all_optimizer_gold_and_mutations_match_r0_native_grade(optimizer_cases):
    counts = {"empty": 0, "multi": 0, "transactions": 0}
    for pack, case in optimizer_cases:
        reference = rft_grader.reference_for_record(case)
        gold = case["gold"]
        variants = [deepcopy(gold), {**gold, "unknown_property": "not permitted"}, {},
                    {**gold, "code": None}, {**gold, "code": 0}, {**gold, "code": [True]},
                    {**gold, "code": ["not-an-allowed-code"]}]
        codes = gold["code"]
        if not codes:
            counts["empty"] += 1
        if len(codes) > 1:
            counts["multi"] += 1
            wrong_primary = deepcopy(gold)
            wrong_primary["code"] = [codes[1], codes[0], *codes[2:]]
            variants.append(wrong_primary)
            reordered_rest = deepcopy(gold)
            reordered_rest["code"] = [codes[0], *reversed(codes[1:])]
            variants.append(reordered_rest)
        if "transaction_codes" in gold:
            counts["transactions"] += 1
            missing = deepcopy(gold)
            del missing["transaction_codes"]
            variants.append(missing)
            assignments = gold["transaction_codes"]
            if len(set(assignments)) > 1:
                wrong = deepcopy(gold)
                i = next(i for i, value in enumerate(assignments) if value != assignments[0])
                wrong["transaction_codes"][0], wrong["transaction_codes"][i] = assignments[i], assignments[0]
                variants.append(wrong)
        for variant in variants:
            output = json.dumps(variant)
            assert reward(output, reference) == r0.grade(output, case, pack)["score"], (pack, case["source_id"], variant)
        assert reward(json.dumps(gold), reference) == 1
    assert all(count > 0 for count in counts.values())


@pytest.mark.parametrize("output", [
    "", "not json", "[]", "null", '"a code"', '{"code": NaN}', '{"code": Infinity}',
    '{"code": -Infinity}', '{"code": 1e999}', '{"code": [], "code": []}',
    '{"code": [["DSP-AP-02"]]}', '{"code": {"nested": "DSP-AP-02"}}',
    '```json\n{"code": []}\n```', '{"code": []} trailing',
])
def test_malformed_or_coercible_outputs_never_earn_reward(optimizer_cases, output):
    pack, case = optimizer_cases[0]
    reference = rft_grader.reference_for_record(case)
    assert reward(output, reference) == 0
    assert reward(output, reference) == r0.grade(output, case, pack)["score"]


def test_bounds_uniqueness_and_transaction_multiplicity_follow_native_schema(optimizer_cases):
    pack, case = next((p, c) for p, c in optimizer_cases if "transaction_codes" in c["gold"])
    reference = rft_grader.reference_for_record(case)
    gold = deepcopy(case["gold"])
    for field, rule in reference["fields"].items():
        assert rule["labels"] == sorted(set(case["schema"]["properties"][field]["items"]["enum"]))
        output = deepcopy(gold)
        output[field] = [rule["labels"][0]] * (rule["max_items"] + 1)
        assert reward(json.dumps(output), reference) == 0
        output[field] = []
        assert reward(json.dumps(output), reference) == 0
    duplicate = deepcopy(gold)
    duplicate["code"].append(duplicate["code"][0])
    assert reward(json.dumps(duplicate), reference) == 0
    assert reference["fields"]["code"]["unique_items"] is True
    assert reference["fields"]["transaction_codes"]["unique_items"] is False


@pytest.mark.parametrize("mutation", ["unknown_keyword", "non_string_items", "open_object", "extra_field", "wrong_gold", "stale_binding"])
def test_reference_compiler_rejects_unsupported_schema_or_changed_record(optimizer_cases, mutation):
    case = deepcopy(optimizer_cases[0][1])
    if mutation == "unknown_keyword":
        case["schema"]["properties"]["code"]["contains"] = {"const": "x"}
    elif mutation == "non_string_items":
        case["schema"]["properties"]["code"]["items"]["type"] = "integer"
    elif mutation == "open_object":
        case["schema"]["additionalProperties"] = True
    elif mutation == "extra_field":
        case["schema"]["properties"]["extra"] = {"type": "string", "enum": ["x"]}
    else:
        case["gold"]["code"] = ["not-in-taxonomy"]
    if mutation != "stale_binding":
        rebound(case)
    with pytest.raises(ValueError):
        rft_grader.reference_for_record(case)


@pytest.mark.parametrize("mutation", ["version_bool", "bounds_bool", "unknown_required", "extra_reference", "empty_enum", "wrong_hash", "wrong_gold"])
def test_malformed_row_reference_is_fail_closed(optimizer_cases, mutation):
    case = optimizer_cases[0][1]
    reference = rft_grader.reference_for_record(case)
    if mutation == "version_bool":
        reference["version"] = True
    elif mutation == "bounds_bool":
        reference["fields"]["code"]["min_items"] = True
    elif mutation == "unknown_required":
        reference["required_keys"].append("not-a-field")
    elif mutation == "extra_reference":
        reference["unexpected"] = "x"
    elif mutation == "empty_enum":
        reference["fields"]["code"]["labels"] = []
    elif mutation == "wrong_hash":
        reference["schema_sha256"] = "unbound"
    else:
        reference["gold"]["code"] = ["not-in-taxonomy"]
    assert reward(json.dumps(case["gold"]), reference) == 0


def test_legacy_scalar_code_is_not_coerced_into_array(optimizer_cases):
    case = deepcopy(optimizer_cases[0][1])
    case["schema"] = {"type": "object", "properties": {"code": {"type": "string", "enum": ["0742", "0763"]}},
                      "required": ["code"], "additionalProperties": False}
    case["gold"] = {"code": "0742"}
    reference = rft_grader.reference_for_record(rebound(case))
    assert reward('{"code": "0742"}', reference) == 1
    assert reward('{"code": ["0742"]}', reference) == 0
    assert reward('{"code": 742}', reference) == 0
    assert reward('{"code": "0763"}', reference) == 0


def test_compiled_reference_is_independent_of_later_record_mutation(optimizer_cases):
    case = deepcopy(optimizer_cases[0][1])
    reference = rft_grader.reference_for_record(case)
    original = deepcopy(reference)
    case["gold"]["code"].clear()
    case["schema"]["required"].clear()
    assert reference == original
    assert reward(json.dumps(original["gold"]), reference) == 1


@pytest.mark.parametrize("sample, item", [({}, {}), (None, None), ({"output_text": []}, {}),
                                         ({"output_text": "{}"}, {"reference_coding": None})])
def test_missing_payloads_never_raise_or_receive_reward(sample, item):
    assert rft_grader.grade(sample, item) == 0
