"""Run against the prospective integrated helpers; synthetic receipts only."""
import json
from pathlib import Path
import tempfile
import unittest
import pytest
from labs.hc4 import training_journal as journal, training_continuation as continuation, training_runtime as runtime
from labs.hc4.tests.test_training_runtime import work
from labs.hc4.tests.test_training_continuation import prepared


def test_canonical_marked_real_g7_admission_refuses_upload_before_callback(work):
    work.authorize()
    path = work.folder / "admission.json"
    admitted = json.loads(path.read_text(encoding="utf-8"))
    assert admitted["G7"] == {"execute": True, "approve_billable": True}
    admitted.update(rehearsal=True, authority="none", rehearsal_run_id="fixture-run", rehearsal_receipt_id="fixture-receipt")
    admitted["receipt_sha256"] = journal.digest({k: v for k, v in admitted.items() if k != "receipt_sha256"})
    path.write_text(json.dumps(admitted), encoding="utf-8")
    with pytest.raises(ValueError, match="Rehearsal record"):
        work.runner.upload("train", lambda *args: pytest.fail("callback reached"), **work.checks)
    assert work.calls == []
    assert not (work.folder / "journal/upload_train/intent.json").exists()


def test_marked_otherwise_valid_real_continuation_event_is_rejected(prepared):
    from fsi_ft.gates import gate7
    from fsi_ft.ledger import ExperimentLedger
    state = prepared()
    before = (state.source / "ledger.jsonl").read_bytes()
    head = state.head
    row = {key: head[key] for key in ("package", "split_hashes", "configuration", "measurement_source")}
    row.update(kind="training", metrics={}, cost={}, latency={},
        gates={"G1": head["gates"]["G1"], "G7": gate7(execute=True, approve_billable=True)},
        headroom_event_id=head["event_id"], training_rung="sft", attempt_id="single-90a-start",
        decision="training_started", reason="Tagged rehearsal fixture", rehearsal=True, authority="none",
        rehearsal_run_id="fixture-run", rehearsal_receipt_id="fixture-receipt")
    ExperimentLedger(state.destination).append(row)
    assert ExperimentLedger(state.destination).read()[-1]["rehearsal"] is True
    with pytest.raises(ValueError, match="Rehearsal record"):
        continuation._verify_local(state.path, state.root)
    assert (state.source / "ledger.jsonl").read_bytes() == before


class RehearsalRejection(unittest.TestCase):
    def test_each_marker_is_rejected_even_with_a_valid_canonical_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "scratch-receipt.json"
            for marker, value in (("rehearsal", True), ("rehearsal", False), ("authority", "none"),
                ("rehearsal_run_id", "fixture-run"), ("rehearsal_receipt_id", "fixture-receipt")):
                with self.subTest(marker=marker, value=value):
                    unsigned = {"task": "T90", marker: value}
                    record = {**unsigned, "receipt_sha256": journal.digest(unsigned)}
                    path.write_text(json.dumps(record), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "Rehearsal record"):
                        journal._read(path)
                    with self.assertRaisesRegex(ValueError, "Rehearsal record"):
                        continuation._read(path)
                    with self.assertRaisesRegex(ValueError, "Rehearsal record"):
                        runtime.validate_registration(record)

    def test_live_receipt_writer_and_reader_are_unchanged(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "receipt.json"
            written = journal._write(path, {"task": "T90", "value": "fixture"})
            self.assertEqual(journal._read(path), written)

    def test_ledger_rejection_does_not_require_changing_legacy_ledger(self):
        row = {"rehearsal": True, "authority": "none", "event": "attempt"}
        with self.assertRaisesRegex(ValueError, "Rehearsal record"):
            journal.reject_rehearsal(row)


if __name__ == "__main__":
    unittest.main()
