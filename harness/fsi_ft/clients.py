"""OpenAI v1 chat client with Entra tokens, SDK retries and bounded timeouts."""

from __future__ import annotations

import base64
import json
import time
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import Any

from azure.identity import get_bearer_token_provider
from openai import OpenAI

from .config import Settings, get_credential

TOKEN_SCOPE = "https://cognitiveservices.azure.com/.default"


class RequestNotSentError(ValueError):
    """Authentication failed before the SDK could send an HTTP request."""


class _TenantBoundCredential:
    """Bind token requests while preserving the SDK provider's token cache.

    get_bearer_token_provider accepts a credential and scopes, not credential
    options. Forward tenant_id through the TokenCredential interface instead.
    """

    def __init__(self, credential: Any, tenant_id: str):
        self._credential = credential
        self._tenant_id = tenant_id

    def get_token(self, *scopes: str, **kwargs: Any) -> Any:
        # The configured project tenant wins over any policy-supplied option.
        return self._credential.get_token(*scopes, **{**kwargs, "tenant_id": self._tenant_id})


def make_client(settings: Settings, *, timeout: float = 60, max_retries: int = 3,
                credential: Any = None) -> OpenAI:
    if timeout <= 0 or max_retries < 0:
        raise ValueError("timeout must be positive; max_retries must be nonnegative")
    credential = credential or get_credential(settings)
    provider = get_bearer_token_provider(_TenantBoundCredential(credential, settings.tenant_id), TOKEN_SCOPE)

    def token() -> str:
        try:
            value = provider()
        except Exception as exc:
            # This callback runs before OpenAI sends the request. Give mutation
            # journals an explicit safe-to-retry signal, without storing tokens
            # or arbitrary credential-provider error text.
            raise RequestNotSentError(
                f"Entra authentication failed before sending the request ({type(exc).__name__})"
            ) from exc
        if not isinstance(value, str) or not value:
            raise RequestNotSentError("Entra credential returned an invalid token before sending the request")
        # Catch a cached login for the wrong tenant before sending a request.
        try:
            payload = value.split(".")[1]
            claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        except (IndexError, ValueError, UnicodeDecodeError):
            claims = {}
        if not isinstance(claims, dict):
            raise RequestNotSentError("Cached credential has malformed claims before sending the request")
        tenant = claims.get("tid")
        if tenant is not None:
            if not isinstance(tenant, str) or not tenant:
                raise RequestNotSentError("Cached credential has a malformed tenant claim before sending the request")
            if tenant.lower() != settings.tenant_id.lower():
                raise RequestNotSentError("Cached credential tenant differs from AZURE_TENANT_ID")
        return value

    endpoint = settings.openai_endpoint.rstrip("/")
    if not endpoint.endswith("/openai/v1"):
        endpoint += "/openai/v1"
    return OpenAI(base_url=endpoint + "/", api_key=token,
                  timeout=timeout, max_retries=max_retries)


@dataclass(frozen=True)
class ChatResult:
    output: str
    latency_seconds: float
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    request_id: str | None = None
    response_diagnostics: dict[str, Any] | None = None

    def to_dict(self) -> dict:
        value = asdict(self)
        # Preserve the shape of legacy cache entries. Reading a cache never
        # manufactures diagnostics that the original request did not retain.
        if self.response_diagnostics is None:
            value.pop("response_diagnostics")
        return value


def _response_diagnostics(choice: Any, usage: Any) -> dict[str, Any]:
    """Retain only response fields useful for investigating missing answers.

    These fields stay in the local chat cache, outside frozen evaluation rows.
    Exposed reasoning/refusal text has the same sensitivity as the final output.
    Never serialize a whole SDK response: extra fields may contain private
    routing metadata, and request objects may contain authentication headers.
    """
    missing = object()

    def get(value: Any, key: str) -> Any:
        return value.get(key, missing) if isinstance(value, Mapping) else getattr(value, key, missing)

    diagnostics: dict[str, Any] = {}
    finish = get(choice, "finish_reason")
    if finish is None or isinstance(finish, str):
        diagnostics["finish_reason"] = finish
    index = get(choice, "index")
    if type(index) is int:
        diagnostics["choice_index"] = index
    message = get(choice, "message")
    text_fields = {}
    for name in ("reasoning_content", "reasoning", "refusal"):
        value = get(message, name)
        if value is None or isinstance(value, str):
            text_fields[name] = value
    if text_fields:
        diagnostics["message"] = text_fields
    usage_details = {}
    for group, fields in (
        ("prompt_tokens_details", ("cached_tokens", "audio_tokens")),
        ("completion_tokens_details", (
            "reasoning_tokens", "audio_tokens", "accepted_prediction_tokens", "rejected_prediction_tokens",
        )),
    ):
        details = get(usage, group)
        counts = {}
        for name in fields:
            value = get(details, name)
            if type(value) is int and value >= 0:
                counts[name] = value
        if counts:
            usage_details[group] = counts
    if usage_details:
        diagnostics["usage_details"] = usage_details
    return diagnostics


def chat(settings: Settings, deployment: str, messages: list[dict], *,
         timeout: float = 60, max_retries: int = 3, client: Any = None,
         **kwargs: Any) -> ChatResult:
    """Call one deployment. Latency includes retries. Errors propagate to the caller.

    The OpenAI SDK retries connection errors, 408, 409, 429 and 5xx. The timeout is
    per attempt; max_retries bounds attempts. No automatic temperature is supplied
    because models differ in supported sampling parameters.
    """
    if not deployment or not messages:
        raise ValueError("deployment and messages are required")
    owned = client is None
    client = client or make_client(settings, timeout=timeout, max_retries=max_retries)
    start = time.perf_counter()
    try:
        response = client.chat.completions.create(model=deployment, messages=messages, **kwargs)
        elapsed = time.perf_counter() - start
        if not response.choices:
            raise ValueError("Completion has no choices")
        usage = response.usage
        if usage is None:
            raise ValueError("Completion omitted usage; cost cannot be recorded")
        return ChatResult(
            output=response.choices[0].message.content or "",
            latency_seconds=elapsed,
            prompt_tokens=usage.prompt_tokens,
            completion_tokens=usage.completion_tokens,
            total_tokens=usage.total_tokens,
            request_id=getattr(response, "_request_id", None),
            response_diagnostics=_response_diagnostics(response.choices[0], usage),
        )
    finally:
        if owned:
            client.close()
