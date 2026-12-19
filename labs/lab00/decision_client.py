"""Microsoft-Decision-1.1 classification adapter for ``run_evaluation(chat_fn=...)``.

API source, checked 2026-12-10:
https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision

This comparator has a choice API, not a chat API. Raw requests and responses are
retained in a separate JSONL receipt; the harness records predictions and known
token fields. Missing usage remains None and therefore cannot become a measured
zero-token cost. Gold answers never enter this adapter.
"""

from __future__ import annotations

from datetime import UTC, datetime
import hashlib
import json
import math
from pathlib import Path
import threading
import time
from typing import Any, Callable, Sequence
from urllib.parse import urlsplit

from azure.identity import get_bearer_token_provider
import httpx

from fsi_ft.config import get_credential


TOKEN_SCOPE = "https://cognitiveservices.azure.com/.default"
API_PATH = "/providers/microsoft/v1/systemone"


class _TenantCredential:
    def __init__(self, credential: Any, tenant_id: str):
        self.credential, self.tenant_id = credential, tenant_id

    def get_token(self, *scopes: str, **kwargs: Any) -> Any:
        return self.credential.get_token(*scopes, **{**kwargs, "tenant_id": self.tenant_id})


def _token_usage(response: dict) -> dict[str, int | None]:
    """Normalize only explicitly reported fields; do not assume output is zero."""
    usage = response.get("usage")
    if not isinstance(usage, dict):
        usage = {}
    result: dict[str, int | None] = {}
    for target, alternatives in {
        "prompt_tokens": ("prompt_tokens", "input_tokens"),
        "completion_tokens": ("completion_tokens", "output_tokens"),
        "total_tokens": ("total_tokens",),
    }.items():
        present = [usage[k] for k in alternatives if k in usage]
        if any(type(value) is not int or value < 0 for value in present):
            raise ValueError("Decision usage contains a non-integer or negative token count")
        if len(set(present)) > 1:
            raise ValueError("Decision usage aliases disagree")
        result[target] = present[0] if present else None
    # A total may be derived only when both counts were explicitly measured.
    if result["prompt_tokens"] is not None and result["completion_tokens"] is not None:
        measured_sum = result["prompt_tokens"] + result["completion_tokens"]
        if result["total_tokens"] is not None and result["total_tokens"] != measured_sum:
            raise ValueError("Decision token total disagrees with input and output counts")
        result["total_tokens"] = measured_sum
    return result


class DecisionChat:
    """Reusable, thread-safe callable with credential and HTTP transport injection.

    Usage::

        with DecisionChat(settings, labels, raw_output_path="outputs/lab00/decision.jsonl") as decision:
            run = run_evaluation(settings, deployment, records, prompt,
                                 labels=labels, chat_fn=decision,
                                 model_id="Microsoft-Decision-1.1", model_version="1",
                                 dataset_type="benchmark")

    The raw receipt stores the choice probabilities, usage object, and every
    response body, including retry errors. It contains no bearer token or URL.
    Choose a fresh receipt path per experiment, or retain the existing JSONL as
    an append-only paid-operation history.
    """

    def __init__(self, settings: Any, labels: Sequence[str], *,
                 raw_output_path: str | Path,
                 credential: Any = None,
                 transport: httpx.BaseTransport | None = None,
                 token_provider: Callable[[], str] | None = None,
                 sleep: Callable[[float], None] = time.sleep):
        self.settings = settings
        self.labels = tuple(labels)
        if (not self.labels or any(not isinstance(x, str) or not x for x in self.labels)
                or len(set(self.labels)) != len(self.labels)):
            raise ValueError("Decision labels must be unique, nonempty strings")
        endpoint = urlsplit(settings.project_endpoint)
        if (endpoint.scheme != "https" or not endpoint.hostname or endpoint.username
                or endpoint.password or endpoint.query or endpoint.fragment):
            raise ValueError("Decision requires a configured HTTPS project endpoint")
        # The project endpoint includes /api/projects/<name>. The documented
        # provider route is at the same resource origin, outside that project path.
        self.url = f"https://{endpoint.netloc}{API_PATH}"
        self._token = token_provider or get_bearer_token_provider(
            _TenantCredential(credential or get_credential(settings), settings.tenant_id), TOKEN_SCOPE)
        self._client = httpx.Client(transport=transport, follow_redirects=False)
        self.raw_output_path = Path(raw_output_path)
        self.raw_output_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._sleep = sleep

    def _record(self, body: dict, response: httpx.Response | None, payload: Any,
                *, started: float, attempt: int, error: str | None = None) -> None:
        receipt = {
            "recorded_at": datetime.now(UTC).isoformat(), "api_path": API_PATH,
            "request_sha256": hashlib.sha256(json.dumps(body, sort_keys=True,
                                                           ensure_ascii=False).encode()).hexdigest(),
            "request": body, "attempt": attempt,
            "latency_seconds": time.perf_counter() - started,
            "status_code": response.status_code if response is not None else None,
            "request_id": (response.headers.get("x-request-id") or response.headers.get("apim-request-id"))
                          if response is not None else None,
            "response": payload, "error": error,
        }
        with self._lock, self.raw_output_path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(receipt, ensure_ascii=False, allow_nan=False) + "\n")

    def __call__(self, settings: Any, deployment: str, messages: list[dict], *,
                 timeout: float = 60, max_retries: int = 3, **options: Any) -> dict:
        if settings != self.settings:
            raise ValueError("Decision client belongs to a different configured environment")
        if (not isinstance(deployment, str) or not deployment.strip() or
                type(max_retries) is not int or not 0 <= max_retries <= 8 or
                not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or timeout <= 0):
            raise ValueError("Deployment, timeout and bounded retry count are required")
        if options:
            raise ValueError("Decision choice API does not accept chat inference options")
        if (len(messages) != 2 or messages[0].get("role") != "system" or
                messages[1].get("role") != "user" or
                any(not isinstance(m.get("content"), str) for m in messages)):
            raise ValueError("Decision expects the frozen system prompt and one user input")
        body = {
            "model": deployment, "state": messages[1]["content"],
            "questions": {"intent": {
                "type": "choice", "instructions": messages[0]["content"],
                "criteria": {label: label.replace("_", " ") for label in self.labels},
            }},
        }
        started = time.perf_counter()
        for attempt in range(max_retries + 1):
            try:
                response = self._client.post(
                    self.url, json=body, timeout=timeout,
                    headers={"Authorization": "Bearer " + self._token()},
                )
            except httpx.TransportError as exc:
                self._record(body, None, None, started=started, attempt=attempt + 1,
                             error=type(exc).__name__)
                if attempt == max_retries:
                    raise
                self._sleep(min(2 ** attempt, 10))
                continue
            try:
                payload = response.json()
            except ValueError:
                payload = {"unparsed_body": response.text}
            self._record(body, response, payload, started=started, attempt=attempt + 1)
            if response.status_code in {408, 409, 429, 500, 502, 503, 504} and attempt < max_retries:
                try:
                    delay = float(response.headers.get("retry-after", 2 ** attempt))
                except ValueError:
                    delay = 2 ** attempt
                self._sleep(min(max(delay, 0), 60) if math.isfinite(delay) else 10)
                continue
            response.raise_for_status()
            if not isinstance(payload, dict):
                raise ValueError("Decision response must be a JSON object; raw response retained")
            # The live test subscription returns answers.intent.choice. Retain the previously
            # documented choices shape for compatibility with older responses.
            choices = payload.get("answers", payload.get("choices"))
            intent = choices.get("intent") if isinstance(choices, dict) else None
            output = intent.get("choice") if isinstance(intent, dict) else None
            if not isinstance(output, str):
                raise ValueError("Decision response omitted answers.intent.choice; raw response retained")
            return {
                "output": output, "latency_seconds": time.perf_counter() - started,
                **_token_usage(payload),
                "request_id": response.headers.get("x-request-id") or response.headers.get("apim-request-id"),
                "raw_response": payload,
                "usage_status": "reported" if isinstance(payload.get("usage"), dict) else "unavailable",
            }
        raise AssertionError("Unreachable retry loop")

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "DecisionChat":
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()
