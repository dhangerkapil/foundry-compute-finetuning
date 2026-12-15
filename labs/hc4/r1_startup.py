"""Fresh, bounded two-process preflight handshake for R1 calibration.

The unchanged full verifier runs independently in each process. Its wall
deadline is checked before and after it returns; the detached worker timeout
also bounds an operating-system read that never returns. No cloud admission
is possible after an expired preflight. A separate startup lock serializes
the guard's no-create retirement with the capture's first target create.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
import secrets
import time

from fsi_ft import managed


POLICY = {"protocol": "dual-preflight-v1", "preflight_timeout_seconds": 2700,
          "no_create_timeout_seconds": 900}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode()).hexdigest()


def stamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Startup timestamps must include a timezone")
    return parsed


def validate_policy(policy):
    if (not isinstance(policy, dict) or set(policy) != set(POLICY)
            or policy["protocol"] != POLICY["protocol"]
            or type(policy["preflight_timeout_seconds"]) is not int
            or not 1 <= policy["preflight_timeout_seconds"] <= 3600
            or type(policy["no_create_timeout_seconds"]) is not int
            or not 1 <= policy["no_create_timeout_seconds"] <= 900):
        raise ValueError("R1 startup needs a bounded dual-preflight policy")
    return policy


def read(path):
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if value.get("receipt_sha256") != digest({k: v for k, v in value.items() if k != "receipt_sha256"}):
        raise ValueError("Startup receipt changed")
    return value


def exclusive(path, value):
    value = {**value, "receipt_sha256": digest(value)}
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    return value


@contextmanager
def lock(out, *, sleep=time.sleep):
    """A process exit releases this OS lock; stale files never imply ownership."""
    stream = (Path(out) / "startup.lock").open("a+b")
    try:
        if stream.seek(0, os.SEEK_END) == 0:
            stream.write(b"0")
            stream.flush()
        while True:
            stream.seek(0)
            try:
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                sleep(.2)
        try:
            yield
        finally:
            stream.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
    finally:
        stream.close()


class Startup:
    def __init__(self, out, reg, role, *, clock=lambda: datetime.now(UTC), sleep=time.sleep, pid=None):
        if role not in {"guard", "capture"}:
            raise ValueError("Unknown startup participant")
        self.out, self.reg, self.role = Path(out), reg, role
        self.clock, self.sleep, self.pid = clock, sleep, os.getpid() if pid is None else pid
        self.policy = validate_policy(reg["startup_policy"])
        self.identity = {"registration_sha256": reg["registration_sha256"],
                         "source_bundle_sha256": digest(reg["source_sha256"]),
                         "policy_sha256": digest(self.policy)}
        with lock(self.out, sleep=sleep):
            for name in ("guard-result.json", "capture-claim.json", "guard-claim.json", "lifecycle.json", "proposer-lifecycle.json"):
                if (self.out / name).exists():
                    raise ValueError("Startup cannot reuse a prior cloud or guard operation")
            if any(self.out.rglob("*.intent.json")):
                raise ValueError("Startup cannot reuse a prior operation intent")
            state_path = self.out / "startup-window.json"
            if not state_path.exists():
                now = clock()
                exclusive(state_path, {**self.identity, "started_at": now.isoformat(),
                    "preflight_deadline": (now + timedelta(seconds=self.policy["preflight_timeout_seconds"])).isoformat()})
            self.window = self.bound(state_path)
            if stamp(self.window["preflight_deadline"]) != stamp(self.window["started_at"]) + timedelta(seconds=self.policy["preflight_timeout_seconds"]):
                raise ValueError("Startup deadline differs from the registered policy")
            self.check_preflight()
            self.claim = exclusive(self.out / (role + "-preflight-claim.json"), {**self.identity,
                "role": role, "pid": self.pid, "nonce": secrets.token_hex(16), "at": clock().isoformat()})
        self.progress("verification_started")

    def bound(self, path):
        value = read(path)
        if any(value.get(k) != v for k, v in self.identity.items()):
            raise ValueError("Startup receipt belongs to another registration or source")
        return value

    def check_stopped(self):
        if (self.out / "guard-result.json").exists():
            raise ValueError("Independent guard has already stopped")
        if any((self.out / (role + "-preflight-failed.json")).exists() for role in ("guard", "capture")):
            raise ValueError("A preflight participant failed; register a fresh successor")

    def check_preflight(self):
        self.check_stopped()
        current = self.bound(self.out / "startup-window.json")
        if current != self.window:
            raise ValueError("The startup window changed")
        if not stamp(current["started_at"]) <= self.clock() < stamp(current["preflight_deadline"]):
            raise TimeoutError("R1 preflight deadline expired before cloud admission")

    def progress(self, stage):
        self.check_preflight()
        managed.write_json(self.out / (self.role + "-preflight-progress.json"), {**self.identity,
            "role": self.role, "pid": self.pid, "claim_sha256": self.claim["receipt_sha256"],
            "stage": stage, "at": self.clock().isoformat(), "preflight_deadline": self.window["preflight_deadline"]})

    def failed(self, exc):
        path = self.out / (self.role + "-preflight-failed.json")
        if not path.exists():
            exclusive(path, {**self.identity, "role": self.role, "pid": self.pid,
                "claim_sha256": self.claim["receipt_sha256"], "at": self.clock().isoformat(),
                "error_type": type(exc).__name__, "cloud_admitted": False})

    def verified(self, reg):
        if reg != self.reg:
            raise ValueError("Registration changed during complete preflight")
        with lock(self.out, sleep=self.sleep):
            self.progress("verification_completed")
            exclusive(self.out / (self.role + "-verified-ready.json"), {**self.identity,
                "role": self.role, "pid": self.pid, "claim_sha256": self.claim["receipt_sha256"],
                "verified_at": self.clock().isoformat(), "verification": "full_independent_r1_verify"})

    def ready_pair(self):
        pair = {}
        for role in ("guard", "capture"):
            path = self.out / (role + "-verified-ready.json")
            if not path.exists():
                return None
            ready = self.bound(path)
            claim = self.bound(self.out / (role + "-preflight-claim.json"))
            if (ready.get("role") != role or claim.get("role") != role
                    or ready.get("pid") != claim.get("pid") or type(ready.get("pid")) is not int
                    or ready.get("claim_sha256") != claim["receipt_sha256"]
                    or ready.get("verification") != "full_independent_r1_verify"
                    or not stamp(self.window["started_at"]) <= stamp(claim["at"]) <= stamp(ready["verified_at"]) < stamp(self.window["preflight_deadline"])):
                raise ValueError("Readiness does not bind a complete independent preflight")
            pair[role] = ready
        if pair["guard"]["pid"] == pair["capture"]["pid"]:
            raise ValueError("Capture and guard must be separate processes")
        if pair[self.role]["claim_sha256"] != self.claim["receipt_sha256"] or pair[self.role]["pid"] != self.pid:
            raise ValueError("Readiness belongs to another process incarnation")
        return pair

    def guard_ready(self):
        """Validate the one window opened by the guard after both full verifiers."""
        self.check_stopped()
        pair = self.ready_pair()
        if pair is None:
            raise ValueError("Both complete preflights are required")
        value = self.bound(self.out / "guard-ready.json")
        if (value.get("guard_pid") != pair["guard"]["pid"]
                or value.get("ready_sha256") != {role: row["receipt_sha256"] for role, row in pair.items()}
                or not max(stamp(row["verified_at"]) for row in pair.values()) <= stamp(value["armed_at"]) < stamp(self.window["preflight_deadline"])
                or stamp(value["create_before"]) != stamp(value["armed_at"]) + timedelta(seconds=self.policy["no_create_timeout_seconds"])):
            raise ValueError("Guard readiness or no-create window changed")
        return value

    def wait_ready(self, enabled):
        while True:
            with lock(self.out, sleep=self.sleep):
                self.check_preflight()
                if not enabled():
                    raise RuntimeError("AgentBus disabled during R1 preflight")
                pair = self.ready_pair()
                if pair and self.role == "guard" and not (self.out / "guard-ready.json").exists():
                    now = self.clock()
                    exclusive(self.out / "guard-claim.json", {**self.identity, "pid": self.pid,
                        "at": now.isoformat(), "startup_claim_sha256": self.claim["receipt_sha256"]})
                    exclusive(self.out / "guard-ready.json", {**self.identity, "guard_pid": self.pid,
                        "ready_sha256": {role: row["receipt_sha256"] for role, row in pair.items()},
                        "armed_at": now.isoformat(),
                        "create_before": (now + timedelta(seconds=self.policy["no_create_timeout_seconds"])).isoformat()})
                    self.heartbeat()
                if (self.out / "guard-ready.json").exists():
                    return self.guard_ready()
            self.sleep(2)

    def heartbeat(self):
        managed.write_json(self.out / "guard-heartbeat.json", {"at": self.clock().isoformat(), "pid": self.pid,
            "registration_sha256": self.reg["registration_sha256"], "status": "watching",
            "startup_claim_sha256": self.claim["receipt_sha256"]})

    @contextmanager
    def create_admission(self, require_guard, enabled):
        """Hold through create_target, which journals delete_by before its PUT."""
        with lock(self.out, sleep=self.sleep):
            ready = self.guard_ready()
            if self.role != "capture" or self.clock() >= stamp(ready["create_before"]):
                raise TimeoutError("R1 no-create admission window expired")
            if not enabled():
                raise RuntimeError("AgentBus disabled before R1 create")
            require_guard()
            beat = json.loads((self.out / "guard-heartbeat.json").read_text(encoding="utf-8"))
            pair = self.ready_pair()
            if (beat.get("pid") != pair["guard"]["pid"]
                    or beat.get("startup_claim_sha256") != pair["guard"]["claim_sha256"]):
                raise ValueError("Guard heartbeat belongs to another startup")
            if self.clock() >= stamp(ready["create_before"]):
                raise TimeoutError("R1 no-create admission window expired")
            exclusive(self.out / "startup-create-admission.json", {**self.identity, "pid": self.pid,
                "at": self.clock().isoformat(), "guard_ready_sha256": ready["receipt_sha256"]})
            yield

    def retire_without_create(self, enabled):
        """Recheck the lifecycle under the same lock held through create admission."""
        with lock(self.out, sleep=self.sleep):
            ready = self.guard_ready()
            path = self.out / "lifecycle.json"
            life = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
            if life.get("delete_by"):
                return None
            if self.clock() >= stamp(ready["create_before"]) or not enabled:
                return exclusive(self.out / "guard-result.json", {"status": "no_target_create",
                    "at": self.clock().isoformat(), "reason": "startup_window_expired" if enabled else "disabled",
                    **self.identity})
            return None
