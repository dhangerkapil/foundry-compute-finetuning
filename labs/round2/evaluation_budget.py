"""Shared budget for the frozen serverless capture adapter.

The existing validation-allowance.json remains authoritative. Each run reserves
one fixed envelope there; every dispatch is bounded by its local CostBudget.
Callers must persist an immutable response before settlement. This module makes
no service calls, opens no dataset, and grants no held-out evaluation permission.
The calibration adapter binds its legacy requests through an explicit sidecar.
The old infer.run_validation and Managed Compute runners do not use this wrapper.
"""
from __future__ import annotations

from dataclasses import dataclass
from copy import deepcopy
from contextlib import contextmanager
import hashlib
import json
import math
import os
from pathlib import Path
import re
import threading
import time
import uuid

from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import stamp
from labs.lab01.evaluate import CostBudget
from labs.round2.infer import allowance, read, write_once

_PROCESS_LOCKS = {}
_PROCESS_LOCKS_MUTEX = threading.Lock()


class BudgetBlocked(ValueError):
    """The shared ledger forbids new dispatches until an explicit reconciliation."""


class UncertainDispatch(BudgetBlocked):
    """An existing reservation might already have reached the service."""


@contextmanager
def file_lock(path, *, timeout_seconds=30):
    """Same byte-zero protocol as validation, without reading a locked byte.

    Initialize an empty file only AFTER the OS lock is held. Windows permits
    locking a region beyond EOF; metadata inspection needs no byte read.
    The process lock reduces local contention; the OS lock remains mandatory.
    """
    if type(timeout_seconds) not in (int, float) or not math.isfinite(timeout_seconds) or timeout_seconds <= 0:
        raise BudgetBlocked("Lock timeout must be positive and finite")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    key = os.path.normcase(str(path.resolve()))
    with _PROCESS_LOCKS_MUTEX:
        process_lock = _PROCESS_LOCKS.setdefault(key, threading.RLock())
    deadline = time.monotonic() + timeout_seconds
    if not process_lock.acquire(timeout=timeout_seconds):
        raise BudgetBlocked("Timed out waiting for the shared budget process lock")
    try:
        with path.open("a+b") as handle:
            acquired = False
            try:
                while not acquired:
                    handle.seek(0)
                    try:
                        if os.name == "nt":
                            import msvcrt
                            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                        else:
                            import fcntl
                            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                        acquired = True
                    except OSError as error:
                        if time.monotonic() >= deadline:
                            raise BudgetBlocked("Timed out waiting for the shared budget OS lock") from error
                        time.sleep(min(.02, max(0., deadline - time.monotonic())))
                if os.fstat(handle.fileno()).st_size == 0:
                    handle.write(b"0"); handle.flush(); os.fsync(handle.fileno())
                yield
            finally:
                if acquired:
                    handle.seek(0)
                    if os.name == "nt":
                        import msvcrt
                        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
                    else:
                        import fcntl
                        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
    finally:
        process_lock.release()


@dataclass(frozen=True)
class Ticket:
    request_sha256: str
    attempt_id: str
    replay: bool


def _amount(value, label):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise BudgetBlocked(label + " must be finite and nonnegative")
    return value


def _digest(value, label):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise BudgetBlocked(label + " must be a SHA-256 digest")
    return value


def _replace(path, value):
    """Atomic replacement inside the caller's corresponding ledger lock."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    with temporary.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, indent=2, allow_nan=False)
        handle.write("\n"); handle.flush(); os.fsync(handle.fileno())
    os.replace(temporary, path)


class EvaluationBudget:
    """Bind one fixed run envelope to a freeze, deployment incarnation and price.

    reserve() is permission for one dispatch only when Ticket.replay is False.
    A replay ticket means read the saved response and make no service request.
    settle() reads <directory>/responses/<request_sha256>.json with the same
    envelope shape as infer.sample_once, plus the binding fields in its contract.
    complete() releases unused envelope funds only after all attempts settle.
    Context exit deliberately retains unfinished and uncertain reservations.

    Validation calibration passes calibration_sha256 and the exact legacy
    request_sha256s instead of freeze_sha256. Those fields bind the immutable
    sidecar; no freeze, calibration or price fields are added to its requests.
    """
    def __init__(self, root, directory, key, *, freeze_sha256=None, incarnation_sha256, price, maximum,
                 calibration_sha256=None, request_sha256s=None):
        self.root, self.directory = Path(root).resolve(), Path(directory).resolve()
        if not self.directory.is_relative_to(self.root / "outputs/round2"):
            raise BudgetBlocked("Evaluation budget directory must remain in outputs/round2")
        if not isinstance(key, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_/-]*", key) or "//" in key:
            raise BudgetBlocked("Use a stable path-safe evaluation run key")
        self.key = "evaluation/" + key
        self.maximum = _amount(maximum, "Run maximum")
        if not self.maximum:
            raise BudgetBlocked("Run maximum must be positive")
        self.price = dict(price)
        for field in ("input_per_million", "output_per_million"):
            _amount(self.price.get(field), field)
        if (freeze_sha256 is None) == (calibration_sha256 is None):
            raise BudgetBlocked("Bind either a held-out freeze or a validation calibration, never both")
        self.calibration_requests = None
        if calibration_sha256 is not None:
            if not isinstance(request_sha256s, (list, tuple, set, frozenset)) or not request_sha256s:
                raise BudgetBlocked("Calibration requires a nonempty unique exact request hash set")
            digests = [_digest(v, "Calibration request") for v in request_sha256s]
            if len(set(digests)) != len(digests):
                raise BudgetBlocked("Calibration requires a nonempty unique exact request hash set")
            self.calibration_requests = frozenset(digests)
            self.binding = {"calibration_sha256": _digest(calibration_sha256, "Calibration")}
        else:
            if request_sha256s is not None:
                raise BudgetBlocked("Legacy calibration requests cannot be used with a held-out freeze")
            self.binding = {"freeze_sha256": _digest(freeze_sha256, "Freeze")}
        self.binding.update(incarnation_sha256=_digest(incarnation_sha256, "Incarnation"),
                            price_sha256=canonical_hash(self.price))
        self.shared = self.root / "outputs/round2/validation-allowance.json"
        self.local = CostBudget(self.directory, self.price, maximum)
        self.mutex = threading.RLock()
        self.entered = False
        self.uncertain = set()

    def _shared_state(self, *, allow_block=False):
        spec = allowance(self.root)
        if not self.shared.is_file():
            raise BudgetBlocked("Authoritative inference ledger is missing; never reset historical charges")
        state = read(self.shared)
        if state.get("task") != "T78" or not isinstance(state.get("runs"), dict):
            raise BudgetBlocked("Invalid shared T78 allowance ledger")
        if state.get("pending_transaction") or state.get("evaluation_transaction"):
            raise UncertainDispatch("Unknown shared budget transaction requires reconciliation")
        for key, entry in state["runs"].items():
            if not isinstance(key, str) or not isinstance(entry, dict):
                raise BudgetBlocked("Invalid historical run entry")
            _digest(entry.get("contract_sha256"), "Historical contract")
            _amount(entry.get("reserved_or_charged_usd"), "Historical reservation")
            if entry.get("status") not in {"reserved", "complete"}:
                raise UncertainDispatch("Unknown historical reservation state")
        used = sum(v["reserved_or_charged_usd"] for v in state["runs"].values())
        if not math.isfinite(used):
            raise BudgetBlocked("Shared cumulative reservation is not finite")
        if not allow_block and (state.get("evaluation_block") or used > spec["inference_usd"] + 1e-12):
            raise BudgetBlocked("Shared evaluation ledger is blocked or over allowance")
        return state, spec["inference_usd"]

    def _entry(self, state):
        entry = state["runs"].get(self.key)
        if (not entry or entry.get("contract_sha256") != self.contract_sha or
                entry.get("evaluation_binding") != self.binding):
            raise BudgetBlocked("Shared run belongs to another immutable budget contract")
        return entry

    def __enter__(self):
        self.directory.mkdir(parents=True, exist_ok=True)
        spec = allowance(self.root)
        self.contract = {"task": "T78", "key": self.key, "recipe_sha256": spec["recipe_sha256"],
                         "ledger_directory": self.directory.relative_to(self.root).as_posix(),
                         "binding": self.binding, "price": self.price, "maximum_usd": self.maximum}
        if self.calibration_requests is not None:
            self.contract["request_sha256s"] = sorted(self.calibration_requests)
        self.contract_sha = canonical_hash(self.contract)
        path = self.directory / "evaluation-budget-contract.json"
        if path.exists():
            if read(path) != self.contract:
                raise BudgetBlocked("Immutable evaluation budget contract changed")
        else:
            write_once(path, self.contract)
        existed = self.local.path.exists()
        # Check existing ownership before CostBudget creates any local file.
        # Otherwise a failed first open could manufacture an empty ledger that
        # a retry mistakes for the original accounting history.
        with file_lock(self.shared.with_suffix(".lock")):
            state, _ = self._shared_state()
            if self.key in state["runs"]:
                self._entry(state)
                if not existed:
                    raise UncertainDispatch("Existing shared reservation has lost its local ledger")
        if existed:
            local = read(self.local.path)
            attempts = local.get("attempts")
            if not isinstance(attempts, list):
                raise BudgetBlocked("Invalid local dispatch ledger")
            known = set()
            for item in attempts:
                digest = _digest(item.get("request_sha256"), "Dispatch request")
                if digest in known:
                    raise UncertainDispatch("Duplicate historical dispatch reservation")
                known.add(digest)
                _amount(item.get("reserved_usd"), "Dispatch ceiling")
                _amount(item.get("charged_usd"), "Dispatch charge")
                if item.get("status") not in {"reserved_before_dispatch", "response_saved", "error_response_saved"}:
                    raise UncertainDispatch("Unknown local transaction state")
                if item["status"] == "reserved_before_dispatch":
                    self.uncertain.add(digest)
            if any(p.stem not in known for p in (self.directory / "responses").glob("*.json")):
                raise UncertainDispatch("Saved response lacks its original dispatch reservation")
        elif any((self.directory / "responses").glob("*.json")):
            raise UncertainDispatch("Saved responses have lost their dispatch ledger")
        try:
            self.local.__enter__()
            self.entered = True
            with file_lock(self.shared.with_suffix(".lock")):
                state, limit = self._shared_state()
                old = state["runs"].get(self.key)
                if old:
                    self._entry(state)
                    if not existed:
                        raise UncertainDispatch("Existing shared reservation has lost its local ledger")
                    if old["reserved_or_charged_usd"] + 1e-12 < self.local.spent():
                        raise BudgetBlocked("Shared allocation does not cover local recorded work")
                else:
                    if self.local.state["attempts"]:
                        raise UncertainDispatch("Existing local dispatches lack their shared reservation")
                    used = sum(v["reserved_or_charged_usd"] for v in state["runs"].values())
                    if used + self.maximum > limit + 1e-12:
                        raise BudgetBlocked("Cumulative T78 inference allowance would be exceeded")
                    state["runs"][self.key] = {"contract_sha256": self.contract_sha,
                        "evaluation_binding": self.binding, "reserved_or_charged_usd": self.maximum,
                        "status": "reserved", "at": stamp()}
                    _replace(self.shared, state)
        except BaseException:
            self.__exit__(None, None, None)
            raise
        return self

    def __exit__(self, *args):
        if self.entered:
            self.local.__exit__(*args)
            self.entered = False

    def _open(self):
        if not self.entered:
            raise BudgetBlocked("Evaluation budget must be open")

    def _request(self, request):
        if not isinstance(request, dict):
            raise BudgetBlocked("Request must be an immutable contract object")
        digest = canonical_hash(request)
        if self.calibration_requests is not None:
            # Existing validation envelopes must remain byte-for-byte compatible
            # with the freeze verifier. Their exact full hashes are instead
            # bound to the calibration/price/incarnation in the budget sidecar.
            if (digest not in self.calibration_requests
                    or request.get("incarnation_sha256") != self.binding["incarnation_sha256"]
                    or any(k in request for k in ("freeze_sha256", "calibration_sha256", "price_sha256"))):
                raise BudgetBlocked("Request differs from the exact predeclared calibration contracts")
        elif any(request.get(k) != v for k, v in self.binding.items()):
            raise BudgetBlocked("Request freeze, incarnation or price differs from budget")
        if (not isinstance(request.get("messages"), list) or not request["messages"] or
                type(request.get("options", {}).get("max_completion_tokens")) is not int or
                not 1 <= request["options"]["max_completion_tokens"] <= 32768):
            raise BudgetBlocked("Request needs messages and a bounded completion-token cap")
        return digest

    def reserve(self, request):
        self._open()
        digest = self._request(request)
        with self.mutex, file_lock(self.shared.with_suffix(".lock")):
            state, _ = self._shared_state()
            entry = self._entry(state)
            if self.uncertain:
                raise UncertainDispatch("Unresolved historical dispatch; reconcile before any further request")
            prior = next((x for x in self.local.state["attempts"] if x["request_sha256"] == digest), None)
            if prior:
                if prior["status"] == "reserved_before_dispatch":
                    raise UncertainDispatch("Reservation might already have been dispatched; never retry it")
                self._response(digest, prior)
                return Ticket(digest, prior["id"], True)
            if entry["status"] != "reserved" or entry["reserved_or_charged_usd"] != self.maximum:
                raise BudgetBlocked("Completed or reduced run allocation cannot admit another dispatch")
            attempt = self.local.reserve(request)
            return Ticket(digest, attempt, False)

    def _response(self, digest, attempt):
        envelope = read(self.directory / "responses" / (digest + ".json"))
        response = envelope.get("response")
        if (envelope.get("request_sha256") != digest or self._request(envelope.get("contract", {})) != digest or
                not isinstance(response, dict) or envelope.get("response_sha256") != canonical_hash(response) or
                response.get("_budget_attempt_id") != attempt["id"]):
            raise BudgetBlocked("Saved response does not match its exact dispatch reservation")
        recorded = attempt.get("evaluation_response_sha256")
        if recorded is not None and recorded != envelope["response_sha256"]:
            raise BudgetBlocked("Previously settled response changed")
        return response

    def settle(self, request_sha256):
        self._open()
        with self.mutex, file_lock(self.shared.with_suffix(".lock")):
            state, _ = self._shared_state(allow_block=True)
            entry = self._entry(state)
            item = next((x for x in self.local.state["attempts"] if x["request_sha256"] == request_sha256), None)
            if item is None:
                raise UncertainDispatch("No dispatch reservation to settle")
            response = self._response(request_sha256, item)
            response_sha = canonical_hash(response)
            if item.get("evaluation_response_sha256") == response_sha and item["status"] != "reserved_before_dispatch":
                return item["charged_usd"]
            # Write-ahead intent is the global stop if either following write
            # fails or the process ends. Never silently recover this multi-file
            # transaction; an owner must reconcile it with all writers stopped.
            state["pending_transaction"] = {"kind": "evaluation_settlement", "run_key": self.key,
                "request_sha256": request_sha256, "response_sha256": response_sha,
                "local_ledger_sha256_before": hashlib.sha256(self.local.path.read_bytes()).hexdigest(),
                "at": stamp()}
            _replace(self.shared, state)
            cost = _amount(self.local.actual(response, item["reserved_usd"]), "Observed response charge")
            revised = deepcopy(self.local.state)
            revised_item = next(x for x in revised["attempts"] if x["id"] == item["id"])
            revised_item.update(charged_usd=cost, evaluation_response_sha256=response_sha,
                status="error_response_saved" if response.get("error") is not None else "response_saved",
                settled_at=stamp())
            total = sum(x["charged_usd"] for x in revised["attempts"])
            _amount(total, "Observed run charge")
            _replace(self.local.path, revised)
            self.local.state = revised
            if cost > item["reserved_usd"] + 1e-12 or total > self.maximum + 1e-12:
                entry["reserved_or_charged_usd"] = max(entry["reserved_or_charged_usd"], total)
                state["evaluation_block"] = {"reason": "observed_usage_exceeded_reservation",
                    "run_key": self.key, "request_sha256": request_sha256, "at": stamp(),
                    "recorded_local_usd": total}
                del state["pending_transaction"]
                _replace(self.shared, state)
                raise BudgetBlocked("Observed usage exceeded reservation; shared evaluation stopped")
            del state["pending_transaction"]
            _replace(self.shared, state)
            self.uncertain.discard(request_sha256)
            return cost

    def complete(self):
        self._open()
        with self.mutex, file_lock(self.shared.with_suffix(".lock")):
            state, _ = self._shared_state()
            entry = self._entry(state)
            if self.uncertain or any(x["status"] == "reserved_before_dispatch" for x in self.local.state["attempts"]):
                raise UncertainDispatch("Unknown dispatch charges prevent completion or release")
            for item in self.local.state["attempts"]:
                self._response(item["request_sha256"], item)
            entry.update(reserved_or_charged_usd=self.local.spent(), status="complete", at=stamp())
            _replace(self.shared, state)
            return self.local.report()
