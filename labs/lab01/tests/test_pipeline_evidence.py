"""Public receipt ordering and privacy, with every external operation mocked."""
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from labs.lab01 import pipeline
from labs.lab01.tests.test_pipeline import pipeline_fixture, put


def test_public_gate_precedes_notices_cleanup_and_each_admission(pipeline_fixture, monkeypatch):
    args, _, identity, order = pipeline_fixture
    public = pipeline.ROOT / "evidence/lab01/sft-admission-gate.json"
    original_submit = pipeline.live.submit

    def notices(*unused):
        receipt = pipeline.read(public)
        assert receipt["gate"]["identity"] == identity
        assert "cleanup" not in receipt and "admitted" not in receipt
        assert [r["event"] for r in receipt["events"]] == ["gate_validated"]
        order.append("notice")

    def submit(settings, pack):
        receipt = pipeline.read(public)
        assert receipt["cleanup"]["status"] == "deleted"
        events = [r["event"] for r in receipt["events"]]
        assert events[:3] == ["gate_validated", "gate_notices_recorded", "cleanup_confirmed"]
        previous = pipeline.live.PACKS[:pipeline.live.PACKS.index(pack)]
        assert set(receipt.get("admitted", {})) == set(previous)
        return original_submit(settings, pack)

    monkeypatch.setattr(pipeline, "publish_gate", notices)
    monkeypatch.setattr(pipeline.live, "submit", submit)
    pipeline.run_pipeline(args)
    receipt = pipeline.read(public)
    assert receipt["admitted"] == {pack: "job-" + pack for pack in pipeline.live.PACKS}
    assert receipt["phase"] == "rendered_review_required"


def test_public_gate_redacts_connection_details_and_excludes_private_errors(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "ROOT", tmp_path)
    settings = SimpleNamespace(project_endpoint="https://secret.example.test/project",
        openai_endpoint="https://secret.example.test/openai", subscription_id="private-subscription-id",
        tenant_id="private-tenant-id", resource_group="private-resource-group",
        account_name="private-account-name", project_name="private-project-name")
    secrets = [*vars(settings).values(), "admin@private.onmicrosoft.com"]
    state = {"gate": {"identity": {"name": "fsi-lab01-base-fixture"}, "details": secrets,
                      "patterns": {"a-code": {"contract_sha256": "hash-kept"}}},
             "notice_errors": [{"stderr": "credentials should never be published"}]}
    pipeline.save_evidence(state, settings)
    public = tmp_path / "evidence/lab01/sft-admission-gate.json"
    text = public.read_text(encoding="utf-8")
    assert all(secret not in text for secret in secrets)
    assert "secret.example.test" not in text
    assert "notice_errors" not in text and "credentials" not in text
    assert "hash-kept" in text and "fsi-lab01-base-fixture" in text


def test_failed_public_write_prevents_external_effects_and_resume_reuses_gate(pipeline_fixture, monkeypatch):
    args, _, _, order = pipeline_fixture
    public = pipeline.ROOT / "evidence/lab01/sft-admission-gate.json"
    original_save = pipeline.save

    def denied(path, *values, **kwargs):
        if path == public:
            raise PermissionError("public evidence unavailable")
        return original_save(path, *values, **kwargs)

    monkeypatch.setattr(pipeline, "save", denied)
    guarded = []
    def interrupted_guard(*values):
        guarded.append(values[-1])
        raise values[-1]  # Simulate an operator stopping the guard before recovery.
    monkeypatch.setattr(pipeline, "guard_until_expiry", interrupted_guard)
    with pytest.raises(PermissionError, match="public evidence"):
        pipeline.run_pipeline(args)
    assert order == ["gate"]
    assert len(guarded) == 1
    assert "gate" in pipeline.read(args.journal)
    monkeypatch.setattr(pipeline, "save", original_save)
    pipeline.run_pipeline(args)
    assert order.count("gate") == 1
    assert pipeline.read(public)["phase"] == "rendered_review_required"


def test_cleanup_spend_is_reconciled_once_and_preserves_other_entries(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "ROOT", tmp_path)
    start = datetime(2026, 12, 11, 8, tzinfo=UTC)
    ended = start + timedelta(hours=2)
    identity = {"name": "fsi-lab01-base-fixture", "created_at": start.isoformat()}
    args = SimpleNamespace(baseline_receipt=tmp_path / "outputs/base.json",
                           public_receipt=tmp_path / "evidence/lab01/base.json")
    put(args.baseline_receipt, {"estimated_hourly_usd": 3.95})
    ledger = tmp_path / "evidence/SPEND.md"
    ledger.parent.mkdir(parents=True)
    ledger.write_text("# Spend\n\nExisting unrelated allowance.\n", encoding="utf-8")
    cleanup = {"status": "deleted", "deleted_at": ended.isoformat()}
    pipeline.record_cleanup_spend(args, identity, cleanup)
    pipeline.record_cleanup_spend(args, identity, cleanup)
    text = ledger.read_text(encoding="utf-8")
    assert text.count("<!-- pipeline-cleanup:") == 1
    assert "Existing unrelated allowance." in text
    assert "USD 7.900000" in text and "adds no new operation allowance" in text
    assert "not an invoice total" in text and "lab01/base.json" in text
