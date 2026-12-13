"""Offline checks for the LoRA demo's delete-by, cost cap and request scope."""
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import lora_demo as demo  # noqa: E402

SEEN = datetime(2026, 12, 11, 19, 7, tzinfo=UTC)


def test_delete_by_is_one_hour_after_creation_and_cost_is_capped():
    assert demo.delete_by(SEEN) - SEEN == timedelta(hours=1)
    assert demo.max_cost(1) == pytest.approx(15.82)


def test_created_at_prefers_the_earlier_service_time():
    assert demo.created_at({"systemData": {"createdAt": "2026-12-11T19:06:35.44Z"}}, SEEN) < SEEN
    assert demo.created_at({}, SEEN) == SEEN
    assert demo.created_at({"systemData": {"createdAt": "not a time"}}, SEEN) == SEEN
    # A clock-skewed later service time never extends the delete-by window.
    assert demo.created_at({"systemData": {"createdAt": "2026-12-11T20:00:00Z"}}, SEEN) == SEEN


def test_requests_stay_on_this_demos_deployments(monkeypatch):
    settings = SimpleNamespace(azure_config_dir="", tenant_id="t", account_resource_id="/subscriptions/s/acct")
    arm = demo.Arm(settings)
    for url in ("https://management.azure.com/subscriptions/s/acct/managedComputeDeployments/other?api-version=x",
                "https://example.com/adapterDeployments/x"):
        with pytest.raises(ValueError):
            arm.call("GET", url)
    assert arm.target_url.endswith(f"/managedComputeDeployments/{demo.TARGET}?api-version={demo.MANAGED_API}")
    assert demo.TARGET != demo.ADAPTER


def test_summary_keeps_deployment_identity_only():
    resource = {"name": "n", "sku": {"capacity": 1}, "properties": {"provisioningState": "Succeeded",
                "model": "m", "secretish": "x"}, "systemData": {"createdAt": "c", "createdBy": "someone"}}
    assert demo.summary(resource) == {"name": "n", "sku": {"capacity": 1}, "provisioningState": "Succeeded",
                                      "model": "m", "createdAt": "c"}
    assert demo.summary(None) is None


class Clock:
    """Fake time: sleep advances both the monotonic and the wall clock."""

    def __init__(self):
        self.seconds = 0.0

    def monotonic(self):
        return self.seconds

    def sleep(self, seconds):
        self.seconds += seconds

    def now(self):
        return SEEN + timedelta(seconds=self.seconds)


class FakeArm:
    target_url, adapter_url = "target", "adapter"

    def __init__(self, get, cleanups=()):
        self._get, self.cleanups, self.cleanup_calls, self.gets = get, list(cleanups), 0, 0

    def get(self, url):
        self.gets += 1
        result = self._get(url, self.gets)
        if isinstance(result, Exception):
            raise result
        return result

    def cleanup(self):
        self.cleanup_calls += 1
        result = self.cleanups.pop(0) if self.cleanups else {"target": "absent"}
        if isinstance(result, Exception):
            raise result
        return result


TARGET = {"name": demo.TARGET, "properties": {"provisioningState": "Creating"},
          "systemData": {"createdAt": SEEN.isoformat()}}


@pytest.fixture
def clock(monkeypatch, tmp_path):
    fake = Clock()
    monkeypatch.setattr(demo, "time", SimpleNamespace(monotonic=fake.monotonic, sleep=fake.sleep))
    monkeypatch.setattr(demo, "now", fake.now)
    monkeypatch.setattr(demo, "EVIDENCE", tmp_path)
    saved = []
    monkeypatch.setattr(demo, "save", lambda name, value, settings: saved.append((name, dict(value))))
    fake.saved = saved
    return fake


def test_guard_keeps_polling_through_a_read_error_and_deletes_at_delete_by(clock):
    # Agent-B's repro: target on the first GET, GET 503 on the second, target still present after.
    arm = FakeArm(lambda url, n: RuntimeError("GET 503 temporary service failure") if n == 2 else TARGET)
    receipt = demo.guard(arm, None)
    assert receipt["state"] == "deleted_by_guard"
    assert arm.cleanup_calls == 1
    assert receipt["transient_errors"] == 1 and "503" in receipt["last_error"]
    assert clock.now() >= demo.delete_by(SEEN)
    assert "poll_error" in [value["state"] for _, value in clock.saved]
    assert demo.exit_code(receipt) == 0


def test_guard_deletes_even_when_every_receipt_write_fails(clock, monkeypatch):
    def broken(name, value, settings):
        raise OSError("disk full")
    monkeypatch.setattr(demo, "save", broken)
    receipt = demo.guard(FakeArm(lambda url, n: TARGET), None)
    assert receipt["state"] == "deleted_by_guard"
    assert receipt["receipt_errors"] and len(receipt["receipt_errors"]) <= 5


def test_guard_retries_cleanup_then_reports_success(clock):
    failure = RuntimeError("DELETE 500: busy")
    arm = FakeArm(lambda url, n: TARGET, cleanups=[failure, failure, {"target": "absent"}])
    receipt = demo.guard(arm, None)
    assert receipt["state"] == "deleted_by_guard"
    assert receipt["cleanup_attempts"] == 3 and arm.cleanup_calls == 3
    assert "cleanup_retrying" in [value["state"] for _, value in clock.saved]


def test_guard_fails_visibly_when_cleanup_never_confirms(clock):
    arm = FakeArm(lambda url, n: TARGET, cleanups=[RuntimeError("deletion not confirmed in time")] * 1000)
    receipt = demo.guard(arm, None)
    assert receipt["state"] == "cleanup_failed"
    assert clock.now() >= demo.delete_by(SEEN) + demo.CLEANUP_WINDOW
    assert demo.exit_code(receipt) == 1


def test_guard_reports_unknown_not_absent_after_read_errors(clock):
    receipt = demo.guard(FakeArm(lambda url, n: RuntimeError("token refresh failed")), None, wait_for_target=60)
    assert receipt["state"] == "target_unknown"
    assert demo.exit_code(receipt) == 1
    absent = demo.guard(FakeArm(lambda url, n: None), None, wait_for_target=60)
    assert absent["state"] == "target_never_appeared" and demo.exit_code(absent) == 0


def test_restarted_guard_never_moves_delete_by_later(clock):
    earlier = SEEN + timedelta(minutes=10)
    (demo.EVIDENCE / "guard.json").write_text(json.dumps(
        {"state": "poll_error", "target": {"name": demo.TARGET}, "delete_by": earlier.isoformat()}), encoding="utf-8")
    receipt = demo.guard(FakeArm(lambda url, n: TARGET), None)
    assert receipt["delete_by"] == demo.stamp(earlier)
    assert receipt["state"] == "deleted_by_guard" and clock.now() < demo.delete_by(SEEN)
    # A finished guard's receipt is history, not a deadline.
    (demo.EVIDENCE / "guard.json").write_text(json.dumps(
        {"state": "already_absent", "target": {"name": demo.TARGET}, "delete_by": earlier.isoformat()}), encoding="utf-8")
    assert demo.prior_guard() is None


def test_restarted_guard_keeps_its_deadline_through_startup_read_errors(clock):
    # Agent-B's repro: saved delete-by 19:17, every GET fails after the restart at 19:07.
    earlier = SEEN + timedelta(minutes=10)
    (demo.EVIDENCE / "guard.json").write_text(json.dumps(
        {"state": "armed", "target": {"name": demo.TARGET}, "created_at": "2026-12-11T18:17:00+00:00",
         "delete_by": earlier.isoformat()}), encoding="utf-8")
    arm = FakeArm(lambda url, n: RuntimeError("GET 503 temporary service failure"))
    receipt = demo.guard(arm, None)
    assert receipt["state"] == "deleted_by_guard" and arm.cleanup_calls == 1
    assert earlier <= clock.now() < earlier + timedelta(minutes=2)
    assert {value.get("delete_by") for _, value in clock.saved} == {demo.stamp(earlier)}
    assert "target_unknown" not in [value["state"] for _, value in clock.saved]
    assert receipt["target"] == {"name": demo.TARGET} and demo.exit_code(receipt) == 0


class Broken:
    def write(self, text):
        raise OSError(28, "No space left on device")

    def flush(self):
        raise OSError(28, "No space left on device")


def test_run_cleans_up_even_when_receipt_writes_fail(clock, monkeypatch):
    def broken(name, value, settings):
        raise OSError("disk full")
    monkeypatch.setattr(demo, "save", broken)
    arm = FakeArm(lambda url, n: RuntimeError("GET 503"))
    receipt = demo.run(arm, None)
    assert arm.cleanup_calls == 1
    assert receipt["state"] == "failed_before_calls" and receipt["cleanup_state"] == "deleted"
    assert receipt["receipt_errors"]


def test_cleanup_survives_receipt_and_stderr_failing_together(clock, monkeypatch):
    def broken(name, value, settings):
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(demo, "save", broken)
    monkeypatch.setattr(sys, "stderr", Broken())
    arm = FakeArm(lambda url, n: RuntimeError("GET 503"))
    receipt = demo.run(arm, None)
    assert arm.cleanup_calls == 1 and receipt["cleanup_state"] == "deleted"
    guarded = FakeArm(lambda url, n: TARGET)
    assert demo.guard(guarded, None)["state"] == "deleted_by_guard" and guarded.cleanup_calls == 1
    demo.say("closed pipe", Broken())


def test_run_retries_cleanup_and_leaves_the_rest_to_the_guard(clock):
    arm = FakeArm(lambda url, n: RuntimeError("GET 503"), cleanups=[RuntimeError("DELETE 500")] * 1000)
    receipt = demo.run(arm, None)
    assert arm.cleanup_calls > 1
    assert receipt["cleanup_state"].startswith("cleanup_failed")
    assert demo.exit_code(receipt) == 1
