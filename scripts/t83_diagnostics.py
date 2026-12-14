"""Sanitized exception diagnostics for one-use T83 operational wrappers.

This observer changes no validation, request, retry, or cleanup decision.
Raw messages and tracebacks exist in memory only, before redaction.
"""
from __future__ import annotations

from datetime import UTC, datetime
import json
import os
from pathlib import Path
import re
import sys
import threading
import traceback


def safe_failure(error, root):
    root = Path(root).resolve()
    values = {str(root), str(root).replace("\\", "/"), str(Path.home())}
    for filename in (".env", ".env.round3-secondary"):
        path = root / filename
        if path.is_file():
            for line in path.read_text(encoding="utf-8").splitlines():
                key, sep, value = line.partition("=")
                if sep and any(word in key.upper() for word in
                               ("ACCOUNT", "PROJECT", "TENANT", "SUBSCRIPTION", "RESOURCE_GROUP",
                                "ENDPOINT", "TOKEN", "PASSWORD", "SECRET", "API_KEY")):
                    value = value.strip().strip("\"'")
                    if value:
                        values.add(value)
    for key, value in os.environ.items():
        if value and any(word in key.upper() for word in
                         ("TOKEN", "PASSWORD", "SECRET", "API_KEY", "TENANT", "SUBSCRIPTION")):
            values.add(value)

    def redact(text):
        for value in sorted(values, key=len, reverse=True):
            text = re.sub(re.escape(value), "[REDACTED]", text, flags=re.I)
        text = re.sub(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----.*?-----END (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
                      "[REDACTED KEY]", text, flags=re.S)
        text = re.sub(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b", "[REDACTED JWT]", text)
        text = re.sub(r"(?i)\b(?:Bearer|Basic)\s+[A-Za-z0-9+/_.=\-]+", "[REDACTED AUTH]", text)
        text = re.sub(r"(?i)(?:api[-_]?key|access[-_]?token|client[-_]?secret|password|authorization)\s*['\"]?\s*[:=]\s*['\"]?[^\s,'\"}]+",
                      "[REDACTED SECRET]", text)
        text = re.sub(r"(?i)\b[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}\b", "[REDACTED ID]", text)
        text = re.sub(r"(?i)[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", "[REDACTED EMAIL]", text)
        text = re.sub(r"(?i)https?://[^\s\"'<>]+", "[REDACTED URL]", text)
        return text

    return {"error_type": type(error).__name__, "message": redact(str(error)),
            "traceback": redact("".join(traceback.format_exception(type(error), error, error.__traceback__))),
            "redacted": True, "raw_diagnostic_written": False}


def install_validation_observer(root, directory):
    """Observe existing failure() calls, including owner threads and spawn children."""
    root, directory = Path(root).resolve(), Path(directory).resolve()
    if not directory.is_relative_to(root / "outputs/T83"):
        raise ValueError("Diagnostic directory must stay inside this task")
    directory.mkdir(parents=True, exist_ok=True)

    def observe(frame, event, arg):
        if (event != "call" or frame.f_code.co_name != "failure"
                or not frame.f_code.co_filename.replace("\\", "/").endswith("/labs/round3/validate_one.py")):
            return
        error = frame.f_locals.get("error")
        if not isinstance(error, BaseException):
            return
        try:
            value = {"task": "T83", "at": datetime.now(UTC).isoformat(),
                     "phase": frame.f_locals.get("phase"), **safe_failure(error, root)}
            # One file per process/thread avoids shared append or replacement races.
            name = f"diagnostic-{os.getpid()}-{threading.get_ident()}.jsonl"
            with (directory / name).open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(value) + "\n")
        except Exception:
            # Diagnostic failure must never change the frozen cleanup path.
            pass

    sys.setprofile(observe)
    threading.setprofile(observe)
    return observe
