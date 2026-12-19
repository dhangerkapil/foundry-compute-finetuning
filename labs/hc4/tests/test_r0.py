"""Offline HC-4 R0 grading, input identity and first-response capture checks."""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path

import pytest

from fsi_ft.clients import ChatResult
from fsi_ft.evaluate import canonical_hash
from fsi_ft.splits import input_identity
from labs.hc4 import r0


def record(gold="change_pin", schema=None):
    messages = [
        {"role": "system", "content": "Return the requested answer only."},
        {"role": "user", "content": "I need to change my card PIN."},
    ]
    value = {
        "case_id": input_identity({"messages": messages}),
        "source_id": "fixture-1", "messages": messages, "gold": gold,
        "subtask": "fixture",
        "schema": schema or {"type": "string", "enum": ["change_pin", "cash_withdrawal"]},
        "schema_path": "fixture.schema.json", "schema_sha256": "a" * 64,
    }
    value["binding_sha256"] = canonical_hash(value)
    return value


def native_code_record():
    schema = json.loads((r0.ROOT / "data/schemas/round3/a-code.dispute.schema.json").read_text())
    return record({"code": ["DSP-AP-02", "DSP-RC-01", "DSP-FR-01"],
                   "transaction_codes": ["DSP-AP-02", "DSP-RC-01", "DSP-AP-02", "DSP-FR-01"]}, schema)


def test_native_code_grading_requires_all_labels_and_transaction_assignments():
    case = native_code_record()
    answer = deepcopy(case["gold"])
    # The metric preserves the primary code; remaining labels are compared as a set.
    answer["code"][1:] = reversed(answer["code"][1:])
    assert r0.grade(json.dumps(answer), case, "a-code")["score"] == 1
    answer["code"] = ["DSP-RC-01", "DSP-AP-02", "DSP-FR-01"]
    assert r0.grade(json.dumps(answer), case, "a-code")["score"] == 0
    answer["code"] = ["DSP-AP-02"]
    assert r0.grade(json.dumps(answer), case, "a-code")["score"] == 0
    answer = deepcopy(case["gold"])
    answer["transaction_codes"] = ["DSP-RC-01", "DSP-AP-02", "DSP-AP-02", "DSP-FR-01"]
    assert r0.grade(json.dumps(answer), case, "a-code")["score"] == 0


@pytest.mark.parametrize("change", ["missing_assignments", "extra_field", "unknown_label", "duplicate_label"])
def test_native_code_schema_defects_never_receive_exact_credit(change):
    case = native_code_record()
    answer = deepcopy(case["gold"])
    if change == "missing_assignments":
        del answer["transaction_codes"]
    elif change == "extra_field":
        answer["explanation"] = "extra"
    elif change == "unknown_label":
        answer["code"] = ["not-a-taxonomy-code"]
    else:
        answer["code"].append(answer["code"][0])
    result = r0.grade(json.dumps(answer), case, "a-code")
    assert result["score"] == 0 and result["schema_valid"] is False


@pytest.mark.parametrize("output", ["", "not json", "[]", '{"amount": "10", "amount": "11"}', '{"amount": NaN}'])
def test_extraction_invalid_json_has_no_quality_credit(output):
    case = record({"amount": "10"}, {"type": "object", "properties": {"amount": {"type": "string"}},
                                    "required": ["amount"], "additionalProperties": False})
    result = r0.grade(output, case, "a-extract")
    assert result["score"] == 0
    assert result["parsed"] is False and result["schema_valid"] is False


@pytest.mark.parametrize("output, expected_score, valid", [
    (" change_pin\n", 1, True), ("cash_withdrawal", 0, True),
    ("CHANGE_PIN", 0, False), ('{"label": "change_pin"}', 0, False), ("", 0, False),
])
def test_banking_grades_exact_closed_labels(output, expected_score, valid):
    result = r0.grade(output, record(), "banking77")
    assert result["score"] == expected_score and result["schema_valid"] is valid


@pytest.mark.parametrize("pack", r0.PACKS)
@pytest.mark.parametrize("split", ["development", "optimizer"])
def test_full_loader_uses_normalized_ids_and_native_schemas(pack, split, monkeypatch):
    read_lines = r0.read_lines

    def allowed_read(path):
        assert "sealed" not in Path(path).parts and "sealed-v3" not in Path(path).parts
        return read_lines(path)

    monkeypatch.setattr(r0, "read_lines", allowed_read)
    cases = r0.load_records(pack, split=split)
    contract = json.loads((r0.ROOT / r0.contract_path(pack)).read_text())
    entry = contract["splits"][split]
    source = read_lines(r0.ROOT / entry["path"])
    assert len(cases) == entry["rows"]
    assert {case["case_id"] for case in cases} == {input_identity(row) for row in source}
    for case in cases:
        assert [m["role"] for m in case["messages"]] == ["system", "user"]
        assert case["binding_sha256"] == canonical_hash({k: v for k, v in case.items() if k != "binding_sha256"})
        output = case["gold"] if pack == "banking77" else json.dumps(case["gold"])
        graded = r0.grade(output, case, pack)
        assert graded["score"] == 1 and graded["schema_valid"] is True


@pytest.mark.parametrize("split", ["train", "validation", "sealed_final", "sealed-v3"])
def test_loader_rejects_non_search_splits_before_reading(split, monkeypatch):
    monkeypatch.setattr(r0, "contract_path", lambda pack: pytest.fail("No contract should be read"))
    with pytest.raises(ValueError, match="development or optimizer"):
        r0.load_records("banking77", split=split)


class Safety:
    def __init__(self):
        self.inputs, self.outputs = 0, 0

    def check_input(self, messages):
        self.inputs += 1
        return {"passed": True}

    def check_output(self, output):
        self.outputs += 1
        return {"passed": True}


def answer(text="change_pin"):
    return ChatResult(output=text, latency_seconds=.25, prompt_tokens=12, completion_tokens=2,
                      total_tokens=14, request_id="fixture-request", response_diagnostics={"finish_reason": "stop"})


def capture(case, folder, call, safety=None, **kwargs):
    return r0.capture_one(case, "banking77", 1, folder, call, safety or Safety(), model="fsi-hc4-r0-fixture", **kwargs)


def test_capture_persists_intent_before_network_and_replays_exact_first_response(tmp_path):
    case, safety, calls = record(), Safety(), []
    intent = tmp_path / f"{case['case_id']}-1.intent.json"

    def call(model, messages, **settings):
        assert intent.is_file()
        saved = json.loads(intent.read_text())
        assert saved["binding"]["record_sha256"] == case["binding_sha256"]
        calls.append((model, messages, settings))
        return answer()

    first = capture(case, tmp_path, call, safety)
    replay = capture(case, tmp_path, lambda *a, **k: pytest.fail("Replay must not call the model"), safety)
    assert replay == first
    assert first["output"] == "change_pin" and first["score"] == 1
    assert first["request_id"] == "fixture-request" and first["total_tokens"] == 14
    assert len(calls) == 1 and safety.inputs == safety.outputs == 1


@pytest.mark.parametrize("pack", ["banking77", "a-extract"])
def test_unicode_capture_replay_preserves_utf8_hash_under_ansi_default(tmp_path, monkeypatch, pack):
    original_read_text = Path.read_text

    def ansi_default(path, *args, **kwargs):
        # Reproduce this Windows interpreter's default even when pytest runs
        # under a UTF-8 locale elsewhere. Explicit encodings remain respected.
        if not args and kwargs.get("encoding") is None:
            kwargs["encoding"] = "cp1252"
        return original_read_text(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", ansi_default)
    if pack == "banking77":
        gold = "café – naïve €125"
        schema = {"type": "string", "enum": [gold]}
        output = gold
    else:
        gold = {"name": "François", "city": "Zürich", "note": "café – €125"}
        schema = {"type": "object", "properties": {key: {"type": "string"} for key in gold},
                  "required": list(gold), "additionalProperties": False}
        output = json.dumps(gold, ensure_ascii=False)
    case, safety, calls = record(gold, schema), Safety(), []

    def call(*args, **kwargs):
        calls.append(True)
        return answer(output)

    first = r0.capture_one(case, pack, 1, tmp_path, call, safety, model="fixture-target")
    result_path = tmp_path / f"{case['case_id']}-1.json"
    # The persisted answer contains actual UTF-8, so the emulated default
    # corrupts it; a test that used only ASCII escapes would miss the defect.
    assert "café".encode("utf-8") in result_path.read_bytes()
    assert "café" not in result_path.read_text()
    replay = r0.capture_one(case, pack, 1, tmp_path,
        lambda *a, **k: pytest.fail("UTF-8 replay must not redispatch"), safety, model="fixture-target")
    assert replay == first
    assert replay["output"] == output and replay["score"] == 1
    assert replay["row_sha256"] == canonical_hash({k: v for k, v in replay.items() if k != "row_sha256"})
    assert calls == [True]
    assert safety.inputs == safety.outputs == 1


def test_uncertain_intent_never_redispatches_and_remains_a_zero(tmp_path):
    case, safety, calls = record(), Safety(), []

    def interrupted(*args, **kwargs):
        calls.append(True)
        raise SystemExit("Simulated interruption after dispatch")

    with pytest.raises(SystemExit):
        capture(case, tmp_path, interrupted, safety)
    assert not (tmp_path / f"{case['case_id']}-1.json").exists()
    row = capture(case, tmp_path, lambda *a, **k: pytest.fail("Unknown outcome must never be redispatched"), safety)
    assert row["score"] == 0 and row["output"] is None
    assert "never redispatched" in row["error"]
    assert len(calls) == 1 and safety.inputs == 1 and safety.outputs == 0
    assert capture(case, tmp_path, lambda *a, **k: pytest.fail("Recorded zero must replay"), safety) == row


@pytest.mark.parametrize("phase", ["before_dispatch", "after_capture"])
@pytest.mark.parametrize("field", ["messages", "gold", "schema"])
def test_capture_rejects_changed_record_with_stale_binding(tmp_path, phase, field):
    case = record()
    if phase == "after_capture":
        capture(case, tmp_path, lambda *a, **k: answer())
    changed = deepcopy(case)
    if field == "messages":
        changed[field][1]["content"] = "A different request"
    elif field == "gold":
        changed[field] = "cash_withdrawal"
    else:
        changed[field]["enum"].append("another_label")
    calls = []

    def call(*args, **kwargs):
        calls.append(True)
        return answer()

    with pytest.raises(ValueError):
        capture(changed, tmp_path, call)
    assert calls == []


def test_replay_rejects_tampered_quality_evidence(tmp_path):
    case = record()
    capture(case, tmp_path, lambda *a, **k: answer("cash_withdrawal"))
    result_path = tmp_path / f"{case['case_id']}-1.json"
    changed = json.loads(result_path.read_text())
    changed["score"] = 1.0
    result_path.write_text(json.dumps(changed), encoding="utf-8")
    with pytest.raises(ValueError):
        capture(case, tmp_path, lambda *a, **k: pytest.fail("Tamper must not redispatch"))


def test_freeze_reuses_identical_bytes_and_refuses_changed_binding(tmp_path):
    path = tmp_path / "binding.json"
    value = {"record_sha256": "a" * 64, "settings": {"reasoning_effort": "low"}}
    r0.freeze(path, value)
    original = path.read_bytes()
    r0.freeze(path, deepcopy(value))
    assert path.read_bytes() == original
    with pytest.raises(ValueError, match="Frozen file changed"):
        r0.freeze(path, {**value, "record_sha256": "b" * 64})
    assert path.read_bytes() == original


@pytest.mark.parametrize("error, output, finish_reason, counter", [
    ("TimeoutError", None, None, "errors"),
    ("interrupted_after_intent; response unknown; never redispatched", None, None, "errors"),
    (None, "change_pin", "length", "truncated"),
    (None, "change_pin", None, "non_stop_answers"),
    (None, "change_pin", "content_filter", "non_stop_answers"),
    (None, "change_pin", "tool_calls", "non_stop_answers"),
    (None, "", "stop", "empty_answers"),
    (None, " \n\t", "stop", "empty_answers"),
])
def test_operational_errors_cannot_authorize_training_headroom(tmp_path, monkeypatch, error, output, finish_reason, counter):
    root = tmp_path / "repo"
    out = root / "outputs/r0"
    root.mkdir()
    contract = {"splits": {"development": {"sha256": "d" * 64}}}
    r0.freeze(root / "contract.json", contract)
    reg = {"packs": {"banking77": {"contract": "contract.json", "prompt_hash": "e" * 64,
                                      "n": 1, "repeats": 2}},
           "source_sha256": {"labs/hc4/r0.py": "f" * 64}}
    rows = [{"case_id": "a" * 64, "repeat_id": str(i), "score": 0.0,
             "error": error, "schema_valid": False, "output": output,
             "response_diagnostics": {"finish_reason": finish_reason}} for i in (1, 2)]
    monkeypatch.setattr(r0.hillclimb, "evaluate_baseline", lambda *a, **k: pytest.fail("No G1 admission from transport errors"))
    monkeypatch.setattr(r0, "render_hillclimb", lambda *a, **k: pytest.fail("No measured baseline exists"))
    summary = r0.record_baseline(out, "banking77", rows, reg, root=root)
    assert summary[counter] == 2
    assert summary["admission"].startswith("blocked:")
    assert not (out / "banking77/ledger.jsonl").exists()
    assert json.loads((out / "banking77/r0-summary.json").read_text()) == summary


@pytest.fixture
def offline_preparation(tmp_path, monkeypatch):
    # Dataset loading has separate coverage. This fixture isolates registration,
    # immutable source identity and the supported-label lifecycle prerequisite.
    source = "labs/hc4/template_identity.py"
    local = tmp_path / source
    local.parent.mkdir(parents=True)
    local.write_bytes((r0.ROOT / source).read_bytes())
    monkeypatch.setattr(r0, "PACKS", ())
    monkeypatch.setattr(r0, "SOURCES", (source,))
    return tmp_path, tmp_path / "outputs/successor"


def observation():
    def get(url):
        if "/discovery?" in url:
            return 200, {"primaryRegion": "eastus2", "subscriptionId": "00000000-0000-0000-0000-000000000000",
                         "resourceGroup": "fixture"}
        return 200, {"version": "5", "lora": {"enabled": True}, "acceleratorMaps": [{"gpu": "fixture"}],
                     "environmentVariables": {"setting": "fixture"}}
    return r0.template_identity.resolve_label(get, location="eastus2", template_uri=r0.TEMPLATE, expected_version="5")


def test_offline_prepare_may_omit_observation_but_capture_stops_before_cloud(offline_preparation, monkeypatch):
    from fsi_ft.config import Settings
    root, out = offline_preparation
    registration = r0.prepare(out, root=root)
    assert registration["template_identity"]["observation_file"] is None
    assert r0.verify(out, root=root) == registration
    plan = json.loads((out / "serving-plan.json").read_text())
    assert plan["target"] == "fsi-hc4-r0-90b"
    assert plan["template"].endswith("/labels/latest")
    monkeypatch.setattr(Settings, "load", lambda *a, **k: pytest.fail("Missing identity cannot reach cloud configuration"))
    with pytest.raises(ValueError, match="frozen successful template observation"):
        r0.capture(out, root=root, execute=True, approve_billable=True)
    assert (out / "capture-claim.json").exists()


def test_prepare_binds_sanitized_observation_and_explicit_successor_target(offline_preparation):
    root, out = offline_preparation
    receipt = observation()
    registration = r0.prepare(out, root=root, target="fsi-hc4-r0-fixture", template_observation=receipt)
    bound = registration["template_identity"]
    assert bound["observation_sha256"] == r0.sha(out / "template-observation.json")
    assert bound["properties_sha256"] == receipt["properties_sha256"]
    assert bound["server_enforced_pin"] is False
    request = json.loads((out / "target-create-request.json").read_text())
    assert registration["create_request"]["body_sha256"] == canonical_hash(request)
    assert request["properties"]["deploymentTemplate"] == r0.TEMPLATE
    assert request["properties"]["model"] == r0.BASE
    assert request["properties"]["versionUpgradeOption"] == "NoAutoUpgrade"
    assert "labs/hc4/template_identity.py" in registration["source_sha256"]
    assert r0.bound_template_observation(out, registration, required=True) == receipt
    assert r0.verify(out, root=root) == registration


def test_prepare_reads_supplied_receipt_path(offline_preparation):
    root, out = offline_preparation
    path = root / "observed.json"
    r0.freeze(path, observation())
    registration = r0.prepare(out, root=root, template_observation=path)
    assert r0.bound_template_observation(out, registration, required=True) == json.loads(path.read_text())


@pytest.mark.parametrize("defect", ["hash", "wrong_version", "unsafe_extra"])
def test_prepare_refuses_invalid_observation_before_writing_registration(offline_preparation, defect):
    root, out = offline_preparation
    receipt = observation()
    if defect == "hash":
        receipt["properties_sha256"] = "0" * 64
    elif defect == "wrong_version":
        receipt["expected_version"] = receipt["resolved_version"] = "6"
    else:
        receipt["rawBody"] = "not a sanitized receipt"
    if defect != "hash":
        receipt["receipt_sha256"] = canonical_hash({k: v for k, v in receipt.items() if k != "receipt_sha256"})
    with pytest.raises(ValueError):
        r0.prepare(out, root=root, template_observation=receipt)
    assert not (out / "registration.json").exists()


@pytest.mark.parametrize("changed", ["observation", "source", "create_request"])
def test_verify_refuses_changed_observation_or_template_verifier(offline_preparation, changed):
    root, out = offline_preparation
    r0.prepare(out, root=root, template_observation=observation())
    path = {"observation": out / "template-observation.json", "source": root / "labs/hc4/template_identity.py",
            "create_request": out / "target-create-request.json"}[changed]
    path.write_text(path.read_text() + "\n")
    with pytest.raises(ValueError, match="changed"):
        r0.verify(out, root=root)


def test_refused_numeric_attempt_name_cannot_be_reused(offline_preparation):
    root, out = offline_preparation
    with pytest.raises(ValueError, match="unique successor"):
        r0.prepare(out, root=root, target="fsi-hc4-r0-90a")
    assert not out.exists()
