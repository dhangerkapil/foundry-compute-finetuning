"""Finite HC4 training orchestration with explicit, injected service boundaries.

This library has no live client, CLI, lease implementation or process launcher.
The caller must provide the reviewed registration verifier, actual transport
identity, live lease/guard checks and bounded service callbacks. These controls
are not an independently runnable training entrypoint. The independent guard
uses the same immutable journal after a submitter exits; mutations never retry.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import UTC, datetime, timedelta
import hashlib
import json
import math
import os
from pathlib import Path
import re
import time
import uuid

from fsi_ft.gates import require_billable
from labs.hc4 import r0, training_journal as journal, training_transport as transport


POLICY = {"lifetime_seconds": 1375 * 60, "cancel_reserve_seconds": 30 * 60,
          "admission_seconds": 20 * 60}
SLOTS = {1: ("banking77", "sft", "secondary"), 5: ("b-code", "sft", "primary"),
         7: ("b-code", "rft", "primary")}
RECIPES = {"sft": {"batch_size": 1, "n_epochs": 1, "learning_rate_multiplier": 0.3},
           "rft": {"batch_size": 1, "n_epochs": 1, "compute_multiplier": 1, "eval_samples": 1}}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _now():
    return datetime.now(UTC)


def _hash(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _path(root, value):
    _require(isinstance(value, (str, Path)), "Expected a repository path")
    candidate = (root / value).resolve()
    _require(candidate.is_relative_to(root), "Training path left the source snapshot")
    return candidate


def _read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=journal._unique)


def validate_registration(registration):
    """Structural checks supplement, never replace, the independent verifier."""
    reg = deepcopy(journal.reject_rehearsal(registration))
    _require(type(reg.get("schema_version")) is int and reg.get("schema_version") == 1 and reg.get("task") == "T90"
             and reg.get("stage") == "training-runtime" and reg.get("execution_enabled") is False,
             "Expected an execution-disabled HC4 training registration")
    _require(reg.get("registration_sha256") == r0.canonical_hash(
        {key: value for key, value in reg.items() if key != "registration_sha256"}), "Registration hash changed")
    journal._id(reg.get("attempt_id"))
    slot = reg.get("adapter_slot")
    _require(type(slot) is int and slot in SLOTS
             and (reg.get("pack"), reg.get("rung"), reg.get("resource_alias")) == SLOTS[slot],
             "Only the fixed Q113 slot/resource mapping is admissible")
    _require(reg.get("policy") == POLICY, "Q113 lifetime and admission policy changed")
    resources = reg.get("resources", {})
    _require(set(resources) == {"primary", "secondary"}, "Both exact resources are required")
    for alias, resource in resources.items():
        _require(resource.get("alias") == alias and resource.get("route") == "project"
                 and resource.get("api_version") == "v1" and resource.get("token_scope") == "https://ai.azure.com/.default"
                 and all(_hash(resource.get(key)) for key in ("account_sha256", "project_sha256", "actual_base_url_sha256")),
                 "Incomplete project resource binding")
    _require(resources["primary"]["account_sha256"] != resources["secondary"]["account_sha256"]
             and resources["primary"]["actual_base_url_sha256"] != resources["secondary"]["actual_base_url_sha256"],
             "Training resources must be distinct")
    payload = reg.get("payload", {})
    _require(isinstance(payload.get("path"), str) and _hash(payload.get("file_sha256"))
             and _hash(payload.get("manifest_sha256")), "Verified payload reference is required")
    sources = reg.get("source_sha256")
    _require(isinstance(sources, dict) and {"labs/hc4/training_runtime.py", "labs/hc4/training_journal.py", "labs/hc4/training_transport.py"} <= set(sources)
             and all(isinstance(path, str) and _hash(digest) for path, digest in sources.items()),
             "Runtime and all used sources must be registered")
    request = reg.get("request_template", {})
    _require(set(request) == {"model", "suffix", "method", "extra_body"}
             and request.get("model") == "gpt-oss-120b"
             and request.get("extra_body") == {"trainingType": "GlobalStandard"},
             "An exact Global HC4 request template is required")
    journal._id(request.get("suffix"))
    _require(request["suffix"].startswith("fsi-hc4-"), "Use an HC4-owned unique suffix")
    kind = "supervised" if reg["rung"] == "sft" else "reinforcement"
    method = request.get("method", {})
    _require(set(method) == {"type", kind} and method.get("type") == kind, "Training method changed")
    body = method[kind]
    _require(isinstance(body, dict) and set(body) == ({"hyperparameters"} if kind == "supervised" else {"hyperparameters", "grader"})
             and body.get("hyperparameters") == RECIPES[reg["rung"]]
             and all(type(value) in (int, float) for value in body["hyperparameters"].values())
             and all(type(body["hyperparameters"][key]) is int for key in {"batch_size", "n_epochs", "eval_samples"} & body["hyperparameters"].keys()),
             "Only the explicit Q113 first recipe is admissible")
    if kind == "reinforcement":
        grader = body["grader"]
        _require(isinstance(grader, dict) and grader.get("type") == "python"
                 and isinstance(grader.get("source"), str) and bool(grader["source"])
                 and set(grader).issubset({"type", "source", "name"}), "Exact native Python grader is required")
    return reg


class TrainingRuntime:
    """One fresh submission and one independent finite guard per registration.

    ``verify_registration(path, root=...)`` must reproduce the registration,
    including payload, resource and exact-route grader proofs. The two live
    admission callbacks are deliberately mandatory: ``check_lease(resource,
    registration)`` must return an owned unexpired lease receipt, and
    ``check_guard(ready_receipt)`` must independently verify that exact process.
    No callback is supplied by default and a stored ready file alone is not
    evidence of a live guard. Callbacks and their HTTP clients need hard total
    time bounds in the eventual external worker, not just socket timeouts.
    """

    def __init__(self, directory, *, root, verify_registration, now=_now, monotonic=time.monotonic, enabled=None):
        self.root = Path(root).resolve()
        self.directory = _path(self.root, directory)
        _require(self.directory.is_relative_to(self.root / "outputs") and self.directory != self.root / "outputs",
                 "Training runtime belongs under the source snapshot outputs")
        _require(callable(verify_registration), "An independent registration verifier is required")
        self.verify_registration, self.now, self.monotonic = verify_registration, now, monotonic
        self.enabled = enabled or (lambda: r0.enabled(root=self.root))
        self.registration_path = self.directory / "registration.json"
        self.reg = validate_registration(_read_json(self.registration_path))
        self.reg_file_sha256 = r0.sha(self.registration_path)
        self.journal = self.directory / "journal"
        self.identity = {"registration_sha256": self.reg["registration_sha256"], "attempt_id": self.reg["attempt_id"]}
        self._local_window = None

    def _verify(self):
        _require(self.verify_registration(self.registration_path, root=self.root) == self.reg,
                 "Independent registration verification changed")
        self._bindings()

    def _bindings(self):
        _require(r0.sha(self.registration_path) == self.reg_file_sha256, "Registration file changed")
        for relative, digest in self.reg["source_sha256"].items():
            _require(r0.sha(_path(self.root, relative)) == digest, "Registered runtime source changed")
        for module_path, module_file in (("labs/hc4/training_runtime.py", __file__),
                ("labs/hc4/training_journal.py", journal.__file__), ("labs/hc4/training_transport.py", transport.__file__)):
            _require(r0.sha(module_file) == self.reg["source_sha256"][module_path], "Loaded runtime helper differs from the registered source")
        ref = self.reg["payload"]
        path = _path(self.root, ref["path"])
        _require(r0.sha(path) == ref["file_sha256"], "Payload manifest file changed")
        manifest = _read_json(path)
        _require(manifest.get("manifest_sha256") == ref["manifest_sha256"] == r0.canonical_hash(
            {key: value for key, value in manifest.items() if key != "manifest_sha256"}), "Payload manifest hash changed")
        _require(manifest.get("adapter_slot") == self.reg["adapter_slot"]
                 and manifest.get("pack") == self.reg["pack"] and manifest.get("rung") == self.reg["rung"]
                 and manifest.get("resource_alias") == self.reg["resource_alias"]
                 and manifest.get("hyperparameters") == RECIPES[self.reg["rung"]]
                 and set(manifest.get("files", {})) == {"train", "validation"}, "Payload identity changed")
        for entry in manifest["files"].values():
            for artifact in (entry, entry["row_map"]):
                _require(r0.sha(_path(self.root, artifact["path"])) == artifact["sha256"], "Prepared payload bytes changed")
        return manifest

    def _read(self, name):
        value = journal._read(self.directory / name)
        _require(all(value.get(key) == item for key, item in self.identity.items()), "Runtime receipt belongs to another attempt")
        return value

    def _write(self, name, value):
        return journal._write(self.directory / name, {**self.identity, **value})

    def _arm(self):
        arm = self._read("armed.json")
        began = transport.timestamp(arm["armed_at"])
        _require(arm.get("policy") == POLICY and arm.get("registration_file_sha256") == self.reg_file_sha256
                 and transport.timestamp(arm["admit_until"]) == began + timedelta(seconds=POLICY["admission_seconds"])
                 and transport.timestamp(arm["ends_at"]) == began + timedelta(seconds=POLICY["lifetime_seconds"])
                 and transport.timestamp(arm["cancel_at"]) == began + timedelta(seconds=POLICY["lifetime_seconds"] - POLICY["cancel_reserve_seconds"]),
                 "Immutable training lifetime changed")
        return arm

    def arm(self, *, before_arm=None):
        """Verify before arming; a second arm never rebases the lifetime."""
        self._verify()
        _require(self.enabled() is True, "Coordinator disabled before arming")
        with journal._lock(self.directory / "control"):
            _require(not (self.directory / "armed.json").exists() and not self.journal.exists(), "Training attempt is already armed or used")
            if before_arm is not None:
                _require(callable(before_arm), "Final pre-arm check must be callable")
                # A preflight retirement uses this same OS lock. Expensive
                # verification stays above it; this callback checks metadata.
                before_arm()
            now = self.now()
            transport.timestamp(now)
            value = self._write("armed.json", {"armed_at": now.isoformat(), "policy": POLICY,
                "admit_until": (now + timedelta(seconds=POLICY["admission_seconds"])).isoformat(),
                "cancel_at": (now + timedelta(seconds=POLICY["lifetime_seconds"] - POLICY["cancel_reserve_seconds"])).isoformat(),
                "ends_at": (now + timedelta(seconds=POLICY["lifetime_seconds"])).isoformat(),
                "registration_file_sha256": self.reg_file_sha256})
            self._local_window = (now, self.monotonic())
            return value

    def guard_ready(self, *, process_identity):
        """Called by the independent guard after its own full verification."""
        self._verify()
        _require(isinstance(process_identity, dict) and set(process_identity) == {"pid", "started_at"}
                 and type(process_identity["pid"]) is int and process_identity["pid"] > 0,
                 "Exact independent guard process identity is required")
        transport.timestamp(process_identity["started_at"])
        with journal._lock(self.directory / "control"):
            arm = self._arm()
            now = self._time(arm)
            _require(now < transport.timestamp(arm["admit_until"]), "Guard admission already expired")
            _require(not (self.directory / "terminal.json").exists(), "Guard already retired")
            return self._write("guard-ready.json", {"at": now.isoformat(), "armed_sha256": arm["receipt_sha256"],
                "process": deepcopy(process_identity), "nonce": uuid.uuid4().hex})

    def _time(self, arm):
        now = transport.timestamp(self.now())
        armed = transport.timestamp(arm["armed_at"])
        _require(now >= armed, "Clock moved before the immutable arming time")
        if self._local_window is None:
            self._local_window = (now, self.monotonic())
        first, tick = self._local_window
        # A backwards wall clock cannot lengthen this process's admission.
        return max(now, first + timedelta(seconds=max(0, self.monotonic() - tick)))

    def actual_transport(self):
        resource = self.reg["resources"][self.reg["resource_alias"]]
        return {"resource_sha256": resource["account_sha256"], "actual_base_url_sha256": resource["actual_base_url_sha256"],
                "route": "project", "scope": resource["token_scope"], "api_version": "v1"}

    def _guard(self, check_guard, arm):
        ready = self._read("guard-ready.json")
        _require(ready.get("armed_sha256") == arm["receipt_sha256"]
                 and transport.timestamp(arm["armed_at"]) <= transport.timestamp(ready["at"]) < transport.timestamp(arm["admit_until"]),
                 "Guard readiness differs from the armed lifetime")
        _require(callable(check_guard) and check_guard(deepcopy(ready)) is True, "Independent guard is not proven live")
        return ready

    def _validate_lease(self, receipt, now):
        resource = self.reg["resources"][self.reg["resource_alias"]]
        _require(isinstance(receipt, dict) and receipt.get("held") is True and receipt.get("resource") == resource
                 and all(receipt.get(key) == value for key, value in self.identity.items())
                 and transport.timestamp(receipt["observed_at"]) <= now < transport.timestamp(receipt["valid_until"])
                 and (now - transport.timestamp(receipt["observed_at"])).total_seconds() <= 60,
                 "Submission lease is missing, stale, expired or foreign")
        return receipt

    def _lease(self, check_lease, now):
        resource = self.reg["resources"][self.reg["resource_alias"]]
        _require(callable(check_lease), "A live resource-lease verifier is required")
        receipt = check_lease(deepcopy(resource), deepcopy(self.reg))
        # A blocked lease check cannot validate its receipt against an old clock.
        return self._validate_lease(receipt, max(now, self._time(self._arm())))

    def _peer_contract(self, value, *, require_terminal=False):
        _require(isinstance(value, dict) and isinstance(value.get("runtime_evidence"), dict),
                 "Peer work requires an accepted journal, not an asserted contract")
        evidence = value["runtime_evidence"]
        peer = TrainingRuntime(evidence.get("directory"), root=self.root,
            verify_registration=self.verify_registration, now=self.now, monotonic=self.monotonic, enabled=self.enabled)
        reproduced = peer.owned_job_contract()
        _require(reproduced == value, "Peer owned-job evidence changed")
        if require_terminal:
            _require(reproduced["adapter_slot"] == 5 and "terminal_file_sha256" in reproduced["runtime_evidence"],
                     "Slot 7 requires slot 5's original terminal receipt")
        return reproduced

    def _peers(self, owned_jobs, slot5_terminal):
        _require(owned_jobs is None or isinstance(owned_jobs, dict), "Peer jobs must map exact resource aliases")
        jobs = {alias: self._peer_contract(value) for alias, value in (owned_jobs or {}).items()}
        terminal = self._peer_contract(slot5_terminal, require_terminal=True) if slot5_terminal is not None else None
        return jobs, terminal

    def _queue_snapshot(self, queues, arm):
        """Resolve a bounded GET callback only after expensive peer verification."""
        _require(self.enabled() is True, "Coordinator disabled for queue capture")
        _require(self._time(arm) < transport.timestamp(arm["admit_until"]),
                 "Peer verification exceeded training admission")
        snapshot = queues() if callable(queues) else queues
        _require(isinstance(snapshot, dict), "Queue capture must return a complete snapshot object")
        _require(self.enabled() is True, "Coordinator disabled during queue capture")
        _require(self._time(arm) < transport.timestamp(arm["admit_until"]),
                 "Queue capture exceeded training admission")
        return deepcopy(snapshot)

    def authorize(self, queues, *, check_lease, check_guard, execute=False, approve_billable=False,
                  owned_jobs=None, slot5_terminal=None):
        """Record G7 and queue/lease admission before the first upload.

        Peer contracts are independently reconstructed from their original
        registration and accepted journal; hand-built assertions do not pass.
        ``queues`` may be a snapshot dict or a bounded GET-only callback. The
        callback runs once after peer verification, before freshness checks.
        """
        require_billable(execute=execute, approve_billable=approve_billable)
        self._bindings()
        with journal._lock(self.directory / "control"):
            arm = self._arm()
            now = self._time(arm)
            _require(now < transport.timestamp(arm["admit_until"]) and not (self.directory / "terminal.json").exists()
                     and not (self.directory / "coordinator-disabled.json").exists(), "Training admission expired or guard retired")
            ready = self._guard(check_guard, arm)
            lease = self._lease(check_lease, now)
            owned_jobs, slot5_terminal = self._peers(owned_jobs, slot5_terminal)
            snapshot = self._queue_snapshot(queues, arm)
            now = self._time(arm)
            _require(now < transport.timestamp(arm["admit_until"]), "Peer verification exceeded training admission")
            ready = self._guard(check_guard, arm)
            lease = self._lease(check_lease, now)
            now = self._time(arm)
            _require(now < transport.timestamp(arm["admit_until"]), "Admission checks exceeded training admission")
            self._validate_lease(lease, now)
            decision = transport.admit_slot(self.reg["adapter_slot"], snapshot, self.reg["resources"],
                now=now, max_age_seconds=60, owned_jobs=owned_jobs, slot5_terminal=slot5_terminal)
            return self._write("admission.json", {"at": now.isoformat(), "armed_sha256": arm["receipt_sha256"],
                "guard_ready_sha256": ready["receipt_sha256"], "lease": lease, "queues": snapshot,
                "queue_decision": decision, "G7": {"execute": True, "approve_billable": True}})

    def _before_mutation(self, kind, actual_transport, check_lease, check_guard, final_local_check=None):
        _require(self.enabled() is True, "Coordinator disabled for upload/create")
        self._bindings()
        arm = self._arm()
        now = self._time(arm)
        _require(now < transport.timestamp(arm["admit_until"]) and not (self.directory / "terminal.json").exists()
                 and not (self.directory / "coordinator-disabled.json").exists(), "Upload/create admission expired or guard retired")
        admission = self._read("admission.json")
        _require(admission.get("armed_sha256") == arm["receipt_sha256"]
                 and admission.get("G7") == {"execute": True, "approve_billable": True}, "G7 or admission lifetime differs")
        ready = self._guard(check_guard, arm)
        _require(admission.get("guard_ready_sha256") == ready["receipt_sha256"], "Independent guard identity changed")
        lease = self._lease(check_lease, now)
        _require(actual_transport == self.actual_transport(), "Actual mutation resource or project route changed")
        _require(kind in {"upload_train", "upload_validation", "create_job"}, "Unsupported admission operation")
        _require(self.enabled() is True, "Coordinator disabled during upload/create admission")
        if final_local_check is not None:
            _require(callable(final_local_check), "Final local admission check must be callable")
            final_local_check()
        now = self._time(arm)
        _require(now < transport.timestamp(arm["admit_until"]) and not (self.directory / "terminal.json").exists(),
                 "Upload/create admission expired during live checks")
        self._validate_lease(lease, now)

    def _binding(self, kind, request):
        return journal.bind(attempt_id=self.reg["attempt_id"], operation_id=kind, kind=kind,
            registration_sha256=self.reg["registration_sha256"], actual_transport=self.actual_transport(), request=request)

    def upload(self, split, mutation, *, actual_transport, check_lease, check_guard, final_local_check=None):
        """Journal one upload. Callback receives request, bytes and pre-send check.

        The transport must call ``before_send`` after token acquisition and at
        its actual HTTP-send boundary. SDK retries and redirects must be off.
        """
        _require(split in {"train", "validation"} and callable(mutation), "Expected one prepared split and an upload boundary")
        kind = "upload_" + split
        with journal._lock(self.directory / "control"):
            self._before_mutation(kind, actual_transport, check_lease, check_guard, final_local_check)
            manifest = self._bindings()
            path = _path(self.root, manifest["files"][split]["path"])
            raw = path.read_bytes()
            _require(hashlib.sha256(raw).hexdigest() == manifest["files"][split]["sha256"],
                     "Actual upload buffer differs from the frozen payload")
            request = {"filename": path.name, "purpose": "fine-tune", "bytes": len(raw), "content_sha256": hashlib.sha256(raw).hexdigest()}
            journal._reconciliation_schema(kind, request)
            binding = self._binding(kind, request)
            self._write(kind + "-request.json", {"request": request, "binding": binding})
            def before_send():
                self._before_mutation(kind, actual_transport, check_lease, check_guard, final_local_check)
            return journal.dispatch(self.journal, binding, request, actual_transport,
                lambda value: mutation(value, raw, before_send), clock=self.now)

    def verify_upload(self, split, observation):
        """Record raw metadata plus downloaded bytes before using an upload ID."""
        _require(split in {"train", "validation"}, "Unknown upload split")
        kind = "upload_" + split
        request = self._read(kind + "-request.json")
        binding = self._binding(kind, request["request"])
        _require(binding == request["binding"], "Upload request binding changed")
        proof = journal.reconcile(self.journal, binding, request["request"], self.actual_transport(),
            reconciliation_id="verify-" + uuid.uuid4().hex, observations=[observation], enumeration_complete=True, clock=self.now)
        _require(proof["status"] == "resolved", "Uploaded bytes are not independently established")
        with journal._lock(self.directory / "control"):
            return self._write(kind + "-verified.json", {"proof": proof, "binding": binding})

    def _file_id(self, split):
        kind = "upload_" + split
        request = self._read(kind + "-request.json")
        binding = self._binding(kind, request["request"])
        _require(binding == request["binding"], "Upload request drifted")
        proof = self._read(kind + "-verified.json")
        _require(proof.get("binding") == binding and proof["proof"].get("status") == "resolved", "Upload has no exact byte proof")
        retained = proof["proof"]
        _require(retained.get("receipt_sha256") == journal.digest({key: value for key, value in retained.items() if key != "receipt_sha256"}), "Upload proof changed")
        intent = journal._stored_intent(self.journal, kind)
        _require(retained.get("intent_sha256") == intent["receipt_sha256"] and retained.get("binding_sha256") == binding["binding_sha256"]
                 and retained.get("enumeration_complete") is True and len(retained.get("observations", [])) == 1, "Upload proof belongs to another mutation")
        observation = journal._verified_observation(kind, request["request"], self.actual_transport(), intent,
            retained["observations"][0], transport.timestamp(retained["at"]), retained=True)
        acknowledged = journal.accepted(self.journal, binding)
        _require(acknowledged["object_id"] == observation["object_id"], "Uploaded file identity changed")
        return acknowledged["object_id"]

    def create(self, mutation, *, actual_transport, check_lease, check_guard, queues,
               owned_jobs=None, slot5_terminal=None, final_local_check=None):
        """Dispatch once after rechecking complete fresh queues and both uploads.

        A bounded GET-only ``queues`` callback runs once after peer verification.
        The resulting snapshot is persisted and reused at the send boundary;
        token delays cannot silently refresh an already journalled operation.
        """
        _require(callable(mutation), "An exact create transport boundary is required")
        with journal._lock(self.directory / "control"):
            self._before_mutation("create_job", actual_transport, check_lease, check_guard, final_local_check)
            owned_jobs, slot5_terminal = self._peers(owned_jobs, slot5_terminal)
            snapshot = self._queue_snapshot(queues, self._arm())
            self._before_mutation("create_job", actual_transport, check_lease, check_guard, final_local_check)
            transport.admit_slot(self.reg["adapter_slot"], snapshot, self.reg["resources"],
                now=self._time(self._arm()), max_age_seconds=60, owned_jobs=owned_jobs, slot5_terminal=slot5_terminal)
            request = {**deepcopy(self.reg["request_template"]), "training_file": self._file_id("train"), "validation_file": self._file_id("validation")}
            journal._reconciliation_schema("create_job", request)
            binding = self._binding("create_job", request)
            self._write("create-request.json", {"request": request, "binding": binding, "queues": snapshot})
            def before_send():
                self._before_mutation("create_job", actual_transport, check_lease, check_guard, final_local_check)
                transport.admit_slot(self.reg["adapter_slot"], snapshot, self.reg["resources"],
                    now=self._time(self._arm()), max_age_seconds=60, owned_jobs=owned_jobs, slot5_terminal=slot5_terminal)
            accepted = journal.dispatch(self.journal, binding, request, actual_transport,
                lambda value: mutation(value, before_send), clock=self.now)
            self._accepted(accepted)
            return accepted

    def _job(self):
        request = self._read("create-request.json")
        binding = self._binding("create_job", request["request"])
        _require(request.get("binding") == binding and journal.read_binding(self.journal, "create_job") == binding,
                 "Create journal differs from the registered request")
        return request["request"], binding, journal.accepted(self.journal, binding)

    def _first_estimate(self, raw, *, observed_at, origin):
        # Derive from all retained observations, including one saved immediately
        # before a process exit that prevented writing first-estimate.json.
        _, _, accepted = self._job()
        initial = accepted.get("response")
        if initial is None:
            proof = journal._read(self.journal / "create_job" / accepted["reconciliation_file"])
            initial = proof["observations"][0]["response"]
        identity = transport.accepted_job_identity(initial)
        candidates = [(initial, accepted["at"], {"kind": "acceptance", "receipt_sha256": accepted["receipt_sha256"]})]
        observations = []
        for path in (self.directory / "observations").glob("*.json"):
            _require(re.fullmatch(r"[0-9a-f]{32}\.json", path.name) is not None, "Unexpected guard observation path")
            relative = path.relative_to(self.directory).as_posix()
            value = self._read(relative)
            _require(type(value.get("sequence")) is int and value["sequence"] > 0
                     and value.get("transport") == self.actual_transport(), "Guard observation sequence or route changed")
            transport.assert_owned_job(value["response"], identity)
            observations.append((value["sequence"], value, relative))
        observations.sort(key=lambda row: row[0])
        _require([row[0] for row in observations] == list(range(1, len(observations) + 1)),
                 "Guard observation history has a gap or duplicate sequence")
        prior = transport.timestamp(accepted["at"])
        for _, value, relative in observations:
            at = transport.timestamp(value["at"])
            _require(at >= prior, "Guard observation chronology changed")
            prior = at
            candidates.append((value["response"], value["at"], {"kind": "observation", "path": relative, "receipt_sha256": value["receipt_sha256"]}))
        chosen = next(((response, at, ref) for response, at, ref in candidates
                       if transport.job_view(response)["estimated_finish"] is not None), None)
        expected = None
        if chosen is not None:
            response, at, ref = chosen
            expected = {"job_id": response["id"], "estimated_finish": transport.job_view(response)["estimated_finish"],
                        "observed_at": at, "observation_sha256": journal.digest(response), "origin": ref}
        if (self.directory / "first-estimate.json").exists():
            first = self._read("first-estimate.json")
            unsigned = {key: value for key, value in first.items() if key not in {*self.identity, "receipt_sha256"}}
            _require(expected is not None and unsigned == expected,
                     "First service estimate differs from its original raw receipt history")
            return first
        return self._write("first-estimate.json", expected) if expected is not None else None

    def _accepted(self, accepted):
        request, _, known = self._job()
        _require(accepted["object_id"] == known["object_id"], "Accepted job changed")
        raw = accepted.get("response")
        if raw is None:
            # A resolved create retains its raw GET in the resolution proof.
            proof = journal._read(self.journal / "create_job" / accepted["reconciliation_file"])
            raw = proof["observations"][0]["response"]
        identity = transport.accepted_job_identity(raw)
        created = transport.job_view(raw)["created_at"]
        intent = journal._stored_intent(self.journal, "create_job")
        _require(transport.timestamp(intent["at"]).timestamp() - 30 <= created <= self.now().timestamp(),
                 "Accepted job was not created inside this attempt")
        if (self.directory / "accepted-identity.json").exists():
            preserved = self._read("accepted-identity.json")
            _require(preserved.get("identity") == identity and preserved.get("acceptance_sha256") == known["receipt_sha256"],
                     "Accepted cleanup identity changed")
        else:
            self._write("accepted-identity.json", {"identity": identity, "acceptance_sha256": known["receipt_sha256"]})
        self._first_estimate(raw, observed_at=accepted["at"], origin={"kind": "acceptance", "receipt_sha256": accepted["receipt_sha256"]})
        # Cleanup identity is retained BEFORE the stricter recipe acceptance.
        try:
            transport.verify_job_identity(raw, request, job_id=accepted["object_id"])
        except ValueError:
            if not (self.directory / "recipe-mismatch.json").exists():
                self._write("recipe-mismatch.json", {"job_id": accepted["object_id"], "at": self.now().isoformat(), "no_adapter": True})
        return raw

    def owned_job_contract(self):
        """Derive a peer queue contract from this attempt's accepted raw journal."""
        self._verify()
        request, _, accepted = self._job()
        raw = accepted.get("response")
        if raw is None:
            proof = journal._read(self.journal / "create_job" / accepted["reconciliation_file"])
            raw = proof["observations"][0]["response"]
        transport.verify_job_identity(raw, request, job_id=accepted["object_id"])
        evidence = {"directory": self.directory.relative_to(self.root).as_posix(), "registration_file_sha256": self.reg_file_sha256,
                    "acceptance_sha256": accepted["receipt_sha256"]}
        terminal_path = self.directory / "terminal.json"
        if terminal_path.exists():
            terminal = self._verify_terminal()
            _require(terminal.get("job_id") == accepted["object_id"] and terminal.get("service_status") in transport.TERMINAL,
                     "Peer is not service-confirmed terminal")
            evidence["terminal_file_sha256"] = r0.sha(terminal_path)
        return {"task": "T90", "adapter_slot": self.reg["adapter_slot"], "resource": self.reg["resources"][self.reg["resource_alias"]],
            "registration_sha256": self.reg["registration_sha256"], "request": request, "request_sha256": r0.canonical_hash(request),
            "job_id": accepted["object_id"], "created_at": raw["created_at"], "runtime_evidence": evidence}

    def _terminal(self, reason, *, raw=None, no_adapter=True, origin=None, at=None, job_id=None):
        arm = self._arm()
        bindings = {name: r0.sha(self.directory / name) if (self.directory / name).exists() else None for name in
                    ("first-estimate.json", "accepted-identity.json", "recipe-mismatch.json", "coordinator-disabled.json", "journal/cancel_job/intent.json")}
        return self._write("terminal.json", {"at": (at or self._time(arm)).isoformat(), "reason": reason,
            "job_id": raw.get("id") if raw else job_id, "service_status": raw.get("status") if raw else None,
            "service_observation_sha256": journal.digest(raw) if raw else None, "no_adapter": no_adapter,
            "adapter_selected": False, "requires_validation": not no_adapter,
            "armed_sha256": arm["receipt_sha256"], "origin": origin, "decision_bindings": bindings})

    def _reason(self, arm, now, first):
        stopped = False
        if (self.directory / "coordinator-disabled.json").exists():
            disabled = self._read("coordinator-disabled.json")
            _require(disabled.get("armed_sha256") == arm["receipt_sha256"]
                     and transport.timestamp(arm["armed_at"]) <= transport.timestamp(disabled["at"]) <= now,
                     "Coordinator-disable receipt differs from this armed lifetime")
            stopped = True
        return ("recipe_mismatch" if (self.directory / "recipe-mismatch.json").exists() else
                "horizon_exceeded" if first and first["estimated_finish"] > transport.timestamp(arm["cancel_at"]).timestamp() else
                "coordinator_disabled" if stopped else
                "lifetime_cancel" if now >= transport.timestamp(arm["cancel_at"]) else None)

    def _verify_terminal(self):
        """A terminal marker cannot substitute for its original service proof."""
        value, arm = self._read("terminal.json"), self._arm()
        at = transport.timestamp(value["at"])
        _require(value.get("armed_sha256") == arm["receipt_sha256"] and value.get("adapter_selected") is False
                 and type(value.get("no_adapter")) is bool and value.get("requires_validation") is (not value["no_adapter"]),
                 "Terminal control fields changed")
        bindings = {name: r0.sha(self.directory / name) if (self.directory / name).exists() else None for name in
                    ("first-estimate.json", "accepted-identity.json", "recipe-mismatch.json", "coordinator-disabled.json", "journal/cancel_job/intent.json")}
        _require(value.get("decision_bindings") == bindings, "Original terminal decision evidence changed")
        reason = value.get("reason")
        if reason == "no_job_admitted":
            _require(at >= transport.timestamp(arm["admit_until"])
                     and not (self.journal / "create_job" / "intent.json").exists()
                     and value.get("origin") is None and value.get("job_id") is None
                     and value.get("service_status") is None and value.get("service_observation_sha256") is None
                     and value["no_adapter"], "No-job retirement lacks its original no-intent condition")
            return value
        if reason == "cleanup_unconfirmed_unknown_create":
            _require(at >= transport.timestamp(arm["ends_at"]) and value["no_adapter"]
                     and value.get("origin") is None and value.get("job_id") is None
                     and value.get("service_status") is None and value.get("service_observation_sha256") is None,
                     "Unknown-create retirement changed")
            try:
                self._job()
            except journal.AlreadyAttempted:
                return value
            raise ValueError("A known job cannot use an unknown-create terminal marker")
        _, _, accepted = self._job()
        _require((self.directory / "accepted-identity.json").exists(), "Terminal marker lacks accepted cleanup identity")
        original = self._accepted(accepted)
        identity = self._read("accepted-identity.json")["identity"]
        origin = value.get("origin") or {}
        relative = origin.get("path", "")
        _require(re.fullmatch(r"(?:observations|read-errors)/[0-9a-f]{32}\.json", relative) is not None,
                 "Terminal marker lacks its original observation path")
        observation = self._read(relative)
        _require(origin.get("receipt_sha256") == observation["receipt_sha256"] and observation.get("at") == value["at"],
                 "Terminal observation binding changed")
        if relative.startswith("read-errors/"):
            _require(reason == "cleanup_unconfirmed_read_error" and at >= transport.timestamp(arm["ends_at"])
                     and observation.get("job_id") == accepted["object_id"] and value["no_adapter"]
                     and value.get("job_id") == accepted["object_id"] and value.get("service_status") is None
                     and value.get("service_observation_sha256") is None,
                     "Read-error terminal falsely claims a service result")
            return value
        raw = observation["response"]
        _require(observation.get("transport") == self.actual_transport(), "Terminal proof used another route")
        transport.assert_owned_job(raw, identity)
        _require(value.get("job_id") == raw["id"] and value.get("service_status") == raw["status"]
                 and value.get("service_observation_sha256") == journal.digest(raw), "Terminal status differs from raw service evidence")
        first = self._first_estimate(raw, observed_at=observation["at"], origin={"kind": "observation", **origin})
        expected_reason = self._reason(arm, at, first)
        cancelled = (self.journal / "cancel_job" / "intent.json").exists()
        if raw["status"] in transport.TERMINAL:
            finished = raw.get("finished_at")
            on_time = raw["status"] == "succeeded" and type(finished) in (int, float) and math.isfinite(finished) and finished <= transport.timestamp(arm["cancel_at"]).timestamp()
            no_adapter = not on_time or cancelled or expected_reason in {"horizon_exceeded", "recipe_mismatch", "coordinator_disabled"}
            expected_reason = expected_reason if no_adapter and expected_reason else raw["status"]
            _require(reason == expected_reason and value["no_adapter"] == no_adapter, "Terminal decision differs from its original evidence")
        else:
            _require(reason == "cleanup_unconfirmed_deadline" and at >= transport.timestamp(arm["ends_at"])
                     and value["no_adapter"], "Active job cannot be labelled terminal or clean")
        return value

    def _cancel_known(self, arm, accepted, reason, cancel_job):
        """Cancel from retained ownership and policy; never wait for another GET."""
        _require(callable(cancel_job), "Cancellation is due; an exact cleanup transport is required")
        now = self._time(arm)
        _require(now < transport.timestamp(arm["ends_at"]), "Fixed cleanup window ended")
        cancel_request = {"job_id": accepted["object_id"]}
        cancel_binding = self._binding("cancel_job", cancel_request)
        if not (self.directory / "cancel-reason.json").exists():
            self._write("cancel-reason.json", {"reason": reason, "at": now.isoformat(),
                "job_id": accepted["object_id"], "no_adapter": True})
        def before_send():
            _, _, current = self._job()
            _require(current["object_id"] == accepted["object_id"], "Cleanup job changed")
            _require(self._time(arm) < transport.timestamp(arm["ends_at"]), "Fixed cleanup window ended")
        journal.dispatch(self.journal, cancel_binding, cancel_request, self.actual_transport(),
            lambda value: cancel_job(value, before_send), clock=self.now)
        return {"state": "cancellation_requested", "reason": reason,
                "job_id": accepted["object_id"], "no_adapter": True}

    def guard_tick(self, *, read_job=None, cancel_job=None, discover_job=None):
        """One bounded independent guard step. Driver supplies waiting and leases.

        read_job(job_id) returns {transport, response}; cancel_job(request,
        before_send) returns a raw response and must use the exact known-job
        cleanup client. discover_job(request) returns the journal's complete
        GET-only observation list. Unknown/corrupt acknowledgments never cause
        a second create or cancellation. Cleanup ignores admission expiry and
        coordinator disable, but never ignores ownership.
        """
        with journal._lock(self.directory / "control"):
            if (self.directory / "terminal.json").exists():
                return self._verify_terminal()
            arm = self._arm()
            now = self._time(arm)
            if not self.enabled() and not (self.directory / "coordinator-disabled.json").exists():
                self._write("coordinator-disabled.json", {"at": now.isoformat(),
                    "armed_sha256": arm["receipt_sha256"], "no_adapter": True})
            if not (self.journal / "create_job" / "intent.json").exists():
                if now >= transport.timestamp(arm["admit_until"]):
                    return self._terminal("no_job_admitted")
                return {"state": "waiting_for_create", "execution_enabled": False}
            try:
                request, binding, accepted = self._job()
            except journal.AlreadyAttempted:
                recorded = self._read("create-request.json")
                request, binding = recorded["request"], recorded["binding"]
                _require(binding == self._binding("create_job", request), "Unknown create request changed")
                if callable(discover_job):
                    found = discover_job(deepcopy(request))
                    proof = journal.reconcile(self.journal, binding, request, self.actual_transport(),
                        reconciliation_id="guard-" + uuid.uuid4().hex, observations=found["observations"],
                        enumeration_complete=found["enumeration_complete"], clock=self.now)
                    if proof["status"] == "resolved":
                        accepted = journal.accepted(self.journal, binding)
                    else:
                        if now >= transport.timestamp(arm["ends_at"]):
                            return self._terminal("cleanup_unconfirmed_unknown_create")
                        return {"state": proof["status"], "no_adapter": True}
                else:
                    if now >= transport.timestamp(arm["ends_at"]):
                        return self._terminal("cleanup_unconfirmed_unknown_create")
                    return {"state": "unknown_create_needs_get_reconciliation", "no_adapter": True}
            # A malformed accepted file is deliberately not caught or replaced.
            original = self._accepted(accepted)
            identity = self._read("accepted-identity.json")["identity"]
            # An already-known first estimate or stop reason needs no new
            # network evidence. A slow GET must not postpone Q113 cancellation.
            first = self._first_estimate(original, observed_at=accepted["at"],
                origin={"kind": "acceptance", "receipt_sha256": accepted["receipt_sha256"]})
            now = self._time(arm)
            reason = self._reason(arm, now, first)
            cancellation = (self.journal / "cancel_job" / "intent.json").exists()
            if (reason and not cancellation and original["status"] not in transport.TERMINAL
                    and now < transport.timestamp(arm["ends_at"])):
                return self._cancel_known(arm, accepted, reason, cancel_job)
            _require(callable(read_job), "Guard needs the exact owned-job GET boundary")
            read_failed = False
            try:
                observed = read_job(accepted["object_id"])
            except Exception as error:
                read_failed = True
                now = self._time(arm)
                observation_path = "read-errors/" + uuid.uuid4().hex + ".json"
                code = getattr(error, "status_code", None)
                observation = self._write(observation_path, {"at": now.isoformat(), "job_id": accepted["object_id"],
                    "transport": self.actual_transport(), "error_type": type(error).__name__,
                    "status_code": code if type(code) is int else None})
                raw = original
            else:
                _require(set(observed) == {"transport", "response"} and observed["transport"] == self.actual_transport(), "Guard GET used another project route")
                raw = observed["response"]
                transport.assert_owned_job(raw, identity)
            now = self._time(arm)
            if not read_failed:
                observation_path = "observations/" + uuid.uuid4().hex + ".json"
                sequence = len(list((self.directory / "observations").glob("*.json"))) + 1
                observation = self._write(observation_path, {"at": now.isoformat(), "sequence": sequence,
                    "transport": self.actual_transport(), "response": raw})
            origin = {"path": observation_path, "receipt_sha256": observation["receipt_sha256"]}
            first = self._first_estimate(raw, observed_at=accepted["at"] if read_failed else observation["at"],
                origin={"kind": "acceptance", "receipt_sha256": accepted["receipt_sha256"]} if read_failed else {"kind": "observation", **origin})
            reason = self._reason(arm, now, first)
            cancellation = (self.journal / "cancel_job" / "intent.json").exists()
            if not read_failed and raw["status"] in transport.TERMINAL:
                finished = raw.get("finished_at")
                success = raw["status"] == "succeeded" and type(finished) in (int, float) and math.isfinite(finished)
                on_time = success and finished <= transport.timestamp(arm["cancel_at"]).timestamp()
                no_adapter = not on_time or cancellation or reason in {"horizon_exceeded", "recipe_mismatch", "coordinator_disabled"}
                return self._terminal(reason if no_adapter and reason else raw["status"], raw=raw, no_adapter=no_adapter, origin=origin, at=transport.timestamp(observation["at"]))
            if now >= transport.timestamp(arm["ends_at"]):
                if read_failed:
                    # The retained error is not a current service observation.
                    result = self._terminal("cleanup_unconfirmed_read_error", origin=origin,
                        at=transport.timestamp(observation["at"]), job_id=accepted["object_id"])
                    return result
                return self._terminal("cleanup_unconfirmed_deadline", raw=raw, origin=origin, at=transport.timestamp(observation["at"]))
            if reason and not cancellation:
                return self._cancel_known(arm, accepted, reason, cancel_job)
            return {"state": "awaiting_terminal" if cancellation else "monitoring_read_unavailable" if read_failed else "monitoring", "job_id": accepted["object_id"],
                    "first_estimated_finish": first["estimated_finish"] if first else None, "no_adapter": bool(reason or cancellation)}
