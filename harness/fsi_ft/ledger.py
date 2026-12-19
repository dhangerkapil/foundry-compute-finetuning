"""Append-only experiment evidence and the G6 sealed-final consumption lock.

The serializable manifest and atomic-write pattern adapts the MIT-licensed
``managed_training/shared/experiment_manifest.py`` from microsoft-foundry/
fine-tuning at 295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6. See NOTICE.

The JSONL file is authoritative; ledger.md is a rebuildable view. Mutations
hold an exclusive filesystem lock and replace a complete, fsynced snapshot.
An interrupted lock is never reclaimed automatically. Keep one ledger per
use case throughout its climb, including failed attempts and final runs.
"""

from __future__ import annotations

from contextlib import contextmanager
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from typing import Any, Callable, Iterator
from uuid import uuid4

SCHEMA_VERSION = "1.0"
SPLITS = ("optimizer", "train", "validation", "development", "sealed_final")
PACKAGE_FIELDS = ("model", "version", "prompt_hash", "reasoning_setting",
                  "adapter_id", "job_id", "hyperparameters", "grader_version")
ATTEMPT_FIELDS = ("package", "split_hashes", "metrics", "cost", "latency",
                  "gates", "decision", "reason")
_RESERVED = {"event", "event_id", "sequence", "previous_hash", "event_hash",
             "schema_version", "recorded_at_utc", "package_hash"}
_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_UNSPECIFIED = object()


class LedgerError(ValueError):
    """Invalid or damaged evidence; no write or sealed operation may proceed."""


class LedgerLockedError(RuntimeError):
    """Another process, or an interrupted write, holds the ledger lock."""


class SealedFinalError(LedgerError):
    """A sealed run was consumed, is incomplete, or no longer matches its claim."""


def _json(value: Any) -> str:
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise LedgerError("Evidence must be finite, JSON-serializable data") from exc


def _copy(value: Any) -> Any:
    return json.loads(_json(value))


def _hash(value: Any) -> str:
    return hashlib.sha256(_json(value).encode("utf-8")).hexdigest()


def _nonempty(value: Any, name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise LedgerError(f"{name} must be a nonempty string")


def _package(value: Any, *, final: bool = False) -> dict[str, Any]:
    if not isinstance(value, dict) or set(PACKAGE_FIELDS) - value.keys():
        raise LedgerError("package must contain " + ", ".join(PACKAGE_FIELDS))
    result = _copy(value)
    if not isinstance(result["hyperparameters"], dict):
        raise LedgerError("package.hyperparameters must be an object")
    for name in PACKAGE_FIELDS:
        if name == "hyperparameters":
            continue
        if result[name] is not None:
            _nonempty(result[name], "package." + name)
    if result["prompt_hash"] is not None and not _SHA256.fullmatch(result["prompt_hash"]):
        raise LedgerError("package.prompt_hash must be a SHA-256 hex digest or null")
    if final:
        for name in ("model", "version", "prompt_hash", "grader_version"):
            _nonempty(result[name], "sealed package." + name)
    return result


def package_hash(package: dict[str, Any]) -> str:
    """Hash all package fields, including extra prompt/tool/configuration fields."""
    return _hash(_package(package))


def _splits(value: Any, *, final: bool = False) -> dict[str, str | None]:
    if not isinstance(value, dict) or set(value) != set(SPLITS):
        raise LedgerError("split_hashes must contain exactly " + ", ".join(SPLITS))
    for name, digest in value.items():
        if digest is None and not final:
            continue
        if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
            raise LedgerError(f"split_hashes.{name} must be a SHA-256 hex digest"
                              + ("" if final else " or null for unavailable historical data"))
    return _copy(value)


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise LedgerError("Duplicate JSON key in ledger: " + key)
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise LedgerError("Nonfinite value in ledger: " + value)


def _sync_directory(path: Path) -> None:
    if os.name != "nt":
        descriptor = os.open(path, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)


def _atomic_write(path: Path, content: bytes) -> None:
    """Replace from the same directory, following the pinned MIT manifest."""
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp",
                                              dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        _sync_directory(path.parent)
    finally:
        Path(temporary).unlink(missing_ok=True)


def _cell(value: Any) -> str:
    text = value if isinstance(value, str) else _json(value)
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(
        ">", "&gt;").replace("|", "&#124;").replace("\r", "").replace("\n", "<br>")


class ExperimentLedger:
    """Record attempts without inventing unavailable historical measurements.

    ``null`` is permitted for unknown package identifiers and split hashes in
    historical attempts. A new sealed run requires all five split hashes and
    known model, version, prompt and grader identities. Put all behavior that
    can affect the result in ``package`` or ``configuration`` before sealing.
    A consumed final split cannot evaluate another package in the same use-case
    ledger. A genuinely new final evaluation needs a distinct package and a
    distinct independently authored final set. This is a filesystem-scoped
    journal, not a security boundary against intentional deletion or copying.
    """

    def __init__(self, directory: str | Path):
        self.directory = Path(directory)
        self.path = self.directory / "ledger.jsonl"
        self.markdown_path = self.directory / "ledger.md"

    @contextmanager
    def _lock(self) -> Iterator[None]:
        self.directory.mkdir(parents=True, exist_ok=True)
        path = self.directory / ".ledger.lock"
        try:
            descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            raise LedgerLockedError("Ledger is locked; reconcile its writer before resuming") from None
        os.close(descriptor)
        try:
            yield
        finally:
            path.unlink()

    def read(self) -> list[dict[str, Any]]:
        """Read and verify all events. A partial line or changed event fails closed."""
        if not self.path.exists():
            return []
        raw = self.path.read_bytes()
        if raw and not raw.endswith(b"\n"):
            raise LedgerError("Ledger ends in an incomplete line; reconcile before continuing")
        events: list[dict[str, Any]] = []
        previous = None
        try:
            # JSONL records are delimited only by LF. Unicode line separators
            # are valid raw characters inside JSON strings and must survive.
            lines = raw.decode("utf-8").split("\n")[:-1]
            for number, line in enumerate(lines, 1):
                event = json.loads(line, object_pairs_hook=_pairs,
                                   parse_constant=_reject_constant)
                if not isinstance(event, dict):
                    raise LedgerError("Ledger event must be an object")
                digest = event.get("event_hash")
                unsigned = {key: value for key, value in event.items() if key != "event_hash"}
                if (event.get("schema_version") != SCHEMA_VERSION or
                        event.get("sequence") != number or event.get("previous_hash") != previous or
                        digest != _hash(unsigned)):
                    raise LedgerError(f"Ledger integrity check failed at line {number}")
                if event.get("event") not in {"attempt", "final_test_started", "final_test_completed",
                                              "final_test_failed"}:
                    raise LedgerError(f"Unsupported ledger event at line {number}")
                events.append(event)
                previous = digest
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise LedgerError("Ledger is not complete UTF-8 JSONL") from exc
        return events

    def attempts(self) -> list[dict[str, Any]]:
        return [event for event in self.read() if event["event"] == "attempt"]

    def _record(self, kind: str, payload: dict[str, Any],
                events: list[dict[str, Any]]) -> dict[str, Any]:
        record = {**_copy(payload), "event": kind, "event_id": uuid4().hex,
                  "schema_version": SCHEMA_VERSION, "recorded_at_utc": datetime.now(UTC).isoformat(),
                  "sequence": len(events) + 1,
                  "previous_hash": events[-1]["event_hash"] if events else None}
        record["event_hash"] = _hash(record)
        # Preserve every existing event byte-for-byte. Only the final newline
        # and the new record are added, while the atomic replacement protects
        # readers and a crash during write from a partly appended JSON object.
        existing = self.path.read_bytes() if self.path.exists() else b""
        _atomic_write(self.path, existing + (_json(record) + "\n").encode("utf-8"))
        self._write_markdown([*events, record])
        return record

    def append(self, attempt: dict[str, Any], *,
               expected_previous_hash: str | None | object = _UNSPECIFIED) -> dict[str, Any]:
        """Append one attempt, including failed/rejected/historical-only attempts.

        An evaluator that made decisions from a prior snapshot supplies its tip
        hash to atomically compare and append. Explicit ``None`` requires an
        empty ledger; omitting the keyword preserves ordinary append behavior.
        A concurrent promotion or other event invalidates the stale decision.
        """
        if (expected_previous_hash is not _UNSPECIFIED and expected_previous_hash is not None and
                (not isinstance(expected_previous_hash, str) or not _SHA256.fullmatch(expected_previous_hash))):
            raise LedgerError("expected_previous_hash must be a SHA-256 hex digest or null")
        if not isinstance(attempt, dict) or set(ATTEMPT_FIELDS) - attempt.keys():
            raise LedgerError("attempt must contain " + ", ".join(ATTEMPT_FIELDS))
        if _RESERVED & attempt.keys():
            raise LedgerError("Event metadata is assigned by the ledger")
        row = _copy(attempt)
        row["package"] = _package(row["package"])
        row["package_hash"] = package_hash(row["package"])
        row["split_hashes"] = _splits(row["split_hashes"])
        for name in ("metrics", "cost", "latency"):
            if not isinstance(row[name], dict):
                raise LedgerError(f"{name} must be an object; use null fields for unknowns")
        if not isinstance(row["gates"], (dict, list)):
            raise LedgerError("gates must be an object or list")
        for name in ("decision", "reason"):
            _nonempty(row[name], name)
        row.setdefault("attempt_id", uuid4().hex)
        _nonempty(row["attempt_id"], "attempt_id")
        with self._lock():
            events = self.read()
            tip = events[-1]["event_hash"] if events else None
            if expected_previous_hash is not _UNSPECIFIED and tip != expected_previous_hash:
                raise LedgerError("Ledger advanced since evaluation began; re-evaluate against the current incumbent")
            if any(event.get("attempt_id") == row["attempt_id"] for event in events):
                raise LedgerError("attempt_id already exists; retain the original attempt")
            return self._record("attempt", row, events)

    def _write_markdown(self, events: list[dict[str, Any]]) -> None:
        lines = ["# Hill-climb experiment ledger", "",
                 "The JSONL ledger is authoritative. Unknown values remain null; they are not passes.", "",
                 "| Attempt | Package | Split hashes | Metrics and intervals | Cost | Latency | Gates | Decision | Reason |",
                 "|---|---|---|---|---|---|---|---|---|"]
        for event in events:
            if event["event"] == "attempt":
                values = [event["attempt_id"], *(event[field] for field in ATTEMPT_FIELDS)]
                lines.append("| " + " | ".join(_cell(value) for value in values) + " |")
        lines.extend(["", "## Sealed-final events", "",
                      "A start consumes both its package and final split even if evaluation fails. A changed package, split or configuration voids its claim.", "",
                      "| Event | Package SHA-256 | Recorded UTC | Result or failure |", "|---|---|---|---|"])
        for event in events:
            if event["event"].startswith("final_test_"):
                values = [event[key] for key in ("event", "package_hash", "recorded_at_utc")]
                values.append(event.get("result", event.get("error_type")))
                lines.append("| " + " | ".join(_cell(value) for value in values) + " |")
        completions = [event for event in events if event["event"] == "final_test_completed"]
        if completions:
            lines.extend(["", "## Sealed-final measurements", "",
                          "Scores compare the base and chosen package on the same sealed set. Missing fields remain null.", "",
                          "| Package SHA-256 | Dataset | Metric | Cases | Base score | Chosen score | Paired interval |",
                          "|---|---|---|---|---|---|---|"])
            for event in completions:
                result = event["result"]
                values = [event["package_hash"], *(result.get(key) for key in
                          ("dataset_type", "metric", "n", "base_score", "chosen_score", "paired_interval"))]
                lines.append("| " + " | ".join(_cell(value) for value in values) + " |")
        _atomic_write(self.markdown_path, ("\n".join(lines) + "\n").encode("utf-8"))

    def rebuild_markdown(self) -> Path:
        with self._lock():
            self._write_markdown(self.read())
        return self.markdown_path

    @staticmethod
    def _binding(package: dict[str, Any], split_hashes: dict[str, str],
                 configuration: dict[str, Any] | None) -> dict[str, Any]:
        if configuration is not None and not isinstance(configuration, dict):
            raise LedgerError("configuration must be an object")
        return {"package": _package(package, final=True),
                "split_hashes": _splits(split_hashes, final=True),
                "configuration": _copy(configuration or {})}

    def start_final(self, package: dict[str, Any], split_hashes: dict[str, str], *,
                    configuration: dict[str, Any] | None = None,
                    expected_previous_hash: str | None | object = _UNSPECIFIED) -> dict[str, Any]:
        """Durably consume a package BEFORE any sealed item or model call is read.

        Permanent exclusive package and split markers also block reuse if the
        JSONL file is accidentally removed. Never delete them to retry a failed
        run. This protects the journal directory, not copies or deliberate edits.
        Supply the selection snapshot's tip hash to reject a package selected
        before a concurrent promotion. Explicit None requires an empty ledger.
        """
        if (expected_previous_hash is not _UNSPECIFIED and expected_previous_hash is not None and
                (not isinstance(expected_previous_hash, str) or not _SHA256.fullmatch(expected_previous_hash))):
            raise LedgerError("expected_previous_hash must be a SHA-256 hex digest or null")
        snapshot = self.directory / "ledger-snapshot.json"
        if snapshot.exists() or snapshot.is_symlink():
            raise SealedFinalError("Evidence snapshot is not an authoritative sealed journal")
        binding = self._binding(package, split_hashes, configuration)
        identity = package_hash(binding["package"])
        with self._lock():
            # Check again after acquiring the mutation lock. Any marker content
            # (even empty or damaged JSON) denotes an exported evidence copy.
            if snapshot.exists() or snapshot.is_symlink():
                raise SealedFinalError("Evidence snapshot is not an authoritative sealed journal")
            events = self.read()
            tip = events[-1]["event_hash"] if events else None
            if expected_previous_hash is not _UNSPECIFIED and tip != expected_previous_hash:
                raise LedgerError("Ledger advanced since selection; choose the current incumbent before sealing")
            if any(event["event"] == "final_test_started" and
                   event["package_hash"] == identity for event in events):
                raise SealedFinalError("Sealed final already started for this package; a second run is refused")
            final_hash = binding["split_hashes"]["sealed_final"]
            if any(event["event"] == "final_test_started" and
                   event["split_hashes"]["sealed_final"] == final_hash for event in events):
                raise SealedFinalError("Sealed final split already consumed in this use case; reselection on it is refused")
            markers = (self.directory / ".sealed" / (identity + ".json"),
                       self.directory / ".sealed" / ("split-" + final_hash + ".json"))
            markers[0].parent.mkdir(parents=True, exist_ok=True)
            # Check both before consuming either, so a normal refusal does not
            # consume an unrelated new package. The ledger lock serializes this
            # check with all writers; exclusive creates still fail closed if an
            # unexpected writer intervenes. Never remove a partially made pair.
            if any(marker.exists() for marker in markers):
                raise SealedFinalError("Package or final split is already consumed; reconcile its existing sealed marker")
            payload = {**binding, "package_hash": identity, "binding_hash": _hash(binding)}
            for marker in markers:
                try:
                    descriptor = os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
                except FileExistsError:
                    raise SealedFinalError("Package or final split is already consumed; reconcile its existing sealed marker") from None
                with os.fdopen(descriptor, "wb") as stream:
                    stream.write((_json(payload) + "\n").encode("utf-8"))
                    stream.flush()
                    os.fsync(stream.fileno())
            _sync_directory(markers[0].parent)
            return self._record("final_test_started", payload, events)

    def _match_start(self, package: dict[str, Any], split_hashes: dict[str, str],
                     started: dict[str, Any] | str, configuration: dict[str, Any] | None,
                     events: list[dict[str, Any]]) -> dict[str, Any]:
        binding = self._binding(package, split_hashes, configuration)
        event_id = started.get("event_id") if isinstance(started, dict) else started
        match = next((event for event in events if event["event"] == "final_test_started"
                      and event["event_id"] == event_id), None)
        if match is None:
            raise SealedFinalError("No matching final_test_started event exists in this ledger")
        if isinstance(started, dict) and started != match:
            raise SealedFinalError("Sealed start receipt was changed")
        if match["binding_hash"] != _hash(binding):
            raise SealedFinalError("Package, split or configuration changed; the sealed claim is void")
        return match

    def complete_final(self, package: dict[str, Any], split_hashes: dict[str, str],
                       started: dict[str, Any] | str, result: dict[str, Any], *,
                       configuration: dict[str, Any] | None = None) -> dict[str, Any]:
        """Record a successful evaluation, without rerunning or modifying its start."""
        if not isinstance(result, dict):
            raise LedgerError("Sealed result must be an object")
        result = _copy(result)
        with self._lock():
            events = self.read()
            match = self._match_start(package, split_hashes, started, configuration, events)
            if any(event.get("started_event_id") == match["event_id"] for event in events):
                raise SealedFinalError("Sealed run already ended; a second completion is refused")
            return self._record("final_test_completed", {
                "started_event_id": match["event_id"], "package_hash": match["package_hash"],
                "binding_hash": match["binding_hash"], "result": result}, events)

    def assert_final_claim(self, package: dict[str, Any], split_hashes: dict[str, str],
                           started: dict[str, Any] | str, *,
                           configuration: dict[str, Any] | None = None) -> dict[str, Any]:
        """Return the completed result only for the exact package that was sealed."""
        events = self.read()
        match = self._match_start(package, split_hashes, started, configuration, events)
        completion = next((event for event in events if event["event"] == "final_test_completed"
                           and event.get("started_event_id") == match["event_id"]), None)
        if completion is None:
            raise SealedFinalError("Sealed run is incomplete or failed; it does not support a sealed claim")
        return completion

    def run_final(self, package: dict[str, Any], split_hashes: dict[str, str],
                  operation: Callable[[], dict[str, Any]], *,
                  configuration: dict[str, Any] | None = None,
                  expected_previous_hash: str | None | object = _UNSPECIFIED) -> dict[str, Any]:
        """Execute once. Callback failure keeps the package consumed permanently."""
        if not callable(operation):
            raise LedgerError("Sealed operation must be callable")
        started = self.start_final(package, split_hashes, configuration=configuration,
                                   expected_previous_hash=expected_previous_hash)
        try:
            result = operation()
            return self.complete_final(package, split_hashes, started, result,
                                       configuration=configuration)
        except BaseException as exc:
            # Keep only the exception type: SDK messages may contain credentials
            # or endpoints. A failure to log this still leaves the durable start.
            try:
                with self._lock():
                    events = self.read()
                    if not any(event.get("started_event_id") == started["event_id"] for event in events):
                        self._record("final_test_failed", {
                            "started_event_id": started["event_id"],
                            "package_hash": started["package_hash"],
                            "binding_hash": started["binding_hash"],
                            "error_type": type(exc).__name__}, events)
            except Exception as logging_error:
                exc.add_note("Could not record sealed failure (" + type(logging_error).__name__
                             + "); the durable start still prevents a retry")
            raise

    def gate6(self, package: dict[str, Any], split_hashes: dict[str, str],
              started: dict[str, Any] | str | None = None, *,
              configuration: dict[str, Any] | None = None) -> dict[str, Any]:
        """G6 result for a completed claim. Starting a run uses start_final instead."""
        if started is None:
            return {"gate": "G6", "passed": None, "status": "not_evaluated",
                    "reason": "No sealed-final claim was supplied", "details": {}}
        try:
            completion = self.assert_final_claim(package, split_hashes, started,
                                                  configuration=configuration)
        except LedgerError as exc:
            return {"gate": "G6", "passed": False, "status": "fail",
                    "reason": str(exc), "details": {}}
        return {"gate": "G6", "passed": True, "status": "pass",
                "reason": "Completed sealed final matches the consumed package and data",
                "details": {"started_event_id": completion["started_event_id"],
                            "binding_hash": completion["binding_hash"]}}
