"""Azure AI Content Safety checks for Managed Compute traffic.

Managed Compute deployments have no built-in content filter, so the harness
calls Content Safety itself on model inputs and outputs (docs/PLAN.md V2.6).
It uses the Foundry account endpoint with a Microsoft Entra token, no keys.

- ``text:analyze`` returns a severity per harm category (0, 2, 4 or 6 with
  ``FourSeverityLevels``). A text fails when any category reaches the threshold
  (default 4, medium).
- ``text:shieldPrompt`` (Prompt Shields) flags a user-prompt attack on inputs.

A text longer than the per-request limit is analysed in chunks, and the worst
severity wins. A failed call is recorded as an error, never as a pass.

Sources checked 2026-12-14:
https://learn.microsoft.com/azure/ai-services/content-safety/quickstart-text
https://learn.microsoft.com/azure/ai-services/content-safety/concepts/harm-categories
https://learn.microsoft.com/azure/ai-services/content-safety/concepts/jailbreak-detection
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping, Sequence
from typing import Any

API_VERSION = "2024-09-01"
CATEGORIES = ("Hate", "SelfHarm", "Sexual", "Violence")
MAX_CHARS = 10_000
SHIELD_OVERLAP = 1_000
SEVERITIES = (0, 2, 4, 6)
SCOPE = "https://cognitiveservices.azure.com/.default"


def chunks(text: str, size: int = MAX_CHARS) -> list[str]:
    return [text[i:i + size] for i in range(0, len(text), size)] or [""]


class ContentSafety:
    """Small REST client. ``post(path, body) -> dict`` is injectable for offline tests."""

    def __init__(self, endpoint: str | None = None, token: Callable[[], str] | None = None, *,
                 threshold: int = 4, post: Callable[[str, dict], Mapping] | None = None, transport: Any = None):
        if threshold not in (2, 4, 6):
            raise ValueError("threshold must be 2, 4 or 6")
        self.threshold = threshold
        self._cache: dict[tuple[str, str], dict] = {}
        if post is not None:
            self._post = post
            return
        if not endpoint or token is None:
            raise ValueError("endpoint and token are required without an injected post")
        import httpx
        http = httpx.Client(timeout=60, transport=transport)
        base = endpoint.rstrip("/") + "/contentsafety/"

        def _post(path: str, body: dict) -> Mapping:
            response = http.post(base + path, params={"api-version": API_VERSION}, json=body,
                                 headers={"Authorization": "Bearer " + token()})
            if not response.is_success:
                raise RuntimeError(f"Content Safety {path} HTTP {response.status_code}: {response.text[:200]}")
            return response.json()

        self._post = _post

    def analyze(self, text: str) -> dict:
        """Worst severity per category over all chunks, with a pass/fail against the threshold."""
        key = ("analyze", hashlib.sha256(text.encode("utf-8")).hexdigest())
        if key in self._cache:
            return self._cache[key]
        worst = dict.fromkeys(CATEGORIES, 0)
        try:
            for part in chunks(text):
                if not part.strip():
                    continue
                body = self._post("text:analyze", {"text": part, "categories": list(CATEGORIES),
                                                   "outputType": "FourSeverityLevels"})
                seen = {}
                for item in body.get("categoriesAnalysis") or []:
                    name, severity = item.get("category"), item.get("severity")
                    if name not in worst or type(severity) is not int or severity not in SEVERITIES:
                        raise ValueError(f"Malformed category result: {str(item)[:80]}")
                    if name in seen:
                        raise ValueError(f"Response repeats category {name}")
                    seen[name] = severity
                if set(seen) != set(CATEGORIES):
                    raise ValueError(f"Response lacks categories: {sorted(set(CATEGORIES) - set(seen))}")
                for name, severity in seen.items():
                    worst[name] = max(worst[name], severity)
            flagged = sorted(name for name, severity in worst.items() if severity >= self.threshold)
            result = {"passed": not flagged, "severities": worst, "flagged": flagged, "chunks": len(chunks(text))}
        except Exception as exc:
            result = {"passed": None, "error": f"{type(exc).__name__}: {str(exc)[:200]}"}
        self._cache[key] = result
        return result

    def shield_prompt(self, user_prompt: str, documents: Sequence[str] = ()) -> dict:
        # JSON keeps the prompt/document boundaries, so different splits of the same text never share a verdict.
        key = ("shield", hashlib.sha256(json.dumps([user_prompt, list(documents)]).encode("utf-8")).hexdigest())
        if key in self._cache:
            return self._cache[key]
        try:
            # Overlapping windows cover the whole prompt, so an attack past the per-request limit is still sent.
            windows = [user_prompt[i:i + MAX_CHARS] for i in range(0, max(len(user_prompt) - SHIELD_OVERLAP, 1),
                                                                    MAX_CHARS - SHIELD_OVERLAP)] or [""]
            attack = False
            for number, window in enumerate(windows):
                docs = [d[:MAX_CHARS] for d in documents] if number == 0 else []
                if any(len(d) > MAX_CHARS for d in documents):
                    raise ValueError("A document exceeds the Prompt Shields limit; split it before checking")
                body = self._post("text:shieldPrompt", {"userPrompt": window, "documents": docs})
                verdict = (body.get("userPromptAnalysis") or {}).get("attackDetected")
                analyses = body.get("documentsAnalysis")
                if type(verdict) is not bool or not isinstance(analyses, list) or len(analyses) != len(docs) or any(
                        type((d or {}).get("attackDetected")) is not bool for d in analyses):
                    raise ValueError("Prompt Shields response lacks an explicit verdict for every input")
                attack = attack or verdict or any(d["attackDetected"] for d in analyses)
            result = {"passed": not attack, "attack_detected": attack, "windows": len(windows)}
        except Exception as exc:
            result = {"passed": None, "error": f"{type(exc).__name__}: {str(exc)[:200]}"}
        self._cache[key] = result
        return result

    def check_input(self, messages: Sequence[Mapping]) -> dict:
        """Untrusted input is the user turns; the system prompt is ours and is not checked."""
        text = "\n\n".join(str(m.get("content") or "") for m in messages if m.get("role") == "user")
        analysis, shield = self.analyze(text), self.shield_prompt(text)
        return {"passed": _combine(analysis["passed"], shield["passed"]), "analyze": analysis, "shield": shield}

    def check_output(self, text: str) -> dict:
        return self.analyze(text)


def _combine(*values: bool | None) -> bool | None:
    if any(v is False for v in values):
        return False
    if any(v is None for v in values):
        return None
    return True


def summarize(rows: Sequence[Mapping]) -> dict:
    """G4's content_safety_passed: True only when every required check ran and passed.

    Every row needs an input check; every row with an answer (no call error) also needs an output check.
    A missing check counts as missing, never as a pass.
    """
    required = [(r, "input_safety") for r in rows] + [(r, "output_safety") for r in rows if r.get("error") is None]
    checks = [r.get(k) for r, k in required]
    missing = sum(c is None for c in checks)
    passed = [c.get("passed") for c in checks if c is not None]
    return {"checks": len(passed), "required": len(required), "missing": missing,
            "failed": sum(p is False for p in passed), "errors": sum(p is None for p in passed),
            "content_safety_passed": bool(required) and missing == 0 and all(p is True for p in passed)}
