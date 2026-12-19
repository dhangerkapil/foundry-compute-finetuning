"""Independent offline ownership and cleanup checks for the T11 watchdog."""
from datetime import UTC, datetime, timedelta
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from labs.preview import programmed_watchdog as watchdog

ENDPOINT = "https://example.test/api/projects/mapped"
MODEL = "openai/gpt-oss-120b"
TERMINAL = "unload_requested_terminal_observed_billing_unverified"


def intent(**changes):
    return {"at": (datetime.now(UTC) - timedelta(minutes=20)).isoformat(),
            "endpoint_sha256": hashlib.sha256(ENDPOINT.encode()).hexdigest(),
            "model": MODEL, "resource_session_id": "model_owned",
            "user_metadata": {"name": "fsi-day3-smoke-test", "run_nonce": "owned", "owner_task": "T11"},
            **changes}


def settings():
    return SimpleNamespace(project_endpoint=ENDPOINT, azure_config_dir="", tenant_id="mapped-test")


def response(status, body):
    return SimpleNamespace(status_code=status, content=b"json", json=lambda: body)


class Wire:
    def __init__(self, responses, post_status=200):
        self.responses = iter(responses)
        self.calls = []
        self.post_status = post_status

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    def get(self, url, **kwargs):
        self.calls.append(("GET", url, kwargs))
        return next(self.responses)

    def post(self, url, **kwargs):
        self.calls.append(("POST", url, kwargs))
        return response(self.post_status, {})


def fake_wire(monkeypatch, wire):
    import azure.identity
    import httpx
    closed = []
    def credential(**kwargs):
        assert kwargs["tenant_id"] == "mapped-test"
        return SimpleNamespace(get_token=lambda scope: SimpleNamespace(token="fake"), close=lambda: closed.append(True))
    monkeypatch.setattr(azure.identity, "AzureCliCredential", credential)
    monkeypatch.setattr(httpx, "Client", lambda **_: wire)
    monkeypatch.setattr(watchdog.time, "sleep", lambda _: None)
    return closed


@pytest.mark.parametrize("raw,expected", [("abc", "model_abc"), ("model_abc", "model_abc"), ("session_abc", "session_abc")])
def test_owned_id_normalizes_only_the_recorded_session(raw, expected):
    assert watchdog.owned_id(intent(resource_session_id=raw), ENDPOINT + "/") == expected


def test_owned_id_accepts_the_route_a_model():
    assert watchdog.owned_id(intent(model="Qwen/Qwen3.8-27B", resource_session_id="session_q"), ENDPOINT) == "session_q"


@pytest.mark.parametrize("changes", [{"endpoint_sha256": "foreign"}, {"model": "another/model"},
                                      {"user_metadata": {}}, {"resource_session_id": "../foreign"}])
def test_owned_id_rejects_unbound_or_malformed_identity(changes):
    with pytest.raises(ValueError):
        watchdog.owned_id(intent(**changes), ENDPOINT)


def test_missing_accepted_id_performs_no_network(monkeypatch):
    import azure.identity
    monkeypatch.setattr(azure.identity, "AzureCliCredential", lambda **_: pytest.fail("created credential without ID"))
    result = watchdog.inspect_and_unload(settings(), intent(resource_session_id=None))
    assert result == {"status": "no_recorded_id_requires_create_reconciliation", "mutations": 0}


@pytest.mark.parametrize("body", [{}, {"model_data": {"base_model": "foreign/model"}},
                                  {"base_model": MODEL, "user_metadata": {"run_nonce": "foreign"}}])
def test_remote_model_or_metadata_mismatch_cannot_unload(monkeypatch, body):
    wire = Wire([response(200, body)])
    closed = fake_wire(monkeypatch, wire)
    with pytest.raises(ValueError):
        watchdog.inspect_and_unload(settings(), intent())
    assert [method for method, _, _ in wire.calls] == ["GET"]
    assert closed == [True]


def test_unload_is_one_owned_post_then_independent_terminal_read(monkeypatch):
    current = intent()
    body = {"status": "running", "model_data": {"base_model": MODEL}, "user_metadata": current["user_metadata"]}
    wire = Wire([response(200, body), response(200, {"status": "succeeded"})])
    closed = fake_wire(monkeypatch, wire)
    result = watchdog.inspect_and_unload(settings(), current)
    target = ENDPOINT + "/fine_tuning_sessions/model_owned"
    assert [(method, url) for method, url, _ in wire.calls] == [("GET", target), ("POST", target + "/complete"), ("GET", target)]
    assert all(kwargs["params"] == {"api-version": "v1"} for _, _, kwargs in wire.calls)
    assert result["status"] == TERMINAL and result["mutations"] == 1
    assert result["ownership_basis"] == "exact remote model and metadata"
    assert closed == [True]


def test_forbidden_inspection_never_posts(monkeypatch):
    wire = Wire([response(403, {"error": "forbidden"})])
    fake_wire(monkeypatch, wire)
    result = watchdog.inspect_and_unload(settings(), intent())
    assert result["mutations"] == 0
    assert result["status"] == "inspection_failed_release_unverified"
    assert len(wire.calls) == 1


def test_failed_unload_and_nonterminal_reads_do_not_claim_release(monkeypatch):
    wire = Wire([response(200, {"base_model": MODEL}), *[response(200, {"status": "running"}) for _ in range(6)]], post_status=500)
    fake_wire(monkeypatch, wire)
    result = watchdog.inspect_and_unload(settings(), intent())
    assert result["status"] == "unload_requested_release_unverified"
    assert len([c for c in wire.calls if c[0] == "POST"]) == 1
    assert len(result["observations"]) == 8


@pytest.mark.parametrize("failures", [1, 6])
def test_watchdog_stops_dispatch_before_cleanup_and_bounds_retry(monkeypatch, tmp_path, failures):
    from fsi_ft.config import Settings
    output, state_path = tmp_path / "run", tmp_path / "watchdog.json"
    output.mkdir()
    (output / "lifecycle.json").write_text(json.dumps(intent()), encoding="utf-8")
    monkeypatch.setattr(Settings, "load", lambda *_: settings())
    monkeypatch.setattr(watchdog, "enabled", lambda: None)
    monkeypatch.setattr(watchdog.time, "sleep", lambda _: None)
    monkeypatch.setattr(watchdog.time, "monotonic", lambda: 0)
    monkeypatch.setattr("sys.argv", ["watchdog", "--output", str(output), "--state", str(state_path), "--check-now"])
    def save(path, value, *_):
        Path(path).write_text(json.dumps(value), encoding="utf-8")
    monkeypatch.setattr(watchdog, "save", save)
    attempts = []
    def inspect(*_):
        assert Path(str(output) + ".stop").is_file()
        attempts.append(True)
        if len(attempts) <= failures:
            raise TimeoutError("transient inspection failure")
        return {"status": TERMINAL, "mutations": 1}
    monkeypatch.setattr(watchdog, "inspect_and_unload", inspect)
    watchdog.main()
    state = json.loads(state_path.read_text())
    receipt = json.loads(state_path.with_name("watchdog-cleanup.json").read_text())
    assert len(attempts) == min(failures + 1, 6)
    assert state["status"] == "finished"
    assert receipt["status"] == (TERMINAL if failures < 6 else "cleanup_error_release_unverified")
    assert receipt["cleanup_attempt"] == len(attempts)
