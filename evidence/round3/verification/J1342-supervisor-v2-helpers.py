"""Five exact helpers from a prospective operational supervisor.

Non-launching excerpt: local mutable-state publication, sanitized diagnostics,
and selection of the already fixed cleanup-join horizon. No main function,
machine gate, admission, guard, owner, capture, cloud call or cleanup loop is
included. The adjacent 18 tests exercise these helpers only. They do not prove
that the operational launch or complete cloud lifecycle succeeds. J1342's
original PermissionError cause remains UNVERIFIED.
"""
from datetime import UTC, datetime
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid
from types import SimpleNamespace
from urllib.parse import urlsplit


STATE_REPLACE_ATTEMPTS = 8
STATE_REPLACE_SECONDS = 2.0
WINDOWS_REPLACE_ERRORS = frozenset({5, 32, 33})


def atomic_state_write(directory, status, *, deadline_epoch=None, replace=None,
                       sleep=None, monotonic=None, wall_clock=None):
    """Publish one complete JSON snapshot; retain its temp file on failure."""
    replace = os.replace if replace is None else replace
    sleep = time.sleep if sleep is None else sleep
    monotonic = time.monotonic if monotonic is None else monotonic
    wall_clock = time.time if wall_clock is None else wall_clock
    directory = Path(directory)
    temp = directory / ("state-" + uuid.uuid4().hex + ".tmp")
    target = directory / "state.json"
    # Write exactly once, close before replacing, and never overwrite a temp.
    with temp.open("x", encoding="utf-8", newline="\n") as output:
        output.write(json.dumps(status, indent=2, allow_nan=False) + "\n")
    until = monotonic() + STATE_REPLACE_SECONDS
    for attempt in range(1, STATE_REPLACE_ATTEMPTS + 1):
        try:
            replace(temp, target)
            return attempt
        except PermissionError as error:
            # Windows access denied can be returned for an open destination.
            # Persistent permissions fail after this local bounded retry.
            remaining = until - monotonic()
            if deadline_epoch is not None:
                remaining = min(remaining, deadline_epoch - wall_clock())
            if (getattr(error, "winerror", None) not in WINDOWS_REPLACE_ERRORS
                    or attempt == STATE_REPLACE_ATTEMPTS or remaining <= 0):
                raise
            sleep(min(0.05 * 2 ** (attempt - 1), 0.4, remaining))
    raise AssertionError("Unreachable replacement loop")


def failure_diagnostic(error, settings_list, *, root, vr):
    """Reuse the frozen sanitizer, for every scoped setting, before any write."""
    settings_list = list(settings_list) or [SimpleNamespace()]
    value = vr.sanitized_failure(error, settings_list[0], root=root)

    def safe_text(text):
        text = str(text)
        for settings in settings_list:
            text = vr.sanitized_failure(RuntimeError(text), settings, root=root)["message"]
        return text

    # Redact the first sanitizer's message and full traceback against the
    # second account too. No frame locals, headers or response bodies are read.
    for key in ("message", "traceback"):
        value[key] = safe_text(value[key])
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
        for index, settings in enumerate(settings_list):
            for name in ("openai_endpoint", "project_endpoint"):
                endpoint = urlsplit(str(getattr(settings, name, "")))
                prefix = endpoint.path.rstrip("/")
                if (endpoint.hostname == parsed.hostname and endpoint.scheme == parsed.scheme
                        and (not prefix or parsed.path == prefix or parsed.path.startswith(prefix + "/"))):
                    aliases.append((len(prefix), index, name))
        value["touched_url"] = {
            "endpoint": max(aliases)[2] if aliases else "other_endpoint",
            "settings_index": max(aliases)[1] if aliases else None,
            "scheme": parsed.scheme if parsed.scheme in {"http", "https"} else "other",
            "hostname_sha256": hashlib.sha256((parsed.hostname or "").encode()).hexdigest(),
            "path": safe_text(parsed.path),
            "userinfo_query_fragment_removed": True,
        }
    value["traceback_locals_captured"] = False
    for settings in settings_list:
        vr.public_safe(value, settings)
    if vr._has_secret(value):
        raise ValueError("Structured diagnostic still contains a possible secret")
    return value


def safe_diagnostic(error, settings_list, *, root, vr):
    """Diagnostics must not replace the original outcome or prevent cleanup."""
    try:
        return failure_diagnostic(error, settings_list, root=root, vr=vr)
    except BaseException as diagnostic_error:
        return {"error_type": type(error).__name__, "sanitization_failed": True,
                "diagnostic_error_type": type(diagnostic_error).__name__,
                "raw_diagnostic_written": False}


def persist_state(directory, status, *, deadline_epoch, diagnostic, cleanup=False):
    """Active I/O exhaustion fences; cleanup I/O cannot stop process joins."""
    status["updated_at"] = datetime.now(UTC).isoformat()
    try:
        return atomic_state_write(directory, status, deadline_epoch=deadline_epoch)
    except BaseException as error:
        if not cleanup:
            raise
        status["status"] = "failed"
        count = status.get("cleanup_state_write_failures", 0) + 1
        status["cleanup_state_write_failures"] = count
        status["cleanup_state_write_error"] = diagnostic(error)
        # One sanitized console fallback if the destination stays unreadable.
        # Keep memory and log volume bounded while guards finish their horizon.
        if count == 1:
            try:
                print(json.dumps({"task": "T83", "phase": "cleanup_state_write",
                                  "diagnostic": status["cleanup_state_write_error"]}),
                      file=sys.stderr, flush=True)
            except BaseException:
                pass
        return False


def cleanup_guard_deadline(path, current_until, hard_end, *, guard_started,
                           read, status, view, diagnostic):
    """An unknown launched guard horizon uses the existing finite outer bound."""
    if not guard_started:
        return min(current_until, hard_end)
    try:
        # Do not use is_file here: it can suppress filesystem access errors.
        # This is one read, never a retry or a new hosting/guard deadline.
        guard_until = read(path)["final_until_epoch"]
        if type(guard_until) not in {int, float} or not math.isfinite(guard_until) or guard_until <= 0:
            raise ValueError("Guard intent horizon must be a finite positive number")
        return min(hard_end, max(current_until, guard_until + 120))
    except BaseException as error:
        status["status"] = "failed"
        view["cleanup_guard_intent_error"] = diagnostic(error)
        return hard_end
