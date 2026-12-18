"""O67 (T107/T109): opt-in 1,800-second startup grace for T107-owned round3 hosts.

Prospective operational amendment after J1904 measured 771 s of owner
reconstruction against the 300-second START_GRACE. measurement_host.py stays
byte-identical because committed T107 continuation registrations pin its
hash (validation_resume.prepare_t107); editing it made every T107
continuation fail to reconstruct (J1926). The amendment therefore wraps
measurement_host.startup_grace in-process. Only a spec with role round3,
execution_owner T107 and exactly int 1800 gets the new grace; every other
spec goes through the unchanged original, so proof, sealing, selection,
lifetime, scoring and gates are untouched.

Every process that prepares, guards, owns, plans or captures an O67 host
must enter through this module:
  python -B -m labs.round3.o67_grace measurement_host guard|run ...
  python -B -m labs.round3.o67_grace heldout_capture capture|report ...
In-process callers use install() before touching measurement_host.

T109 amendment (after J1933): the owner's poll loop takes the brief "state"
lock without waiting, so one collision with the guard's own state check
raised ProcessLockBusy and ended the run (host deleted at 16:57 UTC, no
capture). install() therefore also lets only the "state" lock wait up to
STATE_LOCK_PATIENCE_SECONDS. Every other lock (host, guard, admission,
cleanup) keeps its non-blocking contention semantics.

T109 amendment (after J1956): the guard treats any failure of the AgentBus
stop-switch check as "disabled". One failed check at 19:25:56 UTC (the
switch was enabled before and after) stopped the o67r3 guard before the
owner admitted, so nothing was created and nothing was captured. install()
therefore retries a failed check for up to STOP_SWITCH_PATIENCE_SECONDS and
re-raises the last failure, so a real disable still stops the guard within
the guard heartbeat budget (HEARTBEAT_MAX_AGE).
"""
from contextlib import ExitStack, contextmanager
import hashlib
import importlib
from pathlib import Path
import sys
import time

from . import measurement_host

ROUND3_START_GRACE = 1800
STATE_LOCK_PATIENCE_SECONDS = 30
STATE_LOCK_RETRY_SECONDS = 0.25
STOP_SWITCH_PATIENCE_SECONDS = 45
STOP_SWITCH_RETRY_SECONDS = 5
ENTRY_MODULES = ("measurement_host", "heldout_capture")
_original = measurement_host.startup_grace
_original_process_lock = measurement_host.process_lock
_original_enabled = measurement_host.enabled


def enabled(root=None):
    deadline = time.monotonic() + STOP_SWITCH_PATIENCE_SECONDS
    while True:
        try:
            return _original_enabled(root)
        except BaseException:
            if time.monotonic() >= deadline:
                raise
            time.sleep(STOP_SWITCH_RETRY_SECONDS)


def startup_grace(spec):
    seconds = spec.get("startup_grace_seconds")
    if (type(seconds) is int and seconds == ROUND3_START_GRACE
            and spec.get("role") == "round3" and spec.get("execution_owner") == "T107"):
        return seconds
    return _original(spec)


@contextmanager
def process_lock(operation_id, lock_name, *, root=None):
    root = measurement_host.ROOT if root is None else root
    patience = STATE_LOCK_PATIENCE_SECONDS if lock_name == "state" else 0
    deadline = time.monotonic() + patience
    with ExitStack() as stack:
        while True:
            try:
                stack.enter_context(_original_process_lock(operation_id, lock_name, root=root))
                break
            except measurement_host.ProcessLockBusy:
                if time.monotonic() >= deadline:
                    raise
                time.sleep(STATE_LOCK_RETRY_SECONDS)
        yield


def install():
    """Bind the O67 grace, state-lock and stop-switch patience; return this source's SHA-256."""
    measurement_host.startup_grace = startup_grace
    measurement_host.process_lock = process_lock
    measurement_host.enabled = enabled
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in ENTRY_MODULES:
        raise SystemExit("usage: python -B -m labs.round3.o67_grace {measurement_host|heldout_capture} ...")
    install()
    module = importlib.import_module("labs.round3." + argv[0])
    sys.argv = ["labs.round3." + argv[0], *argv[1:]]
    module.main()


if __name__ == "__main__":
    main()
