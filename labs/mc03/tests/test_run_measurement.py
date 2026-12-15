"""Verify the runner against MC-2's actual teardown return contract."""
from types import SimpleNamespace

from labs.mc03 import run_measurement as runner


def test_completed_teardown_reads_lifecycle_status_not_return_value():
    serving = SimpleNamespace(receipt={"status": "ready"})

    def teardown():
        detail = {"target": {"confirmed_absent_at": "2026-12-15T01:00:00Z"}, "adapters": {}}
        serving.receipt.update(status="deleted", teardown=detail)
        return detail  # ManagedServing.teardown returns detail with no status.

    serving.teardown = teardown
    summary = {"status": "complete"}
    runner.finish_cleanup(serving, summary)
    assert summary == {"status": "complete", "cleanup_status": "deleted"}


def test_ownership_refusal_is_never_successful_cleanup():
    serving = SimpleNamespace(receipt={"status": "ready"})

    def teardown():
        serving.receipt.update(status="manual_cleanup_required", teardown_refused={"reason": "ownership changed"})
        raise runner.managed.OwnershipError("ownership changed")

    serving.teardown = teardown
    summary = {"status": "complete"}
    runner.finish_cleanup(serving, summary)  # Uses the real MC-2 refusal wrapper.
    assert summary == {"status": "incomplete", "cleanup_status": "manual_cleanup_required"}


def test_nothing_owned_contract_is_retained():
    serving = SimpleNamespace(receipt={"status": "prepared"},
                              teardown=lambda: {"nothing_owned": "No create was sent", "target_observed": "absent"})
    summary = {"status": "incomplete"}
    runner.finish_cleanup(serving, summary)
    assert summary == {"status": "incomplete", "cleanup_status": "nothing_owned"}
