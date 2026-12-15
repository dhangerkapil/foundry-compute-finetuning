"""Offline service-probe admission and dispatch-boundary regressions."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
import inspect
from types import SimpleNamespace

import pytest

from labs.hc4 import grader_probe as probe, r0


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    monkeypatch.setattr(r0, "ROOT", tmp_path)
    monkeypatch.setattr(r0, "enabled", lambda: True)
    monkeypatch.setattr(probe, "SOURCES", ())
    monkeypatch.setattr(probe, "samples", lambda: ([{
        "id": "native-invalid", "item": {"reference_coding": {}},
        "model_sample": "{}", "expected_reward": 0.0,
    }], {}))
    settings = {
        name: SimpleNamespace(account_resource_id=f"/fixture/{name}", tenant_id="fixture-tenant",
                              openai_endpoint=f"https://{name}.example.invalid")
        for name in probe.training.RESOURCE_ENV_FILES
    }
    env_settings = {env: settings[name] for name, env in probe.training.RESOURCE_ENV_FILES.items()}
    monkeypatch.setattr(probe.Settings, "load", lambda path: env_settings[path.name])
    out = tmp_path / "outputs/probe"
    registration = probe.prepare(out)
    return SimpleNamespace(out=out, settings=settings, registration=registration)


def save_registration(work, change):
    value = deepcopy(work.registration)
    change(value)
    value["registration_sha256"] = r0.canonical_hash({k: v for k, v in value.items() if k != "registration_sha256"})
    (work.out / "registration.json").write_text(json.dumps(value), encoding="utf-8")


@pytest.mark.parametrize("defect", ["empty_resources", "foreign_env", "request_count", "grader_hash"])
def test_rehashed_protocol_cannot_change_probe_coverage_or_sources(workspace, defect):
    def change(value):
        if defect == "empty_resources":
            value.update(resources={}, maximum_requests=0)
        elif defect == "foreign_env":
            value["resources"]["primary"]["env_file"] = "../another-context/.env"
        elif defect == "request_count":
            value["maximum_requests"] = 0
        else:
            value["grader_source_sha256"] = "0" * 64
    save_registration(workspace, change)
    with pytest.raises(ValueError):
        probe.verify(workspace.out)


def install_offline_clients(monkeypatch, clock, requests, *, auth_delay=0):
    import azure.identity
    from fsi_ft import clients

    class FixedDatetime(datetime):
        calls = 0

        @classmethod
        def now(cls, tz=None):
            cls.calls += 1
            # Capture starts normally; its first dispatch check has one second left.
            if auth_delay and cls.calls == 2:
                clock[0] += timedelta(seconds=1199)
            return clock[0]

    class Credential:
        def __init__(self, *args, **kwargs):
            pass

        def get_token(self, *args, **kwargs):
            clock[0] += timedelta(seconds=auth_delay)
            return SimpleNamespace(token="fixture-token")

    class Client:
        def __init__(self, settings, credential):
            self.settings, self.credential = settings, credential
            self.fine_tuning = SimpleNamespace(alpha=SimpleNamespace(graders=self))

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def with_options(self, **kwargs):
            assert kwargs["max_retries"] == 0 and 0 < kwargs["timeout"] <= 90
            return self

        def validate(self, *, grader):
            self.credential.get_token("https://cognitiveservices.azure.com/.default")
            requests.append(("validate", clock[0], self.settings.openai_endpoint))
            return SimpleNamespace(model_dump=lambda **kwargs: {"grader": grader})

        def run(self, **kwargs):
            requests.append(("run", clock[0], self.settings.openai_endpoint))
            return SimpleNamespace(model_dump=lambda **kwargs: {"reward": 0, "metadata": {"errors": {}}})

    monkeypatch.setattr(probe, "datetime", FixedDatetime)
    monkeypatch.setattr(azure.identity, "AzureCliCredential", Credential)
    monkeypatch.setattr(clients, "make_client", lambda settings, *, credential, **kwargs: Client(settings, credential))


def test_endpoint_drift_stops_before_any_service_request(workspace, monkeypatch):
    calls = []
    install_offline_clients(monkeypatch, [datetime(2030, 1, 1, tzinfo=UTC)], calls)
    workspace.settings["primary"].openai_endpoint = "https://changed.example.invalid"
    with pytest.raises(ValueError):
        probe.capture(workspace.out, execute=True, approve_billable=True)
    assert calls == []


def test_actual_client_settings_are_bound_not_a_second_configuration_read(workspace, monkeypatch):
    calls = []
    install_offline_clients(monkeypatch, [datetime(2030, 1, 1, tzinfo=UTC)], calls)
    original_load = probe.Settings.load

    def load(path):
        actual = deepcopy(original_load(path))
        if inspect.currentframe().f_back.f_code.co_name == "capture":
            actual.openai_endpoint = "https://changed-between-reads.example.invalid"
        return actual

    monkeypatch.setattr(probe.Settings, "load", load)
    with pytest.raises(ValueError):
        probe.capture(workspace.out, execute=True, approve_billable=True)
    assert calls == []


def test_endpoint_aliases_cannot_count_as_two_service_resources(workspace):
    workspace.settings["secondary"].openai_endpoint = workspace.settings["primary"].openai_endpoint + "/"
    with pytest.raises(ValueError):
        probe.resources()


def test_authentication_cannot_admit_a_post_after_deadline(workspace, monkeypatch):
    calls, clock = [], [datetime(2030, 1, 1, tzinfo=UTC)]
    install_offline_clients(monkeypatch, clock, calls, auth_delay=2)
    result = probe.capture(workspace.out, execute=True, approve_billable=True)
    assert calls == []
    assert result["status"] == "incomplete_or_failed"


def test_coordinator_delay_cannot_admit_a_cached_token_request_after_deadline(workspace, monkeypatch):
    calls, clock = [], [datetime(2030, 1, 1, tzinfo=UTC)]
    install_offline_clients(monkeypatch, clock, calls)
    enabled_checks = []

    def enabled():
        enabled_checks.append(True)
        if len(enabled_checks) == 2:
            clock[0] += timedelta(seconds=1201)
        return True

    monkeypatch.setattr(r0, "enabled", enabled)
    result = probe.capture(workspace.out, execute=True, approve_billable=True)
    assert [operation for operation, _, _ in calls] == ["validate"]
    assert result["status"] == "incomplete_or_failed"


def test_fresh_claim_prevents_repeat_probe_dispatch(workspace, monkeypatch):
    calls = []
    install_offline_clients(monkeypatch, [datetime(2030, 1, 1, tzinfo=UTC)], calls)
    result = probe.capture(workspace.out, execute=True, approve_billable=True)
    assert result["status"] == "passed" and len(calls) == 4
    with pytest.raises(FileExistsError):
        probe.capture(workspace.out, execute=True, approve_billable=True)
    assert len(calls) == 4


@pytest.mark.parametrize("reward, errors, expected", [(1, {}, True), (0, {}, False),
    (True, {}, False), (float("nan"), {}, False), (1, {"runtime": "failed"}, False), (1, None, False)])
def test_reward_parity_requires_exact_numeric_reward_and_no_errors(reward, errors, expected):
    assert probe.response_ok({"id": "sample", "expected_reward": 1.0},
                             {"reward": reward, "metadata": {"errors": errors}}, {}) is expected
