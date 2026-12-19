import base64
import json
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from azure.core.credentials import AccessToken
from openai.types.chat import ChatCompletion

from fsi_ft import clients, config
from fsi_ft.config import Settings


ENV_VALUES = {
    "FOUNDRY_PROJECT_ENDPOINT": "https://sample.services.ai.azure.com/api/projects/project",
    "AZURE_OPENAI_ENDPOINT": "https://sample.openai.azure.com",
    "AZURE_SUBSCRIPTION_ID": "test-subscription",
    "AZURE_TENANT_ID": "test-tenant",
    "AZURE_RESOURCE_GROUP": "test-resource-group",
    "FOUNDRY_ACCOUNT_NAME": "sample",
    "FOUNDRY_PROJECT_NAME": "project",
    "AZURE_LOCATION": "test-region",
}


@pytest.fixture
def env_file(tmp_path, monkeypatch):
    for name in (*ENV_VALUES, "FRONTIER_DEPLOYMENT", "AZURE_CONFIG_DIR", "FOUNDRY_API_VERSION", "ARM_API_VERSION"):
        monkeypatch.delenv(name, raising=False)
    path = tmp_path / ".env"
    path.write_text("\n".join(f"{key}={value}" for key, value in ENV_VALUES.items()), encoding="utf-8")
    return path


@pytest.fixture
def settings(env_file):
    return Settings.load(env_file)


def test_settings_loads_local_file_and_process_environment_wins(env_file, monkeypatch):
    monkeypatch.setenv("AZURE_LOCATION", "explicit-region")
    monkeypatch.setenv("AZURE_OPENAI_API_KEY", "ignored-key")
    settings = Settings.load(env_file)
    assert settings.location == "explicit-region"
    assert settings.tenant_id == "test-tenant"
    assert not hasattr(settings, "api_key")
    assert settings.account_resource_id.endswith("/accounts/sample")


@pytest.mark.parametrize("value", ["", "   ", "<fill-me>"])
def test_settings_rejects_unfilled_required_values(env_file, monkeypatch, value):
    monkeypatch.setenv("AZURE_RESOURCE_GROUP", value)
    with pytest.raises(ValueError, match="AZURE_RESOURCE_GROUP"):
        Settings.load(env_file)


@pytest.mark.parametrize("url", [
    "http://sample.openai.azure.com",
    "https://user:pass@sample.openai.azure.com",
    "https://:pass@sample.openai.azure.com",
    "https://sample.openai.azure.com?secret=value",
    "https://sample.openai.azure.com#fragment",
    "not-a-url",
])
def test_settings_rejects_unsafe_endpoint_shapes(env_file, monkeypatch, url):
    monkeypatch.setenv("AZURE_OPENAI_ENDPOINT", url)
    with pytest.raises(ValueError, match="HTTPS"):
        Settings.load(env_file)


def test_settings_rejects_unimplemented_data_api_version(env_file, monkeypatch):
    monkeypatch.setenv("FOUNDRY_API_VERSION", "invalid-version")
    with pytest.raises(ValueError, match="v1"):
        Settings.load(env_file)


def test_credential_receives_tenant_and_honours_config_dir(env_file, monkeypatch, tmp_path):
    profile = str(tmp_path / "isolated-azure")
    monkeypatch.setenv("AZURE_CONFIG_DIR", profile)
    settings = Settings.load(env_file)
    constructor = Mock(return_value=object())
    monkeypatch.setattr(config, "DefaultAzureCredential", constructor)
    result = config.get_credential(settings)
    assert result is constructor.return_value
    assert "tenant_id" not in constructor.call_args.kwargs
    assert config.os.environ["AZURE_TENANT_ID"] == "test-tenant"
    assert constructor.call_args.kwargs["exclude_interactive_browser_credential"]
    assert config.os.environ["AZURE_CONFIG_DIR"] == profile


def test_credential_constructor_matches_installed_sdk_without_authentication(settings):
    # Construction is local. This catches unsupported kwargs hidden by mocks;
    # deliberately never request a token or access any service in this test.
    credential = config.get_credential(settings)
    assert isinstance(credential, config.DefaultAzureCredential)
    credential.close()


def _token(tenant):
    claims = base64.urlsafe_b64encode(json.dumps({"tid": tenant}).encode()).decode().rstrip("=")
    return f"header.{claims}.signature"


def test_openai_client_uses_refreshing_token_callable_and_bounded_retries(settings, monkeypatch):
    provider = Mock(return_value=_token("test-tenant"))
    factory = Mock(return_value=provider)
    constructor = Mock(return_value=object())
    monkeypatch.setattr(clients, "get_bearer_token_provider", factory)
    monkeypatch.setattr(clients, "OpenAI", constructor)
    credential = object()
    result = clients.make_client(settings, credential=credential, timeout=9, max_retries=2)
    assert result is constructor.return_value
    factory.assert_called_once()
    assert factory.call_args.args[1:] == (clients.TOKEN_SCOPE,)
    assert factory.call_args.kwargs == {}
    kwargs = constructor.call_args.kwargs
    assert kwargs["base_url"] == "https://sample.openai.azure.com/openai/v1/"
    assert kwargs["timeout"] == 9
    assert kwargs["max_retries"] == 2
    assert callable(kwargs["api_key"])
    assert kwargs["api_key"]() == _token("test-tenant")


def test_real_sdk_token_provider_binds_tenant_and_caches_without_network(settings, monkeypatch):
    class FakeCredential:
        def __init__(self):
            self.requests = []

        def get_token(self, *scopes, **kwargs):
            self.requests.append((scopes, kwargs))
            return AccessToken(_token(settings.tenant_id), int(time.time()) + 3600)

    # Only replace OpenAI construction. The installed Azure SDK builds the
    # bearer provider and executes its cache/refresh policy against our fake.
    constructor = Mock(return_value=object())
    monkeypatch.setattr(clients, "OpenAI", constructor)
    credential = FakeCredential()
    clients.make_client(settings, credential=credential)
    callback = constructor.call_args.kwargs["api_key"]
    assert callback() == _token(settings.tenant_id)
    assert callback() == _token(settings.tenant_id)
    assert len(credential.requests) == 1
    scopes, options = credential.requests[0]
    assert scopes == (clients.TOKEN_SCOPE,)
    assert options["tenant_id"] == settings.tenant_id


def test_real_sdk_provider_still_rejects_wrong_tenant_without_network(settings, monkeypatch):
    credential = SimpleNamespace(get_token=Mock(return_value=AccessToken(
        _token("different-tenant"), int(time.time()) + 3600)))
    constructor = Mock(return_value=object())
    monkeypatch.setattr(clients, "OpenAI", constructor)
    clients.make_client(settings, credential=credential)
    with pytest.raises(ValueError, match="tenant"):
        constructor.call_args.kwargs["api_key"]()


def test_wrong_tenant_token_is_rejected_before_request(settings, monkeypatch):
    monkeypatch.setattr(clients, "get_bearer_token_provider", lambda *_, **_kwargs: lambda: _token("different-tenant"))
    constructor = Mock(return_value=object())
    monkeypatch.setattr(clients, "OpenAI", constructor)
    clients.make_client(settings, credential=object())
    with pytest.raises(ValueError, match="tenant"):
        constructor.call_args.kwargs["api_key"]()


@pytest.mark.parametrize("kwargs", [{"timeout": 0}, {"timeout": -1}, {"max_retries": -1}])
def test_client_rejects_invalid_retry_controls(settings, kwargs):
    with pytest.raises(ValueError):
        clients.make_client(settings, credential=object(), **kwargs)


def _response(*, usage=True, choices=True):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="LABEL"))] if choices else [],
        usage=SimpleNamespace(prompt_tokens=8, completion_tokens=2, total_tokens=10) if usage else None,
        _request_id="request-fixture",
    )


def _client(response):
    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=Mock(return_value=response))), close=Mock())


def test_chat_captures_usage_and_preserves_caller_owned_client(settings):
    client = _client(_response())
    messages = [{"role": "user", "content": "Classify this"}]
    result = clients.chat(settings, "deployment", messages, client=client, max_completion_tokens=8)
    assert result.output == "LABEL"
    assert result.prompt_tokens == 8 and result.completion_tokens == 2 and result.total_tokens == 10
    assert result.latency_seconds >= 0
    assert result.request_id == "request-fixture"
    assert result.to_dict()["output"] == "LABEL"
    client.chat.completions.create.assert_called_once_with(model="deployment", messages=messages, max_completion_tokens=8)
    client.close.assert_not_called()


@pytest.mark.parametrize("finish_reason", ["stop", "length", "content_filter"])
def test_chat_caches_allowlisted_diagnostics_for_empty_answer(settings, finish_reason):
    # Use the real SDK response parser, including vendor fields exposed as
    # extras, without making a service call. A reasoning-only response remains
    # an empty final answer even if its reasoning contains a valid label.
    response = ChatCompletion.model_validate({
        "id": "completion-fixture", "created": 0, "object": "chat.completion",
        "model": "PRIVATE_SENTINEL", "system_fingerprint": "PRIVATE_SENTINEL",
        "headers": {"authorization": "PRIVATE_SENTINEL"},
        "endpoint": "PRIVATE_SENTINEL",
        "choices": [{
            "index": 0, "finish_reason": finish_reason,
            "private_route": "PRIVATE_SENTINEL",
            "message": {"role": "assistant", "content": None,
                        "reasoning_content": "Fixture explanation: choose LABEL",
                        "reasoning": "Fixture alternate reasoning field", "refusal": None,
                        "internal_metadata": "PRIVATE_SENTINEL"},
        }],
        "usage": {
            "prompt_tokens": 80, "completion_tokens": 37, "total_tokens": 117,
            "private_usage": "PRIVATE_SENTINEL",
            "prompt_tokens_details": {"cached_tokens": 10, "audio_tokens": 0,
                                      "private_metadata": "PRIVATE_SENTINEL"},
            "completion_tokens_details": {
                "reasoning_tokens": 37, "audio_tokens": 0,
                "accepted_prediction_tokens": 0, "rejected_prediction_tokens": 0,
                "private_metadata": "PRIVATE_SENTINEL",
            },
        },
    })
    result = clients.chat(settings, "deployment", [{"role": "user", "content": "Classify"}],
                          client=_client(response))
    assert result.output == ""
    assert result.completion_tokens == 37
    assert result.response_diagnostics == {
        "choice_index": 0, "finish_reason": finish_reason,
        "message": {"reasoning_content": "Fixture explanation: choose LABEL",
                    "reasoning": "Fixture alternate reasoning field", "refusal": None},
        "usage_details": {
            "prompt_tokens_details": {"cached_tokens": 10, "audio_tokens": 0},
            "completion_tokens_details": {"reasoning_tokens": 37, "audio_tokens": 0,
                                          "accepted_prediction_tokens": 0, "rejected_prediction_tokens": 0},
        },
    }
    cached = json.dumps(result.to_dict())
    assert "PRIVATE_SENTINEL" not in cached
    assert clients.ChatResult(**json.loads(cached)) == result


def test_chat_diagnostics_ignore_unknown_shapes_and_keep_refusal(settings):
    response = _response()
    response.choices[0].finish_reason = "content_filter"
    response.choices[0].message.refusal = "Fixture refusal"
    response.choices[0].message.reasoning = {"private_metadata": "PRIVATE_SENTINEL"}
    response.usage.completion_tokens_details = {
        "reasoning_tokens": -1, "audio_tokens": True,
        "accepted_prediction_tokens": "PRIVATE_SENTINEL", "rejected_prediction_tokens": 2,
    }
    result = clients.chat(settings, "deployment", [{"role": "user", "content": "Classify"}],
                          client=_client(response))
    assert result.response_diagnostics == {
        "finish_reason": "content_filter", "message": {"refusal": "Fixture refusal"},
        "usage_details": {"completion_tokens_details": {"rejected_prediction_tokens": 2}},
    }


def test_legacy_chat_cache_round_trip_has_no_invented_diagnostics(tmp_path):
    legacy = {"output": "", "latency_seconds": 0.5, "prompt_tokens": 80,
              "completion_tokens": 37, "total_tokens": 117, "request_id": "request-fixture"}
    cached = tmp_path / "legacy.json"
    original = json.dumps(legacy, indent=2).encode()
    cached.write_bytes(original)
    result = clients.ChatResult(**json.loads(cached.read_text(encoding="utf-8")))
    assert result.response_diagnostics is None
    assert result.to_dict() == legacy
    assert cached.read_bytes() == original


def test_response_diagnostics_do_not_change_frozen_rows_or_scores(settings):
    from fsi_ft.evaluate import run_evaluation

    legacy = {"output": "", "latency_seconds": 0.5, "prompt_tokens": 80,
              "completion_tokens": 37, "total_tokens": 117, "request_id": "request-fixture"}
    records = [{"id": "1", "input": "Classify this", "gold": "LABEL"}]

    def evaluate(result):
        value = run_evaluation(settings, "deployment", records, "Return LABEL", model_id="fixture",
                               model_version="1", labels=["LABEL"], chat_fn=lambda *_args, **_kwargs: result)
        value.pop("created_at")
        return value

    before = evaluate(clients.ChatResult(**legacy))
    after = evaluate(clients.ChatResult(**legacy, response_diagnostics={
        "finish_reason": "stop", "message": {"reasoning_content": "LABEL"},
        "usage_details": {"completion_tokens_details": {"reasoning_tokens": 37}},
    }))
    assert after == before
    assert after["metrics"]["accuracy"] == 0
    assert after["metrics"]["invalid_label_rate"] == 1
    assert after["rows"][0]["prediction"] == ""
    assert "response_diagnostics" not in after["rows"][0]


@pytest.mark.parametrize("response", [_response(usage=False), _response(choices=False)])
def test_chat_rejects_unscorable_responses_and_closes_owned_clients(settings, monkeypatch, response):
    client = _client(response)
    monkeypatch.setattr(clients, "make_client", lambda *_args, **_kwargs: client)
    with pytest.raises(ValueError):
        clients.chat(settings, "deployment", [{"role": "user", "content": "question"}])
    client.close.assert_called_once()


def test_chat_closes_owned_client_on_request_error(settings, monkeypatch):
    client = _client(_response())
    client.chat.completions.create.side_effect = RuntimeError("fixture request failed")
    monkeypatch.setattr(clients, "make_client", lambda *_args, **_kwargs: client)
    with pytest.raises(RuntimeError, match="fixture"):
        clients.chat(settings, "deployment", [{"role": "user", "content": "question"}])
    client.close.assert_called_once()


def test_sft_cli_checks_split_paths_before_upload(settings, monkeypatch, tmp_path):
    from fsi_ft import jobs
    from fsi_ft.__main__ import main
    from fsi_ft.data import sft_record, write_jsonl

    train, validation = tmp_path / "train.jsonl", tmp_path / "validation.jsonl"
    write_jsonl(train, [sft_record("Training input", "A")])
    write_jsonl(validation, [sft_record("Held-out input", "B")])
    monkeypatch.setattr(Settings, "load", lambda _path: settings)
    upload = Mock(side_effect=lambda _settings, path, **_kwargs: {"id": Path(path).stem + "-file"})
    submit = Mock(return_value={"id": "fixture-job"})
    monkeypatch.setattr(jobs, "upload_file", upload)
    monkeypatch.setattr(jobs, "submit_sft", submit)
    assert main(["sft", "submit", "--training-file", str(train), "--validation-file", str(validation),
                 "--execute", "--approve-billable"]) == 0
    assert upload.call_count == 2
    assert submit.call_args.kwargs["validation_file"] == "validation-file"


def test_sft_cli_rejects_leakage_before_any_upload(settings, monkeypatch, tmp_path):
    from fsi_ft import jobs
    from fsi_ft.__main__ import main
    from fsi_ft.data import sft_record, write_jsonl

    train, validation = tmp_path / "train.jsonl", tmp_path / "validation.jsonl"
    write_jsonl(train, [sft_record("Same input", "A")])
    write_jsonl(validation, [sft_record("Same input", "B")])
    monkeypatch.setattr(Settings, "load", lambda _path: settings)
    upload = Mock()
    monkeypatch.setattr(jobs, "upload_file", upload)
    assert main(["sft", "submit", "--training-file", str(train), "--validation-file", str(validation),
                 "--execute", "--approve-billable"]) == 2
    upload.assert_not_called()
