"""Offline transport, identity and no-replay checks for the project grader probe."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from labs.hc4 import grader_project_probe as probe, r0


def fixture_endpoint(path="/api/projects/project-fixture", *, account="primary",
                     dns_suffix="services.ai.azure.com", port=""):
    """Build fictional test routes without embedding a complete account URL."""
    return "https://" + account + "." + dns_suffix + port + path


@pytest.fixture
def work(tmp_path, monkeypatch):
    monkeypatch.setattr(probe, "ROOT", tmp_path)
    monkeypatch.setattr(probe, "SOURCES", ())
    enabled_roots = []
    def enabled(*, root):
        enabled_roots.append(root)
        return True
    monkeypatch.setattr(r0, "enabled", enabled)
    sample_rows = [{"id": f"native-{i}", "item": {"reference_coding": {"fixture": i}},
                    "model_sample": "{}", "expected_reward": float(i % 2)} for i in range(14)]
    monkeypatch.setattr(probe.grader_probe, "samples", lambda: (deepcopy(sample_rows), {}))
    settings = SimpleNamespace(account_resource_id="/fixture/primary", account_name="primary", project_name="project-fixture",
        tenant_id="fixture-tenant", project_endpoint=fixture_endpoint())
    monkeypatch.setattr(probe.Settings, "load", lambda path: deepcopy(settings))
    out = tmp_path / "outputs/project-probe"
    reg = probe.prepare(out, execute=True, approve_billable=True)
    return SimpleNamespace(root=tmp_path, out=out, reg=reg, settings=settings, enabled_roots=enabled_roots)


def install_client(work, monkeypatch, *, wrong_url=False, bad_validate=False, drift_copy=False, fail_sample=None, validate_error=None):
    calls, options, clients = [], [], []
    class Client:
        def __init__(self):
            self.base_url = probe.project_url(work.settings) if not wrong_url else "https://wrong.example.invalid/openai/v1/"
            self.fine_tuning = SimpleNamespace(alpha=SimpleNamespace(graders=self))
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def with_options(self, **kwargs):
            assert kwargs["max_retries"] == 0 and 0 < kwargs["timeout"] <= work.reg["timeout_seconds"]
            options.append(kwargs)
            if drift_copy:
                clone = Client()
                clone.base_url = "https://wrong.example.invalid/openai/v1/"
                return clone
            return self
        def validate(self, *, grader):
            calls.append("validate")
            if validate_error is not None:
                raise validate_error
            return SimpleNamespace(model_dump=lambda **kwargs: {"grader": {} if bad_validate else grader})
        def run(self, *, grader, item, model_sample):
            number = item["reference_coding"]["fixture"]
            calls.append(number)
            if number == fail_sample:
                raise TimeoutError("fixture timed out")
            return SimpleNamespace(model_dump=lambda **kwargs: {"reward": float(number % 2), "metadata": {"errors": {}}})
    def factory(settings, budget, coordination):
        assert probe.resource_binding(settings) == work.reg["resource"]
        assert coordination == work.root
        client = Client()
        clients.append(client)
        return client
    monkeypatch.setattr(probe, "make_client", factory)
    return calls, options, clients


def test_registration_binds_primary_project_scope_and_exact_fifteen_requests(work):
    resource = work.reg["resource"]
    assert resource["alias"] == "primary" and resource["env_file"] == ".env"
    assert resource["route"] == "project" and resource["token_scope"] == "https://ai.azure.com/.default"
    assert resource["actual_base_url_sha256"] == probe._hash(probe.project_url(work.settings))
    assert resource["project_sha256"] != resource["account_sha256"]
    assert work.reg["maximum_requests"] == 15 and len(work.reg["samples"]) == 14
    assert work.reg["timeout_seconds"] == 90 and work.reg["max_duration_seconds"] == 1200
    assert "timeout_policy" not in work.reg
    assert work.reg["training_authorized"] is False
    assert work.enabled_roots == [work.root]


@pytest.mark.parametrize("endpoint", [
    fixture_endpoint(""),
    fixture_endpoint("/openai/v1"),
    fixture_endpoint("/api/projects/another-project"),
    fixture_endpoint(account="another-account"),
    fixture_endpoint(dns_suffix="openai.azure.com"),
    fixture_endpoint(port=":443"),
    fixture_endpoint("/api/projects/../project-fixture"),
    fixture_endpoint() + "?extra=1",
    fixture_endpoint() + "#fragment",
])
def test_only_configured_account_and_exact_project_path_are_accepted(work, endpoint):
    settings = deepcopy(work.settings)
    settings.project_endpoint = endpoint
    with pytest.raises(ValueError, match="configured account"):
        probe.resource_binding(settings)


@pytest.mark.parametrize("action", ["prepare", "capture"])
@pytest.mark.parametrize("flags", [{}, {"execute": True}, {"approve_billable": True}])
def test_g7_refuses_before_registration_or_network(work, monkeypatch, action, flags):
    monkeypatch.setattr(probe, "verify", lambda *a: pytest.fail("Verification before G7"))
    monkeypatch.setattr(probe, "make_client", lambda *a: pytest.fail("Client before G7"))
    with pytest.raises(ValueError):
        getattr(probe, action)(work.out if action == "capture" else work.root / "outputs/fresh", **flags)
    assert not (work.out / "capture-claim.json").exists()


@pytest.mark.parametrize("field", ["project_endpoint", "project_name", "account_name", "account_resource_id", "tenant_id"])
def test_resource_drift_refuses_before_claim_or_client(work, monkeypatch, field):
    value = getattr(work.settings, field)
    setattr(work.settings, field, value + "-changed")
    monkeypatch.setattr(probe, "make_client", lambda *a: pytest.fail("Client before resource match"))
    with pytest.raises(ValueError):
        probe.capture(work.out, execute=True, approve_billable=True)
    assert not (work.out / "capture-claim.json").exists()


@pytest.mark.parametrize("defect", ["scope", "route", "requests", "samples", "timeout", "sources"])
def test_rehashed_protocol_drift_is_rejected(work, defect):
    reg = deepcopy(work.reg)
    if defect == "scope":
        reg["resource"]["token_scope"] = "https://cognitiveservices.azure.com/.default"
    elif defect == "route":
        reg["resource"]["route"] = "account"
    elif defect == "requests":
        reg["maximum_requests"] = 30
    elif defect == "samples":
        reg["samples"] = reg["samples"][:-1]
    elif defect == "timeout":
        reg["timeout_seconds"] = 91
    else:
        reg["source_sha256"] = {"changed.py": "0"*64}
    reg["registration_sha256"] = r0.canonical_hash({k: v for k, v in reg.items() if k != "registration_sha256"})
    (work.out / "registration.json").write_text(json.dumps(reg), encoding="utf-8")
    with pytest.raises(ValueError):
        probe.verify(work.out)


def test_actual_client_route_mismatch_refuses_before_request(work, monkeypatch):
    calls, _, _ = install_client(work, monkeypatch, wrong_url=True)
    with pytest.raises(ValueError, match="Actual client"):
        probe.capture(work.out, execute=True, approve_billable=True)
    assert calls == []


def test_changed_configuration_between_verifier_and_client_refuses(work, monkeypatch):
    calls = []
    original_load = probe.Settings.load
    count = []
    def load(path):
        value = original_load(path)
        count.append(path)
        if len(count) == 2:
            value.project_endpoint += "-changed"
        return value
    monkeypatch.setattr(probe.Settings, "load", load)
    monkeypatch.setattr(probe, "make_client", lambda *a: calls.append(True))
    with pytest.raises(ValueError, match="configured"):
        probe.capture(work.out, execute=True, approve_billable=True)
    assert calls == [] and not (work.out / "capture-claim.json").exists()


def test_rehashed_registration_cannot_make_verifier_open_sealed_content(work, monkeypatch):
    reg = deepcopy(work.reg)
    reg["inputs_sha256"] = {"data/sealed-must-not-open/items.jsonl": "0"*64}
    reg["registration_sha256"] = r0.canonical_hash({k: v for k, v in reg.items() if k != "registration_sha256"})
    (work.out / "registration.json").write_text(json.dumps(reg), encoding="utf-8")
    native_open = Path.open
    def checked(path, *args, **kwargs):
        assert not any(part.startswith("sealed") for part in path.parts), "Opened sealed content"
        return native_open(path, *args, **kwargs)
    monkeypatch.setattr(Path, "open", checked)
    with pytest.raises(ValueError, match="samples changed"):
        probe.verify(work.out)


def test_with_options_cannot_switch_routes_before_dispatch(work, monkeypatch):
    calls, _, _ = install_client(work, monkeypatch, drift_copy=True)
    result = probe.capture(work.out, execute=True, approve_billable=True)
    assert result["status"] == "incomplete_or_failed" and calls == []
    assert result["attempted_requests"] == 1


def test_exact_rewards_are_retained_and_fresh_claim_blocks_replay(work, monkeypatch):
    calls, options, _ = install_client(work, monkeypatch)
    result = probe.capture(work.out, execute=True, approve_billable=True)
    assert result["status"] == "passed" and result["attempted_requests"] == 15
    assert calls == ["validate", *range(14)] and len(options) == 15
    assert result["training_authorized"] is False and result["model_inference_calls"] == result["resource_mutations"] == 0
    with pytest.raises(ValueError, match="never be replayed"):
        probe.capture(work.out, execute=True, approve_billable=True)
    assert len(calls) == 15


def test_failed_validation_stops_remaining_reward_calls(work, monkeypatch):
    calls, _, _ = install_client(work, monkeypatch, bad_validate=True)
    result = probe.capture(work.out, execute=True, approve_billable=True)
    assert calls == ["validate"] and result["status"] == "incomplete_or_failed"


def test_timeout_is_retained_without_retry_or_replacement(work, monkeypatch):
    calls, _, _ = install_client(work, monkeypatch, fail_sample=4)
    result = probe.capture(work.out, execute=True, approve_billable=True)
    assert calls == ["validate", *range(14)] and calls.count(4) == 1
    assert result["status"] == "incomplete_or_failed"
    assert sum(not check["passed"] for check in result["checks"]) == 1


def test_arbitrary_service_error_text_and_body_are_never_persisted(work, monkeypatch):
    sentinel = "SENTINEL_CREDENTIAL_MUST_NOT_BE_PERSISTED"
    class ServiceFailure(RuntimeError):
        body = {"credential": sentinel}
        status_code = sentinel
    calls, _, _ = install_client(work, monkeypatch, validate_error=ServiceFailure(sentinel))
    result = probe.capture(work.out, execute=True, approve_billable=True)
    assert calls == ["validate"] and result["status"] == "incomplete_or_failed"
    assert result["checks"][0]["status_code"] is None
    assert all(sentinel not in path.read_text(encoding="utf-8") for path in work.out.glob("*.json"))


def test_disabled_real_coordinator_refuses_capture(work, monkeypatch):
    monkeypatch.setattr(r0, "enabled", lambda *, root: False)
    monkeypatch.setattr(probe, "make_client", lambda *a: pytest.fail("Client while disabled"))
    with pytest.raises(ValueError, match="disabled"):
        probe.capture(work.out, execute=True, approve_billable=True)
    assert not (work.out / "capture-claim.json").exists()


def test_deadline_is_checked_after_coordinator_delay(work, monkeypatch):
    calls, _, _ = install_client(work, monkeypatch)
    class Expired:
        started = datetime(2030, 1, 1, tzinfo=UTC)
        deadline = started + timedelta(seconds=1200)
        def __init__(self, timeout_policy=None):
            assert timeout_policy is None
        def remaining(self):
            return 0
    monkeypatch.setattr(probe, "Budget", Expired)
    result = probe.capture(work.out, execute=True, approve_billable=True)
    assert not calls and result["status"] == "incomplete_or_failed"
    assert result["stop_error_type"] == "TimeoutError"


def test_prepare_refuses_any_existing_directory_and_wrong_example_count(work, monkeypatch):
    with pytest.raises(ValueError, match="fresh output"):
        probe.prepare(work.out, execute=True, approve_billable=True)
    monkeypatch.setattr(probe.grader_probe, "samples", lambda: ([], {}))
    with pytest.raises(ValueError, match="fourteen"):
        probe.prepare(work.root / "outputs/next", execute=True, approve_billable=True)


@pytest.mark.parametrize("policy,timeout", [(None, 90), ("q115-180s", 180)])
def test_transport_constructor_uses_project_scope_and_checks_cached_token_deadline(work, monkeypatch, policy, timeout):
    import azure.identity
    import httpx
    import openai
    from labs.round2 import scoped_host
    seen, admissions = {}, []
    monkeypatch.setattr(scoped_host, "ScopedCliCredential", lambda settings: SimpleNamespace(get_token=lambda *a, **k: None))
    def provider(credential, scope):
        seen["scope"] = scope
        return lambda: "fixture-token"
    monkeypatch.setattr(azure.identity, "get_bearer_token_provider", provider)
    monkeypatch.setattr(httpx, "Client", lambda **kwargs: SimpleNamespace(**kwargs))
    monkeypatch.setattr(openai, "OpenAI", lambda **kwargs: SimpleNamespace(**kwargs))
    monkeypatch.setattr(probe, "_admit", lambda budget, coordination: admissions.append(coordination) or timeout)
    client = probe.make_client(work.settings, probe.Budget(policy), work.root)
    assert client.base_url == probe.project_url(work.settings) and client.max_retries == 0
    assert client.timeout == client.http_client.timeout == timeout
    assert seen["scope"] == probe.SCOPE and client.http_client.follow_redirects is False
    assert client.api_key() == "fixture-token" and admissions == [work.root, work.root]
    request = SimpleNamespace(url=client.base_url + "fine_tuning/alpha/graders/validate", extensions={})
    client.http_client.event_hooks["request"][0](request)
    assert request.extensions["timeout"] == {part: timeout for part in ("connect", "read", "write", "pool")}
    with pytest.raises(ValueError, match="left the registered"):
        client.http_client.event_hooks["request"][0](SimpleNamespace(url="https://other.example.invalid/", extensions={}))
    def expired(*args):
        raise TimeoutError("expired before cached-token dispatch")
    monkeypatch.setattr(probe, "_admit", expired)
    with pytest.raises(TimeoutError):
        client.api_key()


def test_credential_provider_failure_is_sanitized_before_sdk_sees_it(work, monkeypatch):
    import azure.identity
    import httpx
    import openai
    from fsi_ft.clients import RequestNotSentError
    from labs.round2 import scoped_host
    sentinel = "SENTINEL_PROVIDER_CREDENTIAL_MUST_NOT_ESCAPE"
    monkeypatch.setattr(scoped_host, "ScopedCliCredential", lambda settings: object())
    def failing_provider():
        raise RuntimeError(sentinel)
    monkeypatch.setattr(azure.identity, "get_bearer_token_provider", lambda *a: failing_provider)
    monkeypatch.setattr(httpx, "Client", lambda **kwargs: SimpleNamespace(**kwargs))
    monkeypatch.setattr(openai, "OpenAI", lambda **kwargs: SimpleNamespace(**kwargs))
    monkeypatch.setattr(probe, "_admit", lambda *a: 90)
    client = probe.make_client(work.settings, probe.Budget(), work.root)
    with pytest.raises(RequestNotSentError) as caught:
        client.api_key()
    assert sentinel not in str(caught.value)
    assert "RuntimeError" in str(caught.value)


def test_explicit_none_preserves_original_default_registration_bytes(work):
    first = (work.out / "registration.json").read_bytes()
    other = work.root / "outputs/default-again"
    result = probe.prepare(other, timeout_policy=None, execute=True, approve_billable=True)
    assert result == work.reg
    assert (other / "registration.json").read_bytes() == first
    assert probe.registered_limits(result) == (90, 1200)


def test_q115_successor_changes_only_named_limits_and_preserves_original_registration(work, monkeypatch):
    old_path = work.out / "registration.json"
    old_bytes, original = old_path.read_bytes(), deepcopy(work.reg)
    successor = work.root / "outputs/q115-successor"
    reg = probe.prepare(successor, timeout_policy="q115-180s", execute=True, approve_billable=True)
    assert probe.registered_limits(reg) == (180, 1800)
    assert {key: value for key, value in reg.items()
            if key not in {"registration_sha256", "timeout_policy", "timeout_seconds", "max_duration_seconds"}} == {
        key: value for key, value in original.items()
        if key not in {"registration_sha256", "timeout_seconds", "max_duration_seconds"}}
    assert probe.verify(successor) == reg and old_path.read_bytes() == old_bytes
    work.out, work.reg = successor, reg
    calls, options, _ = install_client(work, monkeypatch)
    result = probe.capture(successor, execute=True, approve_billable=True)
    assert result["status"] == "passed" and calls == ["validate", *range(14)]
    assert len(options) == 15 and all(value == {"timeout": 180, "max_retries": 0} for value in options)
    assert datetime.fromisoformat(result["deadline"]) - datetime.fromisoformat(result["started_at"]) == timedelta(minutes=30)
    assert result["model_inference_calls"] == result["resource_mutations"] == 0
    assert old_path.read_bytes() == old_bytes
    with pytest.raises(ValueError, match="never be replayed"):
        probe.capture(successor, execute=True, approve_billable=True)
    assert len(calls) == 15


@pytest.mark.parametrize("policy", ["", "q115-360s", 180, False, {}, []])
def test_unknown_policy_cannot_prepare_or_claim(work, policy):
    out = work.root / "outputs/rejected-policy"
    with pytest.raises(ValueError, match="Unknown named"):
        probe.prepare(out, timeout_policy=policy, execute=True, approve_billable=True)
    assert not out.exists()


@pytest.mark.parametrize("change", [
    {"timeout_seconds": 180}, {"max_duration_seconds": 1800}, {"timeout_policy": None},
    {"timeout_policy": "q115-180s"}, {"timeout_policy": "q115-360s"},
    {"timeout_seconds": 90.0}, {"max_duration_seconds": 1200.0},
])
def test_default_registration_cannot_gain_unbound_or_malformed_timeout_policy(work, change):
    reg = deepcopy(work.reg)
    reg.update(change)
    reg["registration_sha256"] = r0.canonical_hash({key: value for key, value in reg.items() if key != "registration_sha256"})
    (work.out / "registration.json").write_text(json.dumps(reg), encoding="utf-8")
    with pytest.raises(ValueError, match="timeout"):
        probe.capture(work.out, execute=True, approve_billable=True)
    assert not (work.out / "capture-claim.json").exists()


@pytest.mark.parametrize("change", [
    {"timeout_seconds": 90}, {"timeout_seconds": 181}, {"max_duration_seconds": 1200},
    {"max_duration_seconds": 1801}, {"timeout_policy": None},
])
def test_named_registration_limits_are_strict_even_after_rehash(work, change):
    out = work.root / "outputs/named-policy"
    reg = probe.prepare(out, timeout_policy="q115-180s", execute=True, approve_billable=True)
    reg.update(change)
    reg["registration_sha256"] = r0.canonical_hash({key: value for key, value in reg.items() if key != "registration_sha256"})
    (out / "registration.json").write_text(json.dumps(reg), encoding="utf-8")
    with pytest.raises(ValueError, match="timeout"):
        probe.verify(out)


@pytest.mark.parametrize("policy,timeout,duration", [(None, 90, 1200), ("q115-180s", 180, 1800)])
def test_budget_admission_caps_every_request_at_named_policy_or_remaining_window(work, monkeypatch, policy, timeout, duration):
    budget = probe.Budget(policy)
    assert (budget.deadline - budget.started).total_seconds() == duration
    assert probe._admit(budget, work.root) == timeout
    monkeypatch.setattr(budget, "remaining", lambda: 37)
    assert probe._admit(budget, work.root) == 37
    monkeypatch.setattr(budget, "remaining", lambda: 0)
    with pytest.raises(TimeoutError, match="deadline expired"):
        probe._admit(budget, work.root)
