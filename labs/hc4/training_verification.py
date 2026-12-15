"""Process-local reuse of a fully reconstructed training registration.

The first call still runs the complete registration verifier. Later calls hash
every immutable dependency again, check current configured resource identities
and executing helpers, and independently validate the mutable continuation.
There is no persisted trust receipt, timestamp cache, authentication or service
call. A failed check poisons this instance permanently. This is prospective:
registrations must explicitly bind this helper before using it.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import threading

from labs.hc4 import r0, training_continuation, training_registration, training_transport

SOURCE = "labs/hc4/training_verification.py"


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _canonical(value):
    # Python equality alone considers True == 1 and 1 == 1.0.
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)


def _read(path):
    def unique(pairs):
        value = {}
        for key, item in pairs:
            _require(key not in value, "Duplicate key in verification dependency")
            value[key] = item
        return value
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique,
        parse_constant=lambda _: (_ for _ in ()).throw(ValueError("Nonfinite verification dependency")))


def _confined(root, relative):
    _require(isinstance(relative, str) and relative and "\\" not in relative
             and ":" not in relative and not PurePosixPath(relative).is_absolute()
             and PurePosixPath(relative).as_posix() == relative
             and all(part not in (".", "..") for part in relative.split("/")),
             "Expected a canonical relative dependency path")
    _require(not any(part.lower().startswith(("sealed", ".env", ".azure"))
                     for part in relative.split("/")),
             "Sealed data and credential files cannot be verification dependencies")
    path = (root / relative).resolve()
    _require(path.is_relative_to(root) and path != root
             and path.relative_to(root).as_posix() == relative,
             "Verification dependency escaped or aliases its source domain")
    return path


def _sealed(value, field):
    _require(isinstance(value, dict) and value.get(field) == r0.canonical_hash(
        {key: item for key, item in value.items() if key != field}), "Dependency canonical hash changed")
    return value


def _raw_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _closure(path, root, reg):
    """Recover the complete dependency union reconstructed by _build()."""
    coordination = Path(reg["coordination_root"]).resolve()
    _require(root.is_relative_to(coordination), "Foreign coordination root")
    dependencies, resolved = {}, {}

    def add(domain, relative, digest):
        target = _confined(domain, relative)
        _require(isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest),
                 "Missing immutable dependency hash")
        key = (domain, relative)
        _require(key not in dependencies or dependencies[key] == digest, "Conflicting dependency hashes")
        # Resolve cross-domain aliases too: a historical namespace cannot hide
        # a contradictory binding for a current source file.
        _require(target not in resolved or resolved[target] == digest,
                 "Conflicting namespaced dependency")
        resolved[target] = digest
        dependencies[key] = digest
        _require(r0.sha(target) == digest, "Immutable verification dependency changed")
        return target

    def bindings(domain, values):
        _require(isinstance(values, dict) and values, "An explicit dependency binding set is required")
        for relative, digest in values.items():
            add(domain, relative, digest)

    def reference(ref, field):
        target = add(root, ref["path"], ref["file_sha256"])
        value = _sealed(_read(target), field)
        _require(value[field] == ref[field], "Referenced dependency identity changed")
        return target, value

    add(root, path.relative_to(root).as_posix(), r0.sha(path))
    bindings(root, reg["source_sha256"])
    _require(SOURCE in reg["source_sha256"], "Prospective registration must bind this verifier")
    payload_path, payload = reference(reg["payload"], "manifest_sha256")
    bindings(root, payload["source_sha256"])
    bindings(root, payload["data_bindings"])
    _, admission = reference(payload["admission"], "receipt_sha256")
    bindings(root, admission["evidence_sha256"])
    _require(set(payload["files"]) == {"train", "validation"}, "Incomplete prepared payload")
    for entry in payload["files"].values():
        for artifact in (entry, entry["row_map"]):
            add(root, artifact["path"], artifact["sha256"])
    price = reg["cost_estimate"]["price_source"]
    add(root, price["path"], price["sha256"])

    continuation = reg.get("continuation")
    continuation_path, continued = None, None
    if continuation is not None:
        _require(isinstance(continuation, dict), "Invalid registered continuation")
        continuation_path, continued = reference(continuation, "manifest_sha256")
        bindings(root, continued["evidence_sha256"])
        _require(continued["ledger_path"] not in continued["evidence_sha256"]
                 and continued["payload"] == reg["payload"], "Continuation dependency domain differs")
        ledger = _confined(root, continued["ledger_path"])
        _require(ledger.parent == continuation_path.parent and ledger.name == "ledger.jsonl",
                 "Mutable ledger is outside its continuation")

    proof = reg.get("grader_proof")
    if proof is not None:
        _sealed(proof, "proof_sha256")
        domain = proof.get("binding_domain")
        _require(domain in (None, "coordination_root"), "Unknown historical dependency domain")
        bindings(coordination if domain else root, proof["evidence_sha256"])
        if domain:
            bindings(root, proof["runtime_sources"])
            preservation = proof["source_root"] + "/preservation.json"
            _require(proof["evidence_sha256"].get(preservation) == proof["preservation_sha256"],
                     "Historical preservation is not in the dependency closure")

    # Original capture verification also observes directory membership, e.g.
    # exact capture coverage and the latest cleanup attempt. New files must not
    # bypass a cached result. Live runtime/continuation bookkeeping is excluded;
    # its ledger is independently checked below on every call instead.
    mutable_parents = {path.parent}
    if continuation_path is not None:
        mutable_parents.add(continuation_path.parent)
    bound_paths = set(resolved)
    for target in bound_paths:
        if target.name == "ledger.jsonl" and target.parent not in mutable_parents:
            _require(not (target.parent / "ledger-snapshot.json").exists(),
                     "An exported original ledger cannot support cached verification")
    for directory in {target.parent for target in bound_paths if target.parent.name == "captures"}:
        _require(set(directory.iterdir()) == {target for target in bound_paths if target.parent == directory},
                 "Original capture coverage changed after full verification")
    cleanup_directories = {target.parent for target in bound_paths
                           if target.name.startswith("cleanup-attempt-") and target.suffix == ".json"}
    for directory in cleanup_directories:
        _require(set(directory.glob("cleanup-attempt-*.json")) == {target for target in bound_paths
            if target.parent == directory and target.name.startswith("cleanup-attempt-") and target.suffix == ".json"},
            "Original cleanup attempt set changed after full verification")
    directories = {target.parent for domain, relative in dependencies
        for target in (_confined(domain, relative),)
        if target.suffix != ".py" and target.parent not in mutable_parents}
    membership = {directory: tuple(sorted((child.name, child.is_dir()) for child in directory.iterdir()
                                         if child.name != "__pycache__")) for directory in directories}
    raw = {(domain, relative): _raw_sha(_confined(domain, relative)) for domain, relative in dependencies}
    return {"dependencies": dependencies, "raw": raw, "membership": membership,
            "continuation": continuation_path, "continuation_value": continued,
            "coordination": coordination, "payload": payload_path}


class InProcessVerifier:
    """A callable drop-in verifier with one independent full proof per process.

    Injection points are explicit offline-test boundaries. Production callers
    use the defaults. The cache is never serialized, persisted, or inherited
    across a fork. Every return is a detached copy of the first verified value.
    """
    def __init__(self, *, full_verify=None, resource_resolver=None, continuation_verifier=None):
        self._full = full_verify or training_registration.verify
        self._resources = resource_resolver or training_transport.expected_resource
        self._continuation = continuation_verifier or training_continuation._verify_local
        self._pid = os.getpid()
        self._entries = {}
        self._loaded = {}
        self._poisoned = False
        self._lock = threading.RLock()

    def __reduce__(self):
        raise TypeError("Process-local verification cannot be serialized")

    def _runtime(self, root, reg):
        expected = reg["source_sha256"]
        _require(training_registration._sources(root) == expected, "Executing helper bundle changed")
        _require(r0.sha(__file__) == expected[SOURCE], "Executing verifier source changed")
        for relative, digest in expected.items():
            if not relative.endswith(".py"):
                continue
            name = relative.removeprefix("harness/").removesuffix(".py").replace("/", ".")
            name = name.removesuffix(".__init__")
            module = sys.modules.get(name)
            if module is None:
                continue  # Lazy imports are checked as soon as they appear.
            filename = getattr(module, "__file__", None)
            _require(filename is not None and r0.sha(filename) == digest,
                     "Loaded helper source identity changed")
            identity = (module, Path(filename).resolve())
            _require(name not in self._loaded or self._loaded[name] == identity,
                     "Loaded helper instance or path changed")
            self._loaded[name] = identity

    def _check(self, root, reg, closure):
        def immutable():
            for (domain, relative), digest in closure["dependencies"].items():
                target = _confined(domain, relative)
                _require(r0.sha(target) == digest
                         and _raw_sha(target) == closure["raw"][domain, relative],
                         "Immutable verification dependency changed")
            for directory, previous in closure["membership"].items():
                current = tuple(sorted((child.name, child.is_dir()) for child in directory.iterdir()
                                       if child.name != "__pycache__"))
                _require(current == previous, "Immutable evidence directory membership changed")
        immutable()
        self._runtime(root, reg)
        resources = {alias: self._resources(alias, closure["coordination"])
                     for alias in ("primary", "secondary")}
        _require(_canonical(resources) == _canonical(reg["resources"]), "Configured resource identities changed")
        if closure["continuation"] is not None:
            continued, _ = self._continuation(closure["continuation"], root)
            _require(_canonical(continued) == _canonical(closure["continuation_value"]),
                     "Mutable continuation changed its immutable contract")
        immutable()
        self._runtime(root, reg)
        _require(_canonical(resources) == _canonical({alias: self._resources(alias, closure["coordination"])
            for alias in ("primary", "secondary")}), "Resources changed during verification")

    def __call__(self, path, *, root=r0.ROOT):
        with self._lock:
            try:
                _require(not self._poisoned and os.getpid() == self._pid,
                         "Process-local verification is invalidated")
                root = Path(root).resolve()
                path = (root / path).resolve()
                _require(path.name == "registration.json" and path.is_relative_to(root / "outputs"),
                         "Use an original registration under this source snapshot outputs")
                key = root, path
                if key not in self._entries:
                    original_sha = _raw_sha(path)
                    candidate = _sealed(_read(path), "registration_sha256")
                    _require(SOURCE in candidate.get("source_sha256", {}),
                             "Prospective registration must bind this verifier")
                    verified = self._full(path, root=root)
                    _require(_canonical(verified) == _canonical(candidate) and _raw_sha(path) == original_sha,
                             "Full verification returned a different registration")
                    closure = _closure(path, root, candidate)
                    self._entries[key] = deepcopy(candidate), closure
                reg, closure = self._entries[key]
                _require(_canonical(_read(path)) == _canonical(reg), "Registration identity changed")
                self._check(root, reg, closure)
                return deepcopy(reg)
            except BaseException:
                self._poisoned = True
                raise
