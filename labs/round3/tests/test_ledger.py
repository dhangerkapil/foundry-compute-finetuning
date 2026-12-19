"""Byte preservation and one-entry settlement of the shared spend ledger."""
from contextlib import contextmanager
from datetime import UTC, datetime

import pytest

from labs.round3 import ledger


CID = "a-extract-e1-lr03"
RECOVERY = CID + "-bs1-r1"
PREFIX = b"# Workshop spend\r\n\r\n- Prior LF entry\n- Prior CRLF entry\r\n"
SUFFIX = b"\n<!-- other task -->\r\n- Other task paid operation\n"
INTENT = {"created_at": "2026-12-13T17:00:00+00:00", "estimated_training_usd": 67.0,
          "estimate_basis": "fixture planning estimate", "hyperparameters": {"n_epochs": 1}}
ADMISSION = {"response": {"created_at": 1797186000}, "created_epoch": 1}


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "ROOT", tmp_path)
    state = {"locked": False, "locks": 0, "before_lock": None}
    @contextmanager
    def lock(name):
        assert name == "spend.lock"
        assert not state["locked"]
        state["locked"] = True
        state["locks"] += 1
        if state["before_lock"]:
            state["before_lock"]()
        try:
            yield
        finally:
            state["locked"] = False
    monkeypatch.setattr(ledger, "resource_lock", lock)
    path = tmp_path / "evidence/SPEND.md"
    path.parent.mkdir()
    path.write_bytes(PREFIX)
    return path, state


def summary(amount=3.6):
    return {"status": "succeeded", "cost_estimate_usd": amount, "billed_training_tokens": 1_000_000}


def test_original_append_and_settle_leave_mixed_endings_and_other_entries(world):
    path, state = world
    ledger.record_spend(CID, INTENT)
    before = path.read_bytes()
    assert before.startswith(PREFIX)
    path.write_bytes(before + SUFFIX)
    ledger.settle_spend(CID, summary())
    after = path.read_bytes()
    assert after.startswith(PREFIX) and after.endswith(SUFFIX)
    assert after.count(f"<!-- T83 training {CID} -->".encode()) == 1
    assert b"settled estimate USD 3.600000, replacing the earlier estimate" in after
    assert b"estimated USD 67.000000" in after
    assert state["locks"] == 2
    ledger.settle_spend(CID, summary())
    ledger.record_spend(CID, INTENT)
    assert path.read_bytes() == after


def test_original_settlement_keeps_own_crlf_and_missing_final_newline(world):
    path, _ = world
    marker = f"<!-- T83 training {CID} -->".encode()
    path.write_bytes(PREFIX + marker + b"\r\n- estimate\r\n" + SUFFIX.rstrip(b"\n"))
    ledger.settle_spend(CID, summary())
    actual = path.read_bytes()
    assert actual.startswith(PREFIX + marker + b"\r\n- estimate")
    assert b"not an invoice.\r\n" in actual
    assert actual.endswith(SUFFIX.rstrip(b"\n"))


def test_unknown_cost_keeps_reservation_and_never_formats_none(world):
    path, _ = world
    ledger.record_spend(CID, INTENT)
    ledger.settle_spend(CID, summary(None))
    actual = path.read_bytes()
    assert b"cost unknown; the earlier estimate remains unreconciled" in actual
    assert b"estimated USD 67.000000" in actual
    assert b"USD None" not in actual and b"replacing the earlier estimate" not in actual


def legacy_recovery():
    return (f"<!-- T83 recovery bs1-r1 {RECOVERY} -->\r\n"
            f"Recovery `{RECOVERY}`: USD 67.310000 training estimate, batch size 1, LR 0.3; "
            "planning bytes estimate, not an invoice.\r\n").encode()


def test_recovery_upgrades_legacy_estimate_and_replaces_duplicate_settlement(world):
    path, _ = world
    duplicate = (f"<!-- T83 recovery settled bs1-r1 {RECOVERY} -->\n"
                 f"Recovery `{RECOVERY}` ended `failed`; service-token cost estimate USD None.\n").encode()
    path.write_bytes(PREFIX + legacy_recovery() + SUFFIX + duplicate)
    ledger.spend(RECOVERY, None, ADMISSION, summary=summary(None))
    actual = path.read_bytes()
    assert actual.startswith(PREFIX)
    assert SUFFIX in actual
    assert actual.count(f"<!-- T83 recovery bs1-r1 {RECOVERY} -->".encode()) == 1
    assert b"T83 recovery settled" not in actual
    assert b"USD None" not in actual
    assert b"USD 67.310000 training estimate" in actual
    expected_date = datetime.fromtimestamp(ADMISSION["response"]["created_at"], UTC).isoformat(timespec="seconds")
    assert f"- {expected_date} (admitted):".encode() in actual
    assert f"[Operation intent](round3/recovery/bs1-r1/training/{RECOVERY}/intent.json)".encode() in actual
    assert b"/summary.json)" in actual
    assert b"not an invoice.\r\n" in actual
    ledger.spend(RECOVERY, None, ADMISSION, summary=summary(None))
    assert path.read_bytes() == actual


def test_recovery_record_then_admit_and_settle_is_single_entry(world):
    path, _ = world
    ledger.spend(RECOVERY, 67.0, {"created_epoch": 1})
    first = path.read_bytes()
    assert b"(recorded)" in first and b"(admitted)" not in first
    ledger.spend(RECOVERY, 67.0, {"created_epoch": 1})
    assert path.read_bytes() == first
    ledger.spend(RECOVERY, 1.2, ADMISSION, summary=summary(1.2))
    actual = path.read_bytes()
    assert b"USD 67.000000 training estimate" in actual
    assert b"settled estimate USD 1.200000, replacing the earlier estimate" in actual
    assert b"(admitted)" in actual and b"(recorded)" not in actual
    ledger.spend(RECOVERY, 67.0, ADMISSION)
    assert path.read_bytes() == actual


def test_entry_added_by_other_worker_before_lock_is_preserved(world):
    path, state = world
    ledger.record_spend(CID, INTENT)
    def concurrent_edit():
        path.write_bytes(path.read_bytes() + SUFFIX)
        state["before_lock"] = None
    state["before_lock"] = concurrent_edit
    ledger.settle_spend(CID, summary())
    assert path.read_bytes().endswith(SUFFIX)


@pytest.mark.parametrize("operation", [
    lambda: ledger.settle_spend(CID, summary()),
    lambda: ledger.spend(RECOVERY, 3.6, ADMISSION, summary=summary()),
])
def test_missing_estimate_fails_without_writing(world, operation):
    path, _ = world
    with pytest.raises(ValueError, match="missing"):
        operation()
    assert path.read_bytes() == PREFIX


def test_duplicate_estimate_fails_without_writing(world):
    path, _ = world
    path.write_bytes(PREFIX + legacy_recovery() * 2)
    before = path.read_bytes()
    with pytest.raises(ValueError, match="Duplicate"):
        ledger.spend(RECOVERY, 3.6, ADMISSION, summary=summary())
    assert path.read_bytes() == before


@pytest.mark.parametrize("amount", [float("nan"), float("inf"), -1, True])
def test_invalid_amount_never_rewrites_ledger(world, amount):
    path, _ = world
    with pytest.raises(ValueError):
        ledger.record_spend(CID, {**INTENT, "estimated_training_usd": amount})
    assert path.read_bytes() == PREFIX


def test_normalization_preserves_edits_and_restores_only_unchanged_line_endings():
    committed = b"head\r\nfirst\nchanged old\nlast\r\n"
    existing = b"head\r\nfirst\r\nchanged new\r\nlast\r\nadded\r\n"
    expected = b"head\r\nfirst\nchanged new\r\nlast\r\nadded\r\n"
    assert ledger.normalize_against_committed(existing, committed) == expected
    assert ledger.normalize_against_committed(expected, committed) == expected


def test_normalization_preserves_removed_lines_and_arbitrary_bytes():
    committed = b"one\nremove\ncontrol\x0bunchanged\nunterminated"
    existing = b"one\r\ncontrol\x0bunchanged\r\nunterminated"
    assert ledger.normalize_against_committed(existing, committed) == b"one\ncontrol\x0bunchanged\nunterminated"
