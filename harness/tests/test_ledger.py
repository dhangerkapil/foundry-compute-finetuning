"""Offline durability and sealed-run tests; fixtures contain no live identifiers."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from copy import deepcopy
import pytest

from fsi_ft.ledger import (ExperimentLedger, LedgerError, LedgerLockedError,
                           SealedFinalError, SPLITS, package_hash)


@pytest.fixture
def package():
    return {"model": "example-model", "version": "1", "prompt_hash": "a" * 64,
            "reasoning_setting": "medium", "adapter_id": "adapter-1", "job_id": "job-1",
            "hyperparameters": {"n_epochs": 2}, "grader_version": "exact-v1"}


@pytest.fixture
def hashes():
    return {name: str(index) * 64 for index, name in enumerate(SPLITS, 1)}


@pytest.fixture
def attempt(package, hashes):
    return {"attempt_id": "attempt-1", "package": package, "split_hashes": hashes,
            "metrics": {"primary": {"value": 0.8, "ci_low": 0.7, "ci_high": 0.9}},
            "cost": {"usd": 0.25, "basis": "estimated GPU hours"},
            "latency": {"p95_seconds": 2.1, "ratio": 1.4},
            "gates": [{"gate": "G2", "passed": True, "status": "pass"}],
            "decision": "accept", "reason": "Measured gain meets frozen gates"}


def test_round_trip_and_markdown_have_all_evidence(tmp_path, attempt):
    ledger = ExperimentLedger(tmp_path)
    stored = ledger.append(attempt)
    assert ledger.read() == [stored]
    assert ledger.attempts() == [stored]
    assert all(stored[key] == value for key, value in attempt.items())
    markdown = ledger.markdown_path.read_text(encoding="utf-8")
    for text in ("example-model", "exact-v1", "n_epochs", "ci_low", "0.25", "2.1", "G2", "accept"):
        assert text in markdown
    attempt["package"]["model"] = "mutated"
    stored["cost"]["usd"] = 999
    assert ledger.read()[0]["package"]["model"] == "example-model"
    assert ledger.read()[0]["cost"]["usd"] == 0.25


def test_append_retains_previous_bytes_and_order(tmp_path, attempt):
    ledger = ExperimentLedger(tmp_path)
    first = ledger.append(attempt)
    previous = ledger.path.read_bytes()
    second = ledger.append({**attempt, "attempt_id": "attempt-2", "decision": "reject"})
    assert ledger.path.read_bytes().startswith(previous)
    assert second["previous_hash"] == first["event_hash"]
    assert [row["attempt_id"] for row in ledger.attempts()] == ["attempt-1", "attempt-2"]


@pytest.mark.parametrize("separator", ["\u2028", "\u2029", "\u0085"])
def test_unicode_separators_in_attempt_strings_preserve_journal(tmp_path, attempt, separator):
    ledger = ExperimentLedger(tmp_path)
    attempt["reason"] = "First clause" + separator + "second clause"
    first = ledger.append(attempt)
    assert ledger.read() == [first]
    assert separator.encode("utf-8") in ledger.path.read_bytes()
    second = ledger.append({**attempt, "attempt_id": "after-unicode"})
    assert ledger.read() == [first, second]
    assert ledger.read()[0]["reason"] == attempt["reason"]


@pytest.mark.parametrize("separator", ["\u2028", "\u2029", "\u0085"])
def test_unicode_separators_in_sealed_results_preserve_claim(tmp_path, package, hashes, separator):
    ledger = ExperimentLedger(tmp_path)
    result = {"score": .75, "model_text": "First part" + separator + "second part"}
    completion = ledger.run_final(package, hashes, lambda: result)
    start = ledger.read()[0]
    assert completion["result"] == result
    assert ledger.assert_final_claim(package, hashes, start) == completion
    assert ledger.gate6(package, hashes, start)["passed"] is True
    assert separator.encode("utf-8") in ledger.path.read_bytes()
    with pytest.raises(SealedFinalError, match="second run"):
        ledger.run_final(package, hashes, lambda: result)


def test_sealed_markdown_reports_base_chosen_and_interval(tmp_path, package, hashes):
    ledger = ExperimentLedger(tmp_path)
    result = {"metric": "exact_score", "n": 27, "base_score": .625,
              "chosen_score": .875, "dataset_type": "realistic",
              "paired_interval": {"difference": .25, "ci_low": .125,
                                  "ci_high": .375, "confidence": .95}}
    ledger.run_final(package, hashes, lambda: result)
    markdown = ledger.markdown_path.read_text(encoding="utf-8")
    assert "## Sealed-final measurements" in markdown
    assert "| realistic | exact_score | 27 | 0.625 | 0.875 |" in markdown
    for evidence in ('"difference":0.25', '"ci_low":0.125', '"ci_high":0.375', '"confidence":0.95'):
        assert evidence in markdown
    assert ledger.rebuild_markdown().read_text(encoding="utf-8") == markdown


def test_compare_and_append_accepts_matching_tip(tmp_path, attempt):
    ledger = ExperimentLedger(tmp_path)
    first = ledger.append(attempt, expected_previous_hash=None)
    second = ledger.append({**attempt, "attempt_id": "attempt-2"},
                           expected_previous_hash=first["event_hash"])
    assert second["previous_hash"] == first["event_hash"]
    assert len(ledger.attempts()) == 2


@pytest.mark.parametrize("expected", [None, "f" * 64])
def test_compare_and_append_refuses_stale_or_nonempty_tip(tmp_path, attempt, expected):
    ledger = ExperimentLedger(tmp_path)
    ledger.append(attempt)
    original = ledger.path.read_bytes()
    with pytest.raises(LedgerError, match="Ledger advanced"):
        ledger.append({**attempt, "attempt_id": "attempt-2"}, expected_previous_hash=expected)
    assert ledger.path.read_bytes() == original
    assert len(ledger.attempts()) == 1


def test_unknown_historical_values_are_preserved(tmp_path, attempt):
    attempt["package"]["version"] = None
    attempt["package"]["prompt_hash"] = None
    attempt["split_hashes"]["optimizer"] = None
    attempt["metrics"] = {"primary": {"value": 0.7, "ci_low": None, "ci_high": None}}
    attempt["gates"] = {"G6": {"passed": None, "status": "not_evaluated"}}
    attempt["decision"] = "historical_only"
    row = ExperimentLedger(tmp_path).append(attempt)
    assert row["split_hashes"]["optimizer"] is None
    assert row["gates"]["G6"]["passed"] is None


@pytest.mark.parametrize("field", ["package", "split_hashes", "metrics", "cost", "latency", "gates", "decision", "reason"])
def test_missing_required_evidence_fails_before_write(tmp_path, attempt, field):
    attempt.pop(field)
    ledger = ExperimentLedger(tmp_path)
    with pytest.raises(LedgerError):
        ledger.append(attempt)
    assert not ledger.path.exists()


@pytest.mark.parametrize("mutation", [
    lambda row: row["package"].pop("grader_version"),
    lambda row: row["package"].update(prompt_hash="not-a-hash"),
    lambda row: row["package"].update(hyperparameters=None),
    lambda row: row["split_hashes"].update(train="short"),
    lambda row: row["metrics"].update(value=float("nan")),
    lambda row: row.update(event="attempt"),
    lambda row: row.update(cost=0.1),
    lambda row: row.update(reason=""),
])
def test_invalid_evidence_is_rejected(tmp_path, attempt, mutation):
    mutation(attempt)
    with pytest.raises(LedgerError):
        ExperimentLedger(tmp_path).append(attempt)


def test_duplicate_attempt_id_is_not_silently_rewritten(tmp_path, attempt):
    ledger = ExperimentLedger(tmp_path)
    ledger.append(attempt)
    before = ledger.path.read_bytes()
    with pytest.raises(LedgerError, match="already exists"):
        ledger.append({**attempt, "decision": "changed"})
    assert ledger.path.read_bytes() == before


def test_markdown_is_rebuildable_and_escapes_table_text(tmp_path, attempt):
    ledger = ExperimentLedger(tmp_path)
    ledger.append({**attempt, "reason": "one | two\n<example>"})
    original = ledger.markdown_path.read_bytes()
    assert b"one &#124; two<br>&lt;example&gt;" in original
    ledger.markdown_path.unlink()
    assert ledger.rebuild_markdown().read_bytes() == original


def test_modified_or_incomplete_ledger_fails_closed(tmp_path, attempt):
    ledger = ExperimentLedger(tmp_path)
    ledger.append(attempt)
    original = ledger.path.read_bytes()
    ledger.path.write_bytes(original.replace(b'"decision":"accept"', b'"decision":"reject"'))
    with pytest.raises(LedgerError, match="integrity"):
        ledger.read()
    ledger.path.write_bytes(original[:-1])
    with pytest.raises(LedgerError, match="incomplete"):
        ledger.append({**attempt, "attempt_id": "attempt-2"})
    ledger.path.write_bytes(original.replace(b'"decision":"accept"', b'"decision":"accept","decision":"accept"'))
    with pytest.raises(LedgerError, match="Duplicate"):
        ledger.read()


def test_stale_lock_is_not_reclaimed(tmp_path, attempt):
    (tmp_path / ".ledger.lock").write_text("", encoding="utf-8")
    with pytest.raises(LedgerLockedError, match="reconcile"):
        ExperimentLedger(tmp_path).append(attempt)
    assert not (tmp_path / "ledger.jsonl").exists()


def test_g6_success_persists_marker_before_operation(tmp_path, package, hashes):
    ledger = ExperimentLedger(tmp_path)
    calls = []

    def operation():
        events = ledger.read()
        assert [row["event"] for row in events] == ["final_test_started"]
        assert list((tmp_path / ".sealed").glob("*.json"))
        calls.append(1)
        return {"n": 20, "metric": 0.75}

    completion = ledger.run_final(package, hashes, operation, configuration={"temperature": 0})
    start = ledger.read()[0]
    assert completion["event"] == "final_test_completed"
    assert calls == [1]
    assert ledger.assert_final_claim(package, hashes, start, configuration={"temperature": 0}) == completion
    gate = ledger.gate6(package, hashes, start, configuration={"temperature": 0})
    assert gate["passed"] is True and gate["status"] == "pass"
    assert ledger.attempts() == []
    with pytest.raises(SealedFinalError, match="second run"):
        ledger.run_final(package, hashes, operation, configuration={"temperature": 0})
    assert calls == [1]


def test_stale_selection_tip_blocks_final_callback_and_markers(tmp_path, package, hashes, attempt):
    ledger = ExperimentLedger(tmp_path)
    first = ledger.append(attempt)
    ledger.append({**attempt, "attempt_id": "concurrent-promotion"})
    original = ledger.path.read_bytes()
    calls = []
    for stale_tip in (None, first["event_hash"]):
        with pytest.raises(LedgerError, match="Ledger advanced since selection"):
            ledger.run_final(package, hashes, lambda: calls.append(1), expected_previous_hash=stale_tip)
    assert calls == []
    assert not (tmp_path / ".sealed").exists()
    assert ledger.path.read_bytes() == original


def test_final_selection_accepts_matching_tip(tmp_path, package, hashes, attempt):
    ledger = ExperimentLedger(tmp_path)
    prior = ledger.append(attempt)
    result = ledger.run_final(package, hashes, lambda: {"score": .7},
                              expected_previous_hash=prior["event_hash"])
    assert result["event"] == "final_test_completed"
    assert ledger.read()[1]["previous_hash"] == prior["event_hash"]


def test_final_selection_tip_guard_can_be_omitted(tmp_path, package, hashes, attempt):
    ledger = ExperimentLedger(tmp_path)
    ledger.append(attempt)
    result = ledger.run_final(package, hashes, lambda: {"score": .7})
    assert result["event"] == "final_test_completed"


def test_failed_final_stays_consumed_and_error_message_is_not_logged(tmp_path, package, hashes):
    ledger = ExperimentLedger(tmp_path)

    def operation():
        raise RuntimeError("private endpoint or credential would be here")

    with pytest.raises(RuntimeError):
        ledger.run_final(package, hashes, operation)
    events = ledger.read()
    assert [row["event"] for row in events] == ["final_test_started", "final_test_failed"]
    assert events[-1]["error_type"] == "RuntimeError"
    assert "private endpoint" not in ledger.path.read_text(encoding="utf-8")
    assert ledger.gate6(package, hashes, events[0])["passed"] is False
    with pytest.raises(SealedFinalError):
        ledger.start_final(package, hashes)
    with pytest.raises(SealedFinalError, match="ended"):
        ledger.complete_final(package, hashes, events[0], {"metric": 1})


def test_incomplete_final_is_not_a_successful_claim(tmp_path, package, hashes):
    ledger = ExperimentLedger(tmp_path)
    assert ledger.gate6(package, hashes)["status"] == "not_evaluated"
    start = ledger.start_final(package, hashes)
    assert ledger.gate6(package, hashes, start)["status"] == "fail"
    with pytest.raises(SealedFinalError, match="incomplete"):
        ledger.assert_final_claim(package, hashes, start)


@pytest.mark.parametrize("field", ["model", "version", "prompt_hash", "reasoning_setting", "adapter_id", "job_id", "hyperparameters", "grader_version"])
def test_any_changed_package_field_voids_previous_claim(tmp_path, package, hashes, field):
    ledger = ExperimentLedger(tmp_path)
    start = ledger.start_final(package, hashes)
    ledger.complete_final(package, hashes, start, {"metric": 0.7})
    modified = deepcopy(package)
    modified[field] = {"n_epochs": 3} if field == "hyperparameters" else ("b" * 64 if field == "prompt_hash" else "changed")
    with pytest.raises(SealedFinalError, match="claim is void"):
        ledger.assert_final_claim(modified, hashes, start)


def test_extra_package_fields_are_part_of_identity(tmp_path, package, hashes):
    ledger = ExperimentLedger(tmp_path)
    package["tool_definition_hash"] = "c" * 64
    first_hash = package_hash(package)
    start = ledger.start_final(package, hashes)
    ledger.complete_final(package, hashes, start, {})
    package["tool_definition_hash"] = "d" * 64
    assert package_hash(package) != first_hash
    assert ledger.gate6(package, hashes, start)["passed"] is False


@pytest.mark.parametrize("change", ["split", "configuration", "receipt"])
def test_changed_data_or_configuration_or_receipt_voids_claim(tmp_path, package, hashes, change):
    ledger = ExperimentLedger(tmp_path)
    config = {"temperature": 0}
    start = ledger.start_final(package, hashes, configuration=config)
    ledger.complete_final(package, hashes, start, {}, configuration=config)
    if change == "split":
        hashes["sealed_final"] = "b" * 64
    elif change == "configuration":
        config["temperature"] = 1
    else:
        start["binding_hash"] = "b" * 64
    assert ledger.gate6(package, hashes, start, configuration=config)["passed"] is False


def test_changing_split_cannot_allow_same_package_to_rerun(tmp_path, package, hashes):
    ledger = ExperimentLedger(tmp_path)
    ledger.start_final(package, hashes)
    hashes["sealed_final"] = "f" * 64
    with pytest.raises(SealedFinalError):
        ledger.start_final(package, hashes, configuration={"new": True})


def test_changed_package_cannot_reselect_on_same_final_split(tmp_path, package, hashes):
    ledger = ExperimentLedger(tmp_path)
    ledger.start_final(package, hashes)
    changed = {**package, "cosmetic_label": "a new package name"}
    with pytest.raises(SealedFinalError, match="reselection"):
        ledger.start_final(changed, hashes)
    # The refusal has not consumed the new package; it can use a genuinely new,
    # independently authored final set, whose distinct hash is supplied here.
    new_hashes = {**hashes, "sealed_final": "b" * 64}
    second = ledger.start_final(changed, new_hashes)
    assert second["package_hash"] == package_hash(changed)
    assert len(ledger.read()) == 2


def test_atomic_competing_final_requests_allow_one_start(tmp_path, package, hashes):
    def start():
        try:
            return ExperimentLedger(tmp_path).start_final(package, hashes)["event"]
        except (SealedFinalError, LedgerLockedError):
            return "refused"

    with ThreadPoolExecutor(max_workers=8) as pool:
        outcomes = list(pool.map(lambda _: start(), range(8)))
    assert outcomes.count("final_test_started") == 1
    assert outcomes.count("refused") == 7
    assert len(ExperimentLedger(tmp_path).read()) == 1


def test_competing_packages_cannot_share_one_sealed_final(tmp_path, package, hashes):
    def start(index):
        try:
            return ExperimentLedger(tmp_path).start_final({**package, "variant": index}, hashes)["event"]
        except (SealedFinalError, LedgerLockedError):
            return "refused"

    with ThreadPoolExecutor(max_workers=8) as pool:
        outcomes = list(pool.map(start, range(8)))
    assert outcomes.count("final_test_started") == 1
    assert outcomes.count("refused") == 7
    assert len(ExperimentLedger(tmp_path).read()) == 1


def test_permanent_marker_survives_missing_jsonl(tmp_path, package, hashes):
    ledger = ExperimentLedger(tmp_path)
    ledger.start_final(package, hashes)
    ledger.path.unlink()
    with pytest.raises(SealedFinalError, match="already consumed"):
        ledger.start_final(package, hashes)


def test_split_marker_refuses_changed_package_after_jsonl_removed(tmp_path, package, hashes):
    ledger = ExperimentLedger(tmp_path)
    ledger.start_final(package, hashes)
    ledger.path.unlink()
    with pytest.raises(SealedFinalError, match="already consumed"):
        ledger.start_final({**package, "extra": "changed"}, hashes)
    assert (tmp_path / ".sealed" / ("split-" + hashes["sealed_final"] + ".json")).exists()


@pytest.mark.parametrize("contents", [b'{"sealed_authority":false}', b'', b'not JSON', b'{"sealed_authority":true}'])
def test_exported_evidence_snapshot_cannot_start_final(tmp_path, package, hashes, attempt, contents):
    ledger = ExperimentLedger(tmp_path)
    ledger.append(attempt)
    original = ledger.path.read_bytes()
    (tmp_path / "ledger-snapshot.json").write_bytes(contents)
    with pytest.raises(SealedFinalError, match="not an authoritative sealed journal"):
        ledger.start_final(package, hashes)
    assert ledger.path.read_bytes() == original
    assert not (tmp_path / ".sealed").exists()


def test_snapshot_marker_is_rechecked_under_ledger_lock(tmp_path, package, hashes, monkeypatch):
    ledger = ExperimentLedger(tmp_path)
    original_lock = ledger._lock

    @contextmanager
    def export_before_lock_acquired():
        with original_lock():
            (tmp_path / "ledger-snapshot.json").write_text("", encoding="utf-8")
            yield

    monkeypatch.setattr(ledger, "_lock", export_before_lock_acquired)
    with pytest.raises(SealedFinalError, match="not an authoritative sealed journal"):
        ledger.start_final(package, hashes)
    assert not ledger.path.exists()
    assert not (tmp_path / ".sealed").exists()


def test_failure_to_persist_start_never_calls_sealed_operation(tmp_path, package, hashes, monkeypatch):
    import fsi_ft.ledger as module

    original = module._atomic_write
    ledger = ExperimentLedger(tmp_path)
    calls = []

    def fail_ledger(path, content):
        if path.name == "ledger.jsonl":
            raise OSError("simulated disk failure")
        original(path, content)

    monkeypatch.setattr(module, "_atomic_write", fail_ledger)
    with pytest.raises(OSError, match="disk failure"):
        ledger.run_final(package, hashes, lambda: calls.append(1))
    assert calls == []
    assert len(list((tmp_path / ".sealed").glob("*.json"))) == 2
    monkeypatch.setattr(module, "_atomic_write", original)
    with pytest.raises(SealedFinalError, match="already consumed"):
        ledger.start_final(package, hashes)
    with pytest.raises(SealedFinalError, match="already consumed"):
        ledger.start_final({**package, "extra": "changed"}, hashes)


@pytest.mark.parametrize("missing", ["prompt_hash", "version", "model", "grader_version", "split"])
def test_final_requires_complete_identity_before_consuming(tmp_path, package, hashes, missing):
    if missing == "split":
        hashes["optimizer"] = None
    else:
        package[missing] = None
    ledger = ExperimentLedger(tmp_path)
    with pytest.raises(LedgerError):
        ledger.start_final(package, hashes)
    assert not ledger.path.exists()
    assert not (tmp_path / ".sealed").exists()


def test_duplicate_completion_refused(tmp_path, package, hashes):
    ledger = ExperimentLedger(tmp_path)
    start = ledger.start_final(package, hashes)
    ledger.complete_final(package, hashes, start["event_id"], {"metric": 0.7})
    with pytest.raises(SealedFinalError, match="second completion"):
        ledger.complete_final(package, hashes, start, {"metric": 1})


def test_claim_receipt_from_another_ledger_is_refused(tmp_path, package, hashes):
    first = ExperimentLedger(tmp_path / "first")
    start = first.start_final(package, hashes)
    first.complete_final(package, hashes, start, {})
    with pytest.raises(SealedFinalError, match="No matching"):
        ExperimentLedger(tmp_path / "second").assert_final_claim(package, hashes, start)
