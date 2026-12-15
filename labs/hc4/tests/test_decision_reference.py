"""Offline historical Decision carry, exact bindings and adversarial provenance."""
import gzip
import hashlib
import json
from pathlib import Path

import pytest

from labs.hc4 import decision_reference as decision, r0


def write_json(path, value):
    path.write_text(json.dumps(value,ensure_ascii=False),encoding="utf-8")


@pytest.fixture
def workspace(tmp_path):
    paths = (*decision.HISTORICAL_SHA256,"data/lab00/test.jsonl","data/lab00/labels.json",
             "data/lab00/prompt.txt",r0.contract_path("banking77"))
    for relative in paths:
        path = tmp_path / relative
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes((decision.ROOT / relative).read_bytes())
    return tmp_path


def bind_changed_contract(root):
    path = root / r0.contract_path("banking77")
    contract = json.loads(path.read_text())
    contract["splits"]["development"]["sha256"] = r0.sha(root / "data/lab00/test.jsonl")
    write_json(path,contract)


def pin_changed_history(root,monkeypatch):
    """Reach deeper validation in adversarial fixtures beyond the immutable pin."""
    monkeypatch.setattr(decision,"HISTORICAL_SHA256",{
        relative:hashlib.sha256((root / relative).read_bytes()).hexdigest()
        for relative in decision.HISTORICAL_SHA256})


def test_actual_history_independently_regrades_and_stays_proposed():
    report = decision.verify_reference()
    assert report["status"] == "proposed" and "Q110" in report["acceptance"]
    assert report["new_model_calls"] == 0 and report["resource_mutations"] is False
    assert report["gate_authorization"] is report["promotion_authorized"] is report["paired_gain_claim"] is False
    assert report["historical_metadata"]["created_at"] == "2026-12-10T23:47:12.917069+00:00"
    assert report["historical_metadata"]["inference_options"] == {}
    assert report["current_development_binding"]["ordered_id_input_gold_source_id_match"]
    assert report["independently_regraded_metrics"]["accuracy"] == 247/300
    assert report["independently_regraded_metrics"]["macro_f1"] == 0.8085586851820618
    assert report["raw_provenance"]["status_counts"] == {"200":302,"429":20}
    assert report["raw_provenance"]["matched_scored_responses"] == 300
    assert report["raw_provenance"]["unscored_successful_responses"] == 2
    assert len(report["scored_row_provenance"]) == 300
    assert report["receipt_sha256"] == r0.canonical_hash({k:v for k,v in report.items() if k != "receipt_sha256"})


@pytest.mark.parametrize("field",["input","gold","id","source_id","missing","duplicate","reordered"])
def test_changed_current_cases_are_rejected_even_with_rebound_contract(workspace,field):
    path = workspace / "data/lab00/test.jsonl"
    rows = r0.read_lines(path)
    if field == "missing":
        rows.pop()
    elif field == "duplicate":
        rows[-1] = rows[0]
    elif field == "reordered":
        rows[0],rows[1] = rows[1],rows[0]
    else:
        rows[0][field] += " changed"
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n",encoding="utf-8")
    bind_changed_contract(workspace)
    with pytest.raises(ValueError,match="distinct case IDs|ordered IDs"):
        decision.verify_reference(root=workspace)


@pytest.mark.parametrize("field",["prompt","labels"])
def test_changed_current_instruction_or_label_space_is_rejected(workspace,field):
    if field == "prompt":
        path = workspace / "data/lab00/prompt.txt"
        path.write_text(path.read_text() + "Changed instruction",encoding="utf-8")
    else:
        path = workspace / "data/lab00/labels.json"
        labels = json.loads(path.read_text())
        labels[0],labels[1] = labels[1],labels[0]
        write_json(path,labels)
    with pytest.raises(ValueError,match="label space or instruction"):
        decision.verify_reference(root=workspace)


def test_frozen_historical_file_change_fails_before_regrading(workspace):
    path = workspace / "evidence/lab00/decision.json"
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError,match="historical Decision evidence changed"):
        decision.verify_reference(root=workspace)


@pytest.mark.parametrize("field",["missing","duplicate","prediction","metrics","telemetry"])
def test_historical_case_and_score_tampering_is_independently_rejected(workspace,monkeypatch,field):
    path = workspace / "evidence/lab00/decision.json"
    evaluation = json.loads(path.read_text())
    if field == "missing":
        evaluation["rows"].pop()
    elif field == "duplicate":
        evaluation["rows"][-1] = evaluation["rows"][0]
    elif field == "prediction":
        evaluation["rows"][0]["prediction"] = "changed prediction"
    elif field == "metrics":
        evaluation["metrics"]["accuracy"] = 1
    else:
        evaluation["telemetry"]["total_tokens"] = 0
    write_json(path,evaluation)
    pin_changed_history(workspace,monkeypatch)
    with pytest.raises(ValueError,match="distinct case IDs|raw request|regrading|telemetry"):
        decision.verify_reference(root=workspace)


@pytest.mark.parametrize("field",["missing","duplicate","state","prompt","usage","hash","future_date"])
def test_raw_response_provenance_cannot_be_rebound_to_another_case(workspace,monkeypatch,field):
    path = workspace / "evidence/lab00/decision-api-receipts.json.gz"
    raw = json.loads(gzip.decompress(path.read_bytes()))
    evaluation = json.loads((workspace / "evidence/lab00/decision.json").read_text())
    index = next(i for i,row in enumerate(raw) if row["request_id"] == evaluation["rows"][0]["request_id"])
    row = raw[index]
    if field == "missing":
        raw.pop(index)
    elif field == "duplicate":
        raw.append(row)
    elif field == "usage":
        row["response"]["usage"]["input_tokens"] += 1
    elif field == "future_date":
        row["recorded_at"] = "2027-01-01T00:00:00+00:00"
    elif field == "hash":
        row["request_sha256"] = "0" * 64
    else:
        if field == "state":
            row["request"]["state"] += " changed input"
        else:
            row["request"]["questions"]["intent"]["instructions"] += " changed prompt"
        row["request_sha256"] = hashlib.sha256(json.dumps(row["request"],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    path.write_bytes(gzip.compress(json.dumps(raw).encode()))
    pin_changed_history(workspace,monkeypatch)
    with pytest.raises(ValueError,match="raw response|raw request|raw request ID|request hash"):
        decision.verify_reference(root=workspace)


def test_verifier_reads_no_training_optimizer_or_sealed_data(monkeypatch):
    original = Path.open
    def guarded(path,*args,**kwargs):
        name = str(path).replace("\\","/")
        assert not any(part in name for part in ("/sealed-v2/","/sealed-v3/","/train.","/val.","/optimizer.")),name
        return original(path,*args,**kwargs)
    monkeypatch.setattr(Path,"open",guarded)
    assert decision.verify_reference()["status"] == "proposed"
