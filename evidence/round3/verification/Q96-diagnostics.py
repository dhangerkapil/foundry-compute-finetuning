"""Non-launching diagnostic excerpt from an internal operational wrapper.

The two constants and five helper functions are exact source copies.
They sanitize exceptions and perform local diagnostic receipt I/O only.
All orchestration is omitted: no main entry point, machine gate, host
admission, owner, guard, model request, child process, or cleanup loop.
Seven adjacent checks cover these helpers. The original eighth test checks
the full wrapper dispatch path and is retained only in the original test
receipt and source hashes; it is not a public-excerpt test.
"""
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import re
from urllib.parse import urlsplit

CANDIDATE = "b-extract-e2-lr03-bs1-r1"

OPERATION = "b-extract-e2-cont1"


def require_q96(candidate, operation):
    if candidate != CANDIDATE or operation != OPERATION:
        raise ValueError("This launcher is limited to Q96's one authorized continuation")


def failure_diagnostic(error, settings, *, root, vr):
    """Retain the original exception, never locals, headers or response bodies."""
    value = vr.sanitized_failure(error, settings, root=root)

    def safe_text(text):
        # Reuse the bound sanitizer for structured strings as well as traceback.
        return vr.sanitized_failure(RuntimeError(str(text)), settings, root=root)["message"]

    value["qualified_error_type"] = safe_text(type(error).__module__ + "." + type(error).__qualname__)
    for field in ("errno", "winerror"):
        number = getattr(error, field, None)
        value[field] = number if type(number) is int else None
    value["touched_paths"] = {}
    for field in ("filename", "filename2"):
        filename = getattr(error, field, None)
        if isinstance(filename, (str, bytes, os.PathLike)):
            filename = os.fsdecode(filename)
            try:
                filename = "[WORKSPACE]/" + Path(filename).resolve().relative_to(Path(root).resolve()).as_posix()
            except (ValueError, OSError):
                pass
            value["touched_paths"][field] = safe_text(filename)
    request = getattr(error, "request", None)
    url = getattr(request, "url", None) if request is not None else None
    if url is not None:
        parsed = urlsplit(str(url))
        aliases = []
        for name in ("openai_endpoint", "project_endpoint"):
            endpoint = urlsplit(str(getattr(settings, name, "")))
            prefix = endpoint.path.rstrip("/")
            if (endpoint.hostname == parsed.hostname and endpoint.scheme == parsed.scheme
                    and (not prefix or parsed.path == prefix or parsed.path.startswith(prefix + "/"))):
                aliases.append((len(prefix), name))
        value["touched_url"] = {
            "endpoint": max(aliases)[1] if aliases else "other_endpoint",
            "scheme": parsed.scheme if parsed.scheme in {"http", "https"} else "other",
            "hostname_sha256": hashlib.sha256((parsed.hostname or "").encode()).hexdigest(),
            "path": safe_text(parsed.path),
            "userinfo_query_fragment_removed": True,
        }
    value["traceback_locals_captured"] = False
    vr.public_safe(value, settings)
    if vr._has_secret(value):
        raise ValueError("Structured diagnostic still contains a possible secret")
    return value


def diagnostic_path(public, attempt, action):
    if not re.fullmatch(r"[a-f0-9]{32}", attempt) or action not in {"capture", "guard", "owner", "bind", "launcher", "stop", "cleanup"}:
        raise ValueError("Unsafe Q96 diagnostic identity")
    return public / "lifecycle" / "q96-diagnostics" / (attempt + "-" + action + ".json")


def diagnostic_reference(settings, *, root, public, attempt, action, vr):
    """An unreadable diagnostic cannot replace the original capture outcome."""
    try:
        target = diagnostic_path(public, attempt, action)
        if not target.is_file():
            return {"recorded": False, "reason": "no_diagnostic_receipt"}
        raw = target.read_bytes()
        value = json.loads(raw)
        if any(value.get(key) != expected for key, expected in {
            "task": "T83", "decision": "Q96", "candidate_id": CANDIDATE,
            "operation_id": OPERATION, "attempt_id": attempt, "action": action,
            "automatic_retry": False, "raw_diagnostic_written": False,
        }.items()):
            raise ValueError("Diagnostic receipt identity differs")
        vr.public_safe(value, settings)
        if vr._has_secret(value):
            raise ValueError("Diagnostic receipt contains a possible secret")
        return {"recorded": True, "reference": {"path": target.relative_to(root).as_posix(),
                                                  "sha256": hashlib.sha256(raw).hexdigest()}}
    except BaseException as error:
        return {"recorded": False, "diagnostic_error_type": type(error).__name__}


def record_failure(error, settings, *, root, public, attempt, action, vr):
    """Best effort only: diagnostic I/O must never bypass existing cleanup."""
    try:
        value = failure_diagnostic(error, settings, root=root, vr=vr)
        value.update(task="T83", decision="Q96", candidate_id=CANDIDATE,
                     operation_id=OPERATION, attempt_id=attempt, action=action,
                     at=datetime.now(UTC).isoformat(), automatic_retry=False)
        vr.public_safe(value, settings)
        target = diagnostic_path(public, attempt, action)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("x", encoding="utf-8") as output:
            output.write(json.dumps(value, indent=2) + "\n")
        return diagnostic_reference(settings, root=root, public=public, attempt=attempt, action=action, vr=vr)
    except BaseException as diagnostic_error:
        return {"recorded": False, "diagnostic_error_type": type(diagnostic_error).__name__}

