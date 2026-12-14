"""Offline checks for a bounded deployment lookup with parent confirmation."""
import subprocess

import pytest

from labs.round3 import host
from labs.round3.tests.test_host import CID, config, world  # noqa: F401


def lookup_clock(monkeypatch, durations):
    ticks, calls = [1000.0], []
    monkeypatch.setattr(host.deploy.time, "monotonic", lambda: ticks[0])

    def request(settings, method, path, *, timeout, **kwargs):
        assert settings.azure_config_dir == ""
        assert method == "GET"
        index = len(calls)
        calls.append(timeout)
        elapsed = durations[index]
        ticks[0] += min(elapsed, timeout)
        if elapsed > timeout:
            raise subprocess.TimeoutExpired("fixture GET", timeout)
        if index == 0:
            raise host.deploy.ArmError("fixture child missing", error_code="NotFound")
        return {"value": []}

    monkeypatch.setattr(host.deploy, "arm_request", request)
    return ticks, calls


def test_parent_confirmation_can_use_more_than_thirty_seconds(monkeypatch):
    ticks, calls = lookup_clock(monkeypatch, [31, 31])
    assert host.get(config(), "fsi-fixture-deployment-test") is None
    assert calls == [90, 59]
    assert ticks[0] == 1062


def test_total_lookup_budget_still_fails_closed(monkeypatch):
    ticks, calls = lookup_clock(monkeypatch, [80, 20])
    with pytest.raises(host.deploy.ArmError) as caught:
        host.get(config(), "fsi-fixture-deployment-test")
    assert not caught.value.not_found
    assert calls == [90, 10]
    assert ticks[0] == 1090


def test_authorization_failure_is_never_absence(monkeypatch):
    calls = []

    def request(settings, method, path, **kwargs):
        calls.append(method)
        raise host.deploy.ArmError("fixture denied", error_code="AuthorizationFailed")

    monkeypatch.setattr(host.deploy, "arm_request", request)
    with pytest.raises(host.deploy.ArmError) as caught:
        host.get(config(), "fsi-fixture-deployment-test")
    assert not caught.value.not_found
    assert calls == ["GET"]


@pytest.mark.parametrize("stop_reason", ["stop", "expiry"])
def test_no_put_after_stop_or_expiry_during_lookup(world, monkeypatch, stop_reason):
    original = host.deploy.get_deployment
    count = []

    def get(settings, name, **kwargs):
        count.append(name)
        if len(count) == 2:
            if stop_reason == "stop":
                host.save(host.paths(CID)[0] / "stop.json", {"task": "T83"})
            else:
                world.ticks[0] += host.LIFETIME - host.CLEANUP_MARGIN
        return original(settings, name, **kwargs)

    monkeypatch.setattr(host.deploy, "get_deployment", get)
    with pytest.raises(ValueError, match="stopped or expired during pre-PUT"):
        host.run(world.settings, CID, sleep=world.sleep)
    assert not any(method == "PUT" for method, _ in world.calls)
    assert host.read(host.paths(CID)[1] / "state.json")["status"] == "never_created"
