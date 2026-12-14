"""Frozen five-split contracts for the V2 hill climb.

Only the optimizer split is generated here. Existing train, validation,
development and sealed-final files are read and hashed, never rewritten.
Input disjointness is lexical, not a claim of semantic independence.
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
import hashlib
import json
import math
from pathlib import Path
import sys
import unicodedata
from typing import Any

SPLIT_NAMES = ("optimizer", "train", "validation", "development", "sealed_final")
IDENTITY_VERSION = "user-input-nfkc-casefold-whitespace-v1"
SOURCE_HASH_POLICY = "Raw SHA-256, except Python .py source normalizes CRLF to LF before hashing"
ROOT = Path(__file__).resolve().parents[2]
PATTERN_PACKS = ("a-code", "a-extract", "b-code", "b-extract")
SEALED_SEEDS = {"a-code": 20261211, "a-extract": 812026,
                "b-code": 812026, "b-extract": 8120261211}


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _source_digest(path: Path) -> str:
    # Git may convert Python source line endings on checkout. Python itself
    # reads source with universal newlines, so bind those semantic bytes.
    # Frozen datasets, JSON metadata, manifests, prompts and schemas remain
    # byte-for-byte hashes; this exception applies only to optional .py code.
    content = path.read_bytes()
    if path.suffix.lower() == ".py":
        content = content.replace(b"\r\n", b"\n")
    return _sha(content)


def _normalize(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def input_identity(row: Mapping[str, Any]) -> str:
    """Hash task input, ignoring labels, row IDs and changing system prompts.

    Chat records and evaluation records use the same representation. User
    turns are kept in order, so two identical requests with different gold
    values cannot evade the isolation check. Unknown record shapes fail.
    """
    if "messages" in row:
        messages = row["messages"]
        if not isinstance(messages, list) or not all(isinstance(m, dict) for m in messages):
            raise ValueError("messages must be a list of objects")
        values = [m.get("content") for m in messages if m.get("role") == "user"]
    else:
        values = [next((row[k] for k in ("input", "text", "prompt") if k in row), None)]
    if not values or any(not isinstance(v, str) or not v.strip() for v in values):
        raise ValueError("Every case needs a nonempty text input or user message")
    return _sha(_json([_normalize(v) for v in values]).encode("utf-8"))


def _rows(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except ValueError as exc:
                raise ValueError(f"Invalid JSON at {path.name}:{number}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"A case must be an object at {path.name}:{number}")
            rows.append(row)
    if not rows:
        raise ValueError(f"Empty split: {path.name}")
    return rows


def _path(path: str | Path, root: Path) -> Path:
    result = Path(path)
    result = (root / result).resolve() if not result.is_absolute() else result.resolve()
    if not result.is_relative_to(root):
        raise ValueError("Split and provenance paths must stay inside the repository root")
    return result


def _isolate(paths: Mapping[str, Path]) -> dict[str, list[str]]:
    assigned: dict[str, tuple[str, int]] = {}
    identities = {}
    for split, path in paths.items():
        current = []
        for number, row in enumerate(_rows(path), 1):
            key = input_identity(row)
            if key in assigned:
                previous, previous_number = assigned[key]
                raise ValueError(f"Input overlap: {previous}:{previous_number} and {split}:{number}")
            assigned[key] = (split, number)
            current.append(key)
        identities[split] = current
    return identities


def build_contract(
    paths: Mapping[str, str | Path], seeds: Mapping[str, int], *, root: str | Path,
    provenance: Mapping[str, Any] | None = None, sources: Sequence[str | Path] = (),
) -> dict:
    """Freeze all five nonempty, seeded and disjoint files into one contract.

    Paths are relative to ``root`` in the returned, portable JSON object.
    ``sources`` optionally binds generator, schema and seed provenance files.
    Existing incomplete inventories must not be passed as complete contracts.
    """
    root = Path(root).resolve()
    if set(paths) != set(SPLIT_NAMES) or set(seeds) != set(SPLIT_NAMES):
        raise ValueError("Exactly five named splits and five seeds are required")
    if any(type(seed) is not int or seed < 0 for seed in seeds.values()):
        raise ValueError("Each split seed must be a nonnegative integer")
    resolved = {name: _path(paths[name], root) for name in SPLIT_NAMES}
    identities = _isolate(resolved)
    splits = {}
    for name, path in resolved.items():
        content = path.read_bytes()
        splits[name] = {"path": path.relative_to(root).as_posix(), "seed": seeds[name],
                        "sha256": _sha(content), "bytes": len(content), "rows": len(identities[name]),
                        "input_membership_sha256": _sha(_json(sorted(identities[name])).encode("utf-8"))}
    source_hashes = {}
    for source in sources:
        path = _path(source, root)
        source_hashes[path.relative_to(root).as_posix()] = _source_digest(path)
    contract = {"schema_version": 1, "status": "complete", "identity_version": IDENTITY_VERSION,
                "splits": splits, "source_sha256": source_hashes, "source_hash_policy": SOURCE_HASH_POLICY,
                "provenance": dict(provenance or {}),
                "isolation": {"checked": True, "within_split_duplicates": 0, "cross_split_overlaps": 0,
                              "limitation": "Normalized input equality does not detect semantic paraphrases or shared templates."}}
    contract["contract_sha256"] = _sha(_json(contract).encode("utf-8"))
    return contract


def _load_contract(contract: Mapping[str, Any] | str | Path, root: Path) -> dict:
    if isinstance(contract, (str, Path)):
        try:
            contract = json.loads(_path(contract, root).read_text(encoding="utf-8"))
        except FileNotFoundError as exc:
            raise ValueError("BLOCKED: five-split contract file is missing") from exc
    if not isinstance(contract, Mapping):
        raise ValueError("A split contract must be an object")
    return dict(contract)


def _verify_available(contract: dict, root: Path, required: set[str]) -> dict:
    """Verify available inventory entries without manufacturing a missing split."""
    if contract.get("schema_version") != 1:
        raise ValueError("BLOCKED: a version-1 split inventory is required")
    entries = contract.get("splits", {})
    if not isinstance(entries, dict) or set(entries) - set(SPLIT_NAMES):
        raise ValueError("Malformed available split inventory")
    missing = set(SPLIT_NAMES) - set(entries)
    if required & missing:
        raise ValueError("BLOCKED: incomplete five-split contract; missing " + ", ".join(sorted(required & missing)))
    if set(contract.get("missing_splits", [])) != missing:
        raise ValueError("Incomplete split inventory must declare every missing split")
    try:
        paths = {name: _path(entry["path"], root) for name, entry in entries.items()}
        identities = _isolate(paths)
        for name, path in paths.items():
            entry = entries[name]
            seed = entry.get("seed", contract.get("seed"))
            if type(seed) is not int or seed < 0:
                raise ValueError("Each available split needs a nonnegative seed")
            raw = path.read_bytes()
            membership = _sha(_json(sorted(identities[name])).encode("utf-8"))
            if (entry.get("sha256") != _sha(raw) or entry.get("rows") != len(identities[name]) or
                    entry.get("bytes", len(raw)) != len(raw) or
                    entry.get("input_membership_sha256", membership) != membership):
                raise ValueError("Available split bytes or membership changed since the inventory was frozen")
        for name, digest in contract.get("source_sha256", {}).items():
            if _source_digest(_path(name, root)) != digest:
                raise ValueError("Available split provenance changed since the inventory was frozen")
        if contract.get("generator"):
            if _sha(_path(contract["generator"], root).read_bytes()) != contract.get("generator_sha256"):
                raise ValueError("Available split generator changed since the inventory was frozen")
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValueError("Malformed available split inventory") from exc
    except FileNotFoundError as exc:
        raise ValueError("BLOCKED: an available split or provenance file is missing") from exc
    body = dict(contract)
    stated = body.pop("contract_sha256", None)
    digest = _sha(_json(body).encode("utf-8"))
    if stated is not None and stated != digest:
        raise ValueError("Contract hash mismatch")
    return {"status": "passed", "contract_status": "incomplete", "contract_sha256": digest,
            "split_hashes": {name: entries[name]["sha256"] if name in entries else None for name in SPLIT_NAMES},
            "counts": {name: entry["rows"] for name, entry in entries.items()},
            "missing_splits": sorted(missing)}


def verify_contract(contract: Mapping[str, Any] | str | Path, *, root: str | Path,
                    required_splits: Sequence[str] = SPLIT_NAMES) -> dict:
    """Verify all available files; default to requiring the complete five splits.

    A development-only caller may explicitly require ``("development",)``.
    Missing splits remain null, and the default sealed-final path still blocks.
    """
    root = Path(root).resolve()
    contract = _load_contract(contract, root)
    required = set(required_splits)
    if not required or required - set(SPLIT_NAMES):
        raise ValueError("required_splits must name one or more recognized splits")
    if contract.get("status") == "incomplete":
        if required == set(SPLIT_NAMES):
            missing = ", ".join(contract.get("missing_splits", []))
            raise ValueError("BLOCKED: incomplete five-split contract; missing " + (missing or "required evidence"))
        return _verify_available(contract, root, required)
    if contract.get("status") != "complete" or contract.get("schema_version") != 1:
        raise ValueError("BLOCKED: a complete version-1 five-split contract is required")
    if contract.get("identity_version") != IDENTITY_VERSION:
        raise ValueError("Unsupported input identity version")
    body = dict(contract)
    expected = body.pop("contract_sha256", None)
    if expected != _sha(_json(body).encode("utf-8")):
        raise ValueError("Contract hash mismatch")
    entries = contract.get("splits", {})
    if not isinstance(entries, Mapping):
        raise ValueError("Contract splits must be an object")
    try:
        rebuilt = build_contract({k: v["path"] for k, v in entries.items()},
                                 {k: v["seed"] for k, v in entries.items()}, root=root,
                                 provenance=contract.get("provenance"), sources=contract.get("source_sha256", {}))
    except (KeyError, TypeError) as exc:
        raise ValueError("Malformed split contract") from exc
    except FileNotFoundError as exc:
        raise ValueError("BLOCKED: a frozen split or provenance file is missing") from exc
    if rebuilt != contract:
        raise ValueError("Split bytes, membership, or provenance changed since the contract was frozen")
    return {"status": "passed", "contract_sha256": expected,
            "split_hashes": {k: v["sha256"] for k, v in entries.items()},
            "counts": {k: v["rows"] for k, v in entries.items()}}


def _policy_slices(contract: dict, root: Path, explicit: Any = None, *, fixture: bool = False) -> tuple[dict, dict]:
    entry = contract["splits"]["development"]
    development = _path(entry["path"], root)
    rows = _rows(development)
    identities = [input_identity(row) for row in rows]
    if explicit is not None:
        if not fixture:
            raise ValueError("Explicit slice_cases are allowed only for a declared fixture")
        slices = explicit
        source = {"kind": "explicit_fixture"}
    else:
        metadata_path = development.with_name(development.stem + ".meta.jsonl")
        relative = metadata_path.relative_to(root).as_posix()
        bound = contract.get("source_sha256", {}).get(relative)
        if bound is not None:
            if _sha(metadata_path.read_bytes()) != bound:
                raise ValueError("Development metadata changed since the contract was frozen")
            metadata = _rows(metadata_path)
            if len(metadata) != len(rows):
                raise ValueError("Development metadata must cover every development case")
            if all("id" in row for row in rows) and all("id" in row for row in metadata):
                lookup = {str(row["id"]): row for row in metadata}
                if len(lookup) != len(metadata) or set(lookup) != {str(row["id"]) for row in rows}:
                    raise ValueError("Development metadata IDs must match the frozen cases")
                metadata = [lookup[str(row["id"])] for row in rows]
            field = next((key for key in ("subtask", "track", "label")
                          if all(isinstance(row.get(key), str) and row[key] for row in metadata)
                          and len({row[key] for row in metadata}) >= 2), None)
            source = {"kind": "metadata", "path": relative, "sha256": bound, "field": field}
        else:
            metadata = rows
            field = next((key for key in ("label", "gold", "subtask", "track")
                          if all(isinstance(row.get(key), str) and row[key] for row in metadata)
                          and len({row[key] for row in metadata}) >= 2), None)
            source = {"kind": "development", "path": entry["path"], "sha256": entry["sha256"], "field": field}
        if field is None:
            raise ValueError("Frozen development data needs bound subtask, track or label metadata for slices")
        slices = {}
        for identity, meta in zip(identities, metadata):
            slices.setdefault(str(meta[field]), []).append(identity)
    if not isinstance(slices, dict) or len(slices) < 2:
        raise ValueError("Evaluation policy requires at least two predefined slices")
    if any(not isinstance(name, str) or not name.strip() for name in slices):
        raise ValueError("Every slice needs a nonempty string name")
    universe = set(identities)
    covered = set()
    normalized = {}
    for name, members in sorted(slices.items()):
        if not isinstance(name, str) or not name.strip() or not isinstance(members, list) or not members:
            raise ValueError("Every slice needs a name and nonempty case membership")
        if any(not isinstance(case, str) for case in members) or len(set(members)) != len(members):
            raise ValueError("Slice membership must contain unique case IDs")
        if set(members) - universe:
            raise ValueError("Slice membership includes an unknown development case")
        covered.update(members)
        normalized[name] = sorted(members)
    if covered != universe:
        raise ValueError("Predefined slices must cover every development case")
    return normalized, source


def _metadata_declares_flags(contract: dict, root: Path) -> bool:
    development = _path(contract["splits"]["development"]["path"], root)
    metadata = development.with_name(development.stem + ".meta.jsonl")
    bound = contract.get("source_sha256", {}).get(metadata.relative_to(root).as_posix())
    if bound is None:
        return False
    if _sha(metadata.read_bytes()) != bound:
        raise ValueError("Development metadata changed since the contract was frozen")

    def contains(value: Any) -> bool:
        if isinstance(value, Mapping):
            return any(str(key).casefold() in {"flags", "escalation_flags"} or contains(item)
                       for key, item in value.items())
        return isinstance(value, list) and any(contains(item) for item in value)

    return any(contains(row) for row in _rows(metadata))


def _evaluation_policy(contract: dict, verified: dict, policy: Mapping, root: Path) -> dict:
    required = {"metric", "minimum_gain", "pass_threshold", "agent", "sla", "escalation_flags"}
    if not isinstance(policy, Mapping) or required - policy.keys():
        raise ValueError("Evaluation policy requires metric, minimum_gain, pass_threshold, agent, sla and escalation_flags")
    if set(policy) - required - {"fixture", "slice_cases", "quality_target", "seed", "n_resamples"}:
        raise ValueError("Unsupported evaluation-policy fields")
    if not isinstance(policy["metric"], str) or not policy["metric"].strip():
        raise ValueError("Evaluation policy metric must be a nonempty string")
    for key in ("minimum_gain", "pass_threshold", "quality_target"):
        value = policy.get(key, 1)
        if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError(key + " must be a finite score between zero and one")
    for key, default, minimum in (("seed", 42, 0), ("n_resamples", 10000, 1000)):
        value = policy.get(key, default)
        if type(value) is not int or value < minimum:
            raise ValueError(key + f" must be an integer of at least {minimum}")
    if type(policy["agent"]) is not bool or type(policy.get("fixture", False)) is not bool:
        raise ValueError("agent and fixture must be booleans")
    sla = policy["sla"]
    if not isinstance(sla, Mapping) or set(sla) != {"max_cost_per_accepted_usd", "max_latency_p95_seconds"}:
        raise ValueError("Evaluation policy SLA requires the two declared cost and latency limits")
    if any(type(value) not in (int, float) or not math.isfinite(value) or value < 0 for value in sla.values()):
        raise ValueError("SLA limits must be finite and nonnegative")
    flags = policy["escalation_flags"]
    if (not isinstance(flags, Mapping) or set(flags) != {"applicable", "reason"} or
            type(flags["applicable"]) is not bool or not isinstance(flags["reason"], str) or not flags["reason"].strip()):
        raise ValueError("escalation_flags requires explicit applicability and a nonempty reason")
    if not flags["applicable"] and _metadata_declares_flags(contract, root):
        raise ValueError("Bound development metadata declares escalation flags; their hard gate cannot be not applicable")
    slices, source = _policy_slices(contract, root, policy.get("slice_cases"), fixture=policy.get("fixture", False))
    document = {"schema_version": 1, "contract_sha256": verified["contract_sha256"],
                "development_sha256": verified["split_hashes"]["development"],
                "metric": policy["metric"], "quality_target": policy.get("quality_target", 1),
                "seed": policy.get("seed", 42), "n_resamples": policy.get("n_resamples", 10000),
                "minimum_gain": policy["minimum_gain"], "pass_threshold": policy["pass_threshold"],
                "agent": policy["agent"], "sla": dict(sla), "escalation_flags": dict(flags),
                "fixture": policy.get("fixture", False), "slice_cases": slices, "slice_source": source}
    document["policy_sha256"] = _sha(_json(document).encode("utf-8"))
    return document


def freeze_evaluation_policy(contract: Mapping[str, Any] | str | Path, *, root: str | Path,
                             output: str | Path, policy: Mapping[str, Any]) -> dict:
    """Freeze policy before the first measured attempt; never replace its bytes.

    The policy binds the immutable split contract and its development metadata.
    Baseline and attempt records must bind its policy_sha256 before evaluation.
    This local artifact is an audit trail, not proof of activity outside it.
    """
    root = Path(root).resolve()
    contract = _load_contract(contract, root)
    verified = verify_contract(contract, root=root, required_splits=("development",))
    document = _evaluation_policy(contract, verified, policy, root)
    output = _path(output, root)
    target = output / "evaluation-policy.json"
    if not target.exists() and (output / "ledger.jsonl").exists() and (output / "ledger.jsonl").stat().st_size:
        raise ValueError("Freeze the evaluation policy before recording any measured attempts")
    write_contract(target, document)
    return document


def verify_evaluation_policy(policy: Mapping[str, Any] | str | Path,
                             contract: Mapping[str, Any] | str | Path, *, root: str | Path) -> dict:
    """Verify a policy, all its frozen inputs, and metadata-derived membership."""
    root = Path(root).resolve()
    contract = _load_contract(contract, root)
    verified = verify_contract(contract, root=root, required_splits=("development",))
    if isinstance(policy, (str, Path)):
        try:
            policy = json.loads(_path(policy, root).read_text(encoding="utf-8"))
        except FileNotFoundError as exc:
            raise ValueError("BLOCKED: frozen evaluation policy is missing") from exc
    if not isinstance(policy, Mapping):
        raise ValueError("Evaluation policy must be an object")
    supplied = {key: policy.get(key) for key in
                ("metric", "quality_target", "seed", "n_resamples", "minimum_gain", "pass_threshold",
                 "agent", "sla", "escalation_flags", "fixture")}
    if not isinstance(policy.get("slice_source"), Mapping):
        raise ValueError("Frozen evaluation policy needs a bound slice source")
    if policy["slice_source"].get("kind") == "explicit_fixture":
        supplied["slice_cases"] = policy.get("slice_cases")
    rebuilt = _evaluation_policy(contract, verified, supplied, root)
    if rebuilt != policy:
        raise ValueError("Frozen evaluation policy or its bound split contract changed")
    return rebuilt


def _freeze(path: Path, content: bytes) -> None:
    """Creation is idempotent only for identical bytes; never replace a freeze."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("xb") as stream:
            stream.write(content)
    except FileExistsError:
        if path.read_bytes() != content:
            raise ValueError(f"Refusing to rewrite frozen artifact: {path}")


def write_contract(path: str | Path, contract: Mapping[str, Any]) -> None:
    _freeze(Path(path), (json.dumps(contract, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8"))


def _jsonl(rows: Sequence[dict]) -> bytes:
    return ("".join(_json(row) + "\n" for row in rows)).encode("utf-8")


def _load_generators(root: Path):
    # Generator code remains in its established source tree. No cloud client
    # is imported, and none of the frozen pack builders is executed.
    directory = str(root / "data/generators")
    if directory not in sys.path:
        sys.path.insert(0, directory)
    from fsi_data.common import derive_rng
    from fsi_data.round3 import build
    return build, derive_rng


def prepare_pattern_contract(pack: str, *, root: str | Path = ROOT,
                             optimizer_count: int = 100, seed: int = 20261214) -> dict:
    """Generate one optimizer split using the existing round-3 generators."""
    root = Path(root).resolve()
    if pack not in PATTERN_PACKS:
        raise ValueError("Unsupported pattern pack")
    if type(optimizer_count) is not int or optimizer_count < 1:
        raise ValueError("optimizer_count must be positive")
    if type(seed) is not int or seed < 0:
        raise ValueError("optimizer seed must be a nonnegative integer")
    folder = root / "data/packs" / pack
    output = folder / "hillclimb"
    paths = {"train": folder / "round3/train.jsonl", "validation": folder / "round3/val.jsonl",
             "development": folder / "test.jsonl", "sealed_final": folder / "sealed-v3/sealed.jsonl"}
    existing = _isolate(paths)
    seen = {key for keys in existing.values() for key in keys}
    build, derive_rng = _load_generators(root)
    generators, checks = build.registry(only={pack})
    records, meta = [], []
    for subtask, count in sorted(build.allocate(optimizer_count, build.PACKS[pack]).items()):
        for index in range(count):
            for attempt in range(build.MAX_ATTEMPTS):
                rng = derive_rng(seed, "hc3", "optimizer", pack, subtask, str(index), str(attempt))
                item = generators[pack, subtask](rng)
                row = build.chat_record(build.system_prompt(pack, subtask), item["text"], item["target"])
                key = input_identity(row)
                if key not in seen:
                    seen.add(key)
                    break
            else:
                raise ValueError(f"No disjoint optimizer input for {pack}/{subtask}/{index}")
            meta.append({"id": f"{pack}-optimizer-{len(meta):04d}", "pack": pack, "split": "optimizer",
                         "subtask": subtask, "renderer": item["renderer"], "target": item["target"],
                         "meta": item["meta"], "_text": item["text"]})
            records.append(row)
    problems = build.validate_rows(pack, meta, checks)
    if problems:
        raise ValueError("Optimizer generator validation failed: " + "; ".join(problems[:10]))
    _freeze(output / "optimizer.jsonl", _jsonl(records))
    _freeze(output / "optimizer.meta.jsonl", _jsonl([{k: v for k, v in row.items() if k != "_text"} for row in meta]))
    paths["optimizer"] = output / "optimizer.jsonl"
    current = json.loads((folder / "round3/manifest.json").read_text(encoding="utf-8"))
    legacy = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    seeds = {"optimizer": seed, "train": current["seed"], "validation": current["seed"],
             "development": legacy["seed"], "sealed_final": SEALED_SEEDS[pack]}
    sources = [folder / "manifest.json", folder / "round3/manifest.json", output / "optimizer.meta.jsonl"]
    sources += [folder / "round3/train.meta.jsonl", folder / "round3/val.meta.jsonl",
                folder / "test.meta.jsonl", folder / "sealed-v3/sealed.meta.jsonl"]
    sources += sorted((root / "data/generators/fsi_data").rglob("*.py"))
    sources += sorted((folder / "sealed-v3").glob("*.py"))
    sources += sorted((folder / "sealed-v3").glob("*rng_state.json"))
    sources += sorted((root / "data/prompts/round3").glob(pack + ".*.txt"))
    sources += sorted((root / "data/schemas/round3").glob(pack + ".*.json"))
    contract = build_contract(paths, seeds, root=root, sources=sources, provenance={
        "pack": pack, "optimizer_generator": "fsi_data.round3.build.registry",
        "optimizer_generator_version": build.GENERATOR_VERSION,
        "optimizer_rng_namespace": "hc3|optimizer|pack|subtask|index|attempt",
        "optimizer_validation_problems": 0,
        "train_validation_generator_version": current["generator_version"],
        "development_mapping": "Original frozen test.jsonl; historical results are not V2 acceptance evidence.",
        "development_dataset_type": "synthetic", "sealed_final_dataset_type": "realistic",
        "sealed_seed_note": "Primary author seed. Hashed author scripts and saved RNG states record auxiliary deterministic streams; the sealed files were not regenerated.",
        "schema_limitation": "Optimizer/train/validation/sealed-final use round-3 schemas. The historical development file uses legacy schemas. Evaluation must declare how it measures compatible outcomes; input isolation does not certify schema compatibility.",
        "labels": "Synthetic labels, with the sealed-final set authored by an AI agent; none is human gold.",
    })
    write_contract(output / "contract.json", contract)
    return verify_contract(contract, root=root)


def prepare_banking_optimizer(*, root: str | Path = ROOT, optimizer_count: int = 154) -> dict:
    """Select unused Banking77 source rows with the existing seeded selector.

    No sealed-v3 set exists for this historical negative control. The emitted
    status remains incomplete and cannot satisfy default five-split verification.
    Development-only checks can verify its four available, disjoint files.
    """
    root = Path(root).resolve()
    if type(optimizer_count) is not int or optimizer_count < 77:
        raise ValueError("Banking77 optimizer_count must cover at least one item per label (77)")
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from labs.lab00 import prepare_data as banking
    folder = root / "data/lab00"
    output = folder / "hillclimb"
    banking.verify_sources(folder / "source")
    labels = sorted(json.loads((folder / "labels.json").read_text(encoding="utf-8")))
    paths = {"train": folder / "train.jsonl", "validation": folder / "validation.jsonl",
             "development": folder / "test.jsonl"}
    _isolate(paths)
    seen = {banking.normalized(banking.input_text(row)) for path in paths.values() for row in _rows(path)}
    selected, summary = banking.select(banking.load_rows(folder / "source", "train", labels), labels,
                                       optimizer_count, "optimizer", seen)
    rows = [{"id": f"lab00-optimizer-{index:04d}", **row} for index, row in enumerate(selected)]
    _freeze(output / "optimizer.jsonl", _jsonl(rows))
    paths["optimizer"] = output / "optimizer.jsonl"
    identities = _isolate(paths)
    status = {"schema_version": 1, "status": "incomplete", "pack": "banking77",
              "missing_splits": ["sealed_final"],
              "reason": "No independently authored sealed-v3 Banking77 set exists; existing test remains development.",
              "seed": banking.SEED, "rng_namespace": "optimizer", "selection": summary,
              "generator": "labs/lab00/prepare_data.py", "generator_sha256": _sha(Path(banking.__file__).read_bytes()),
              "splits": {name: {"path": path.relative_to(root).as_posix(), "sha256": _sha(path.read_bytes()),
                                "rows": len(identities[name])} for name, path in paths.items()},
              "isolation": "No normalized input overlaps among the four available splits.",
              "licence": "CC-BY-4.0", "source_revision": banking.REVISION}
    status["provenance"] = {"development_dataset_type": "realistic"}
    write_contract(output / "contract-status.json", status)
    return status


def prepare_repository(*, root: str | Path = ROOT) -> dict:
    """Prepare available packs and record missing contracts without fabrication."""
    root = Path(root).resolve()
    result = {pack: prepare_pattern_contract(pack, root=root) for pack in PATTERN_PACKS}
    result["banking77"] = prepare_banking_optimizer(root=root)
    mai_reasons = {
        "mai-code-repair": "The deterministic original generator has 70 independent functions, all already allocated to train, validation and test. There is no unused optimizer set and no sealed-v3 set. Fresh independent cases are deferred to HC-6 / T92.",
        "mai-code-repair-r2": "Every bug site in the existing five codebases is assigned to train, calibration or frozen test. New combinations would share bug sites across split boundaries, weakening the historical isolation policy. There is no sealed-v3 set. Fresh independent cases are deferred to HC-6 / T92.",
    }
    for pack, reason in mai_reasons.items():
        status = {"schema_version": 1, "status": "incomplete", "pack": pack,
                  "missing_splits": ["optimizer", "sealed_final"],
                  "reason": reason, "deferred_to": "HC-6 / T92",
                  "source_manifest": f"data/packs/{pack}/manifest.json",
                  "source_manifest_sha256": _sha((root / "data/packs" / pack / "manifest.json").read_bytes())}
        write_contract(root / "data/packs" / pack / "hillclimb/contract-status.json", status)
        result[pack] = status
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare", action="store_true", help="Prepare available optimizer sets and inventory missing contracts")
    mode.add_argument("--verify", type=Path, help="Verify one complete five-split contract")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    result = prepare_repository(root=args.root) if args.prepare else verify_contract(args.verify, root=args.root)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
