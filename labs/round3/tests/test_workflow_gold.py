"""Fake validation fixtures only. No real validation or held-out item is read."""
from copy import deepcopy
import hashlib
import json

import pytest

from labs.round3 import evaluate, workflow_gold as g, workflows as w
from labs.round3.tests.test_workflows import (complaint_case, dispute_case, fnol_case,
    schemas, settlement_case, sidecar, submission_case, SOURCE)


def raw(value):
    return json.dumps(value, sort_keys=True).encode("utf-8")


def sha(value):
    return hashlib.sha256(value).hexdigest()


def fixture(case=None):
    case = case or settlement_case()
    pack = w.WORKFLOW_PACKS[case["lab"]][0]
    record = {"id": "fixture-1", "pack": pack, "split": "round3/val", "subtask": case["subtask"],
              "messages": [{"role": "system", "content": "Extract the fixture."},
                           {"role": "user", "content": case["context"]["raw_text"]}],
              "gold": deepcopy(case["extraction"]), "schema": case["extract_schema"],
              "source_sha256": SOURCE, "schema_sha256": sha(raw(case["extract_schema"])),
              "request_options": {"max_completion_tokens": 8192, "reasoning_effort": "medium", "temperature": 1}}
    record["binding_sha256"] = evaluate.binding(record)
    value = {"records": [record], "sidecars": [sidecar(case)], "lab": case["lab"],
             "contexts": {record["id"]: deepcopy(case["context"])},
             "code_schemas": {record["id"]: case["code_schema"]}}
    review(value)
    return value


def review(value):
    first = value["sidecars"][0]
    receipt = {"schema_version": 1, "kind": "independent-workflow-gold-review", "split": "round3/val",
               "pack": value["records"][0]["pack"], "author": first["provenance"]["author"],
               "reviewer": first["provenance"]["reviewer"], "verdict": "approve",
               "case_payloads": {row["case_id"]: w.canonical_hash(g.review_payload(row))
                                 for row in value["sidecars"]}}
    body = raw(receipt)
    for row in value["sidecars"]:
        row["provenance"]["review_receipt_sha256"] = sha(body)
    value["review_receipts"] = {sha(body): body}
    return receipt


def test_exact_validation_join_uses_independent_gold_and_retains_case_binding():
    value = fixture()
    before = deepcopy(value)
    result = g.join_validation(**value)
    assert value == before
    assert len(result) == 1 and result[0]["oracle"]["oracle_matches"]
    assert result[0]["oracle"]["binding_sha256"] == value["records"][0]["binding_sha256"]
    assert result[0]["oracle"]["source_sha256"] == SOURCE
    assert "no model" in result[0]["oracle"]["scope"]


@pytest.mark.parametrize("field", ["case_id", "source_sha256", "input_sha256", "subtask", "lab"])
def test_review_cannot_authorize_join_to_another_packet(field):
    value = fixture()
    value["sidecars"][0][field] = "wrong"
    review(value)
    with pytest.raises(ValueError, match="extraction-case join"):
        g.join_validation(**value)


@pytest.mark.parametrize("split", ["round3/train", "sealed-v3", "round1/test"])
def test_nonvalidation_records_rejected_even_with_correct_record_hash(split):
    value = fixture()
    value["records"][0]["split"] = split
    value["records"][0]["binding_sha256"] = evaluate.binding(value["records"][0])
    with pytest.raises(ValueError, match="validation only"):
        g.join_validation(**value)


def test_independent_coder_row_never_substitutes_for_extraction_row():
    value = fixture()
    value["records"][0]["pack"] = "a-code"
    value["records"][0]["binding_sha256"] = evaluate.binding(value["records"][0])
    with pytest.raises(ValueError, match="original extraction pack"):
        g.join_validation(**value)


@pytest.mark.parametrize("change", ["missing", "bytes", "verdict", "author", "case_set", "same_author"])
def test_review_requires_matching_bytes_identity_approval_and_full_item_set(change):
    value = fixture()
    if change == "missing":
        value["review_receipts"] = {}
    elif change == "bytes":
        key = next(iter(value["review_receipts"]))
        value["review_receipts"][key] += b" "
    elif change == "same_author":
        value["sidecars"][0]["provenance"]["reviewer"] = " FIXTURE-AUTHOR "
        review(value)
    else:
        receipt = json.loads(next(iter(value["review_receipts"].values())))
        if change == "verdict": receipt["verdict"] = "hold"
        elif change == "author": receipt["author"] = "different-author"
        else: receipt["case_payloads"]["unreviewed-extra-case"] = "f" * 64
        body = raw(receipt)
        value["review_receipts"] = {sha(body): body}
        value["sidecars"][0]["provenance"]["review_receipt_sha256"] = sha(body)
    with pytest.raises(ValueError):
        g.join_validation(**value)


def test_modified_gold_fails_review_without_generating_a_replacement_ticket():
    value = fixture()
    value["sidecars"][0]["ticket_gold"]["queue"] = "invented-queue"
    with pytest.raises(ValueError, match="full sidecar item set"):
        g.join_validation(**value)
    review(value)
    with pytest.raises(ValueError, match="Independent ticket gold disagrees"):
        g.join_validation(**value)


@pytest.mark.parametrize("change", ["context", "gold", "schema", "record_prompt", "duplicate", "coverage", "version"])
def test_bindings_schemas_and_complete_workflow_coverage_cannot_be_relaxed(change):
    value = fixture()
    if change == "context": value["contexts"]["fixture-1"]["expected_quantity"] = "999"
    elif change == "gold": value["sidecars"][0]["extract_gold"]["safekeeping_account"]["value"] = "DIFFERENT"
    elif change == "schema": value["sidecars"][0]["code_gold"] = {"code": ["NOT-A-CODE"]}
    elif change == "record_prompt": value["records"][0]["messages"][0]["content"] = "Changed prompt"
    elif change == "duplicate": value["sidecars"].append(deepcopy(value["sidecars"][0]))
    elif change == "version": value["sidecars"][0]["schema_version"] = True
    else: value["contexts"] = {}
    review(value)
    with pytest.raises(ValueError):
        g.join_validation(**value)


def install_fixture(tmp_path, monkeypatch, value=None):
    value = value or fixture()
    record = value["records"][0]
    pack, subtask = record["pack"], record["subtask"]
    code_name = ("b-code.complaint_" + value["contexts"]["fixture-1"]["jurisdiction"].lower()
                 if subtask == "complaint" else g.CODE_NAMES[subtask])
    sidecar_path = f"data/packs/{pack}/round3/workflow.val.meta.jsonl"
    review_sha, review_raw = next(iter(value["review_receipts"].items()))
    review_path = g.REVIEW_DIRECTORY + "fixture.json"
    schema_paths = {f"data/schemas/round3/{pack}.{subtask}.schema.json": record["schema"],
                    f"data/schemas/round3/{code_name}.schema.json": value["code_schemas"]["fixture-1"]}
    sidecar_raw = b"\n".join(raw(row) for row in value["sidecars"]) + b"\n"
    receipt = {"schema_version": 1, "kind": "workflow-validation-gold-hashes", "split": "round3/val",
               "pack": pack, "sidecar": {"path": sidecar_path, "sha256": sha(sidecar_raw)},
               "schemas": {path: sha(raw(schema)) for path, schema in schema_paths.items()},
               "reviews": [{"path": review_path, "sha256": review_sha}]}
    def write(path, data):
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    write(sidecar_path, sidecar_raw)
    write(review_path, review_raw)
    for path, schema in schema_paths.items(): write(path, raw(schema))
    receipt_path = f"evidence/round3/workflow-gold/{pack}.validation.json"
    write(receipt_path, raw(receipt))
    checked = []
    monkeypatch.setattr(g, "_committed", lambda root, path, body: checked.append(path))
    spec = {"inputs": {pack: {"hashes": {"val.jsonl": "e" * 64}}}}
    monkeypatch.setattr(evaluate, "registration", lambda value, root: spec)
    monkeypatch.setattr(evaluate, "load_validation", lambda pack, spec, root: deepcopy(value["records"]))
    return value, receipt, receipt_path, checked


def test_loader_reads_fixed_validation_paths_and_requires_committed_receipts(tmp_path, monkeypatch):
    value, receipt, receipt_path, checked = install_fixture(tmp_path, monkeypatch)
    result = g.load_validation("3B", contexts=value["contexts"], root=tmp_path)
    assert result["sidecar_raw_sha256"] == receipt["sidecar"]["sha256"]
    assert result["val_jsonl_sha256"] == "e" * 64 and result["source_sha256"] == SOURCE
    assert set(checked) == {receipt_path, receipt["sidecar"]["path"], receipt["reviews"][0]["path"], *receipt["schemas"]}


@pytest.mark.parametrize("change", ["sidecar_bytes", "schema_bytes", "heldout_sidecar", "heldout_review", "uncommitted", "version"])
def test_loader_refuses_modified_or_out_of_scope_evidence(tmp_path, monkeypatch, change):
    value, receipt, receipt_path, checked = install_fixture(tmp_path, monkeypatch)
    if change.endswith("bytes"):
        path = receipt["sidecar"]["path"] if change == "sidecar_bytes" else next(iter(receipt["schemas"]))
        with (tmp_path / path).open("ab") as stream: stream.write(b" ")
    elif change == "heldout_sidecar": receipt["sidecar"]["path"] = "data/packs/a-extract/sealed-v3/workflow.meta.jsonl"
    elif change == "heldout_review": receipt["reviews"][0]["path"] = "data/packs/a-extract/sealed-v3/sealed.jsonl"
    elif change == "version": receipt["schema_version"] = True
    else:
        def reject(*args): raise ValueError("uncommitted")
        monkeypatch.setattr(g, "_committed", reject)
    (tmp_path / receipt_path).write_bytes(raw(receipt))
    with pytest.raises(ValueError):
        g.load_validation("3B", contexts=value["contexts"], root=tmp_path)


def test_wrong_split_stops_before_opening_any_file(tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("No read is allowed for the wrong split")
    monkeypatch.setattr(g, "_bytes", forbidden)
    with pytest.raises(ValueError, match="round3/val only"):
        g.load_validation("3B", contexts={}, root=tmp_path, split="sealed-v3")


def test_missing_real_review_artifact_is_not_treated_as_pending_success(tmp_path):
    with pytest.raises(FileNotFoundError):
        g.load_validation("3B", contexts={}, root=tmp_path)


@pytest.mark.parametrize("route", ["3A", "3C-US", "3C-UK", "3D-FNOL", "3D-submission"])
def test_each_loader_route_joins_frozen_schema_and_exact_gold_to_fixture_rule_oracle(tmp_path, monkeypatch, route):
    """Routing contract test; the adapter is explicitly a test double here.

    The real deterministic settlement oracle is tested above. These checks
    do not pretend that a fabricated fixture ticket is independent real gold
    for another workflow, or that live workflow behavior has been measured.
    """
    case = {"3A": dispute_case, "3C-US": complaint_case, "3C-UK": complaint_case,
            "3D-FNOL": fnol_case, "3D-submission": submission_case}[route]()
    if route == "3C-UK":
        case["context"]["jurisdiction"] = "UK"
        case["coding"] = {"code": ["FCA-PCA-01"]}
        case.update(schemas("b-extract.complaint", "b-code.complaint_uk"))
    value = fixture(case)
    expected_ticket = {"queue": "fixture-oracle", "flags": [], "stp": False,
                       "action": "fixture routing test only"}
    value["sidecars"][0]["ticket_gold"] = deepcopy(expected_ticket)
    review(value)
    value, receipt, _, checked = install_fixture(tmp_path, monkeypatch, value)
    calls = []
    def fixture_oracle(**kwargs):
        expected = {"lab": case["lab"], "subtask": case["subtask"],
                    "extraction": case["extraction"], "coding": case["coding"],
                    "context": case["context"], "extract_schema": case["extract_schema"],
                    "code_schema": case["code_schema"]}
        assert kwargs == expected
        calls.append(kwargs)
        return {"ticket": deepcopy(expected_ticket), "abstentions": []}
    monkeypatch.setattr(w, "adapt", fixture_oracle)
    result = g.load_validation(case["lab"], contexts=value["contexts"], root=tmp_path)
    assert len(calls) == len(result["rows"]) == 1
    assert result["rows"][0]["record"]["binding_sha256"] == value["records"][0]["binding_sha256"]
    assert result["rows"][0]["code_schema"] == case["code_schema"]
    assert set(receipt["schemas"]).issubset(checked)


@pytest.mark.parametrize("jurisdiction", [None, "UNKNOWN", "EU"])
def test_complaint_route_does_not_guess_missing_jurisdiction(tmp_path, monkeypatch, jurisdiction):
    value, _, _, _ = install_fixture(tmp_path, monkeypatch, fixture(complaint_case()))
    value["contexts"]["fixture-1"]["jurisdiction"] = jurisdiction
    with pytest.raises(ValueError, match="explicit US or UK"):
        g.load_validation("3C", contexts=value["contexts"], root=tmp_path)
