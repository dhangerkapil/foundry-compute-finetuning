"""Offline scoring and validation-only selection for T78.

Only ``load_records`` opens evaluation items. Inference uses its ``messages``
field, which contains no gold answer. Callers own cloud requests, immutable
request receipts and the freeze that must precede held-out evaluation.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path

from jsonschema import Draft202012Validator

from fsi_ft.evaluate import canonical_hash, parse_json_object
from fsi_ft.stats import paired_bootstrap
from labs.lab01 import evaluate as previous

ROOT = Path(__file__).resolve().parents[2]
PACKS = {"a-extract", "a-code", "b-extract", "b-code"}
SIZES = {"val": 200, "test": 300, "realistic": 20, "sealed-v2": 100}
TARGET_PRECISION = .99
SIGNAL = "two schema-valid equal final JSON answers, neither containing UNKNOWN or null"


def _json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _checked_bytes(path: Path, expected: str, root: Path) -> bytes:
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Manifest path escapes the repository")
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != expected:
        raise ValueError(f"Frozen hash changed: {path.relative_to(root)}")
    return content


def _lines(content: bytes) -> list[dict]:
    return [json.loads(line) for line in content.decode("utf-8").splitlines() if line.strip()]


def load_records(pack: str, split: str, variant: str = "round2", *, root: Path = ROOT) -> list[dict]:
    """Verify and load one complete split, without reading any other split.

    Validation uses the chosen T77 variant. Frozen test/realistic and sealed
    sets keep their own manifests. Schema, prompt and taxonomy hashes come
    from the original pack contract. Returned source digests bind all of them.
    """
    if pack not in PACKS or split not in SIZES or variant not in {"round2", "round2-c"}:
        raise ValueError("Unknown pack, split or round-2 data variant")
    root = Path(root)
    data = root / "data/packs" / pack
    original = _json(data / "manifest.json")
    if original.get("pack") != pack:
        raise ValueError("Original manifest belongs to another pack")
    hashes = {}
    if split == "sealed-v2":
        index = root / "data/packs/SEALED-V2.sha256"
        entries = {}
        for line in index.read_text(encoding="utf-8").splitlines():
            digest, relative = line.split(maxsplit=1)
            if relative in entries:
                raise ValueError("Duplicate sealed manifest entry")
            entries[relative] = digest
        folder = data / "sealed-v2"
        for filename in ("src.jsonl", "sealed.jsonl", "sealed.meta.jsonl"):
            path = folder / filename
            relative = path.relative_to(root).as_posix()
            expected = entries[relative]
            content = _checked_bytes(path, expected, root)
            hashes[relative] = expected
            if filename == "sealed.jsonl":
                rows = _lines(content)
            elif filename == "sealed.meta.jsonl":
                metadata = _lines(content)
    else:
        folder = data / variant if split == "val" else data
        manifest = _json(folder / "manifest.json")
        if manifest.get("pack") != pack or manifest["counts"][split]["total"] != SIZES[split]:
            raise ValueError("Manifest pack or split size differs from the frozen contract")
        if split == "val" and manifest.get("round") != 2:
            raise ValueError("Selection requires round-2 validation data")
        content = []
        for filename in (f"{split}.jsonl", f"{split}.meta.jsonl"):
            path = folder / filename
            expected = manifest["sha256"][filename]
            content.append(_checked_bytes(path, expected, root))
            hashes[path.relative_to(root).as_posix()] = expected
        rows, metadata = map(_lines, content)
    if len(rows) != SIZES[split] or len(metadata) != len(rows):
        raise ValueError("Incomplete split or mismatched metadata")
    for tax in original.get("taxonomies", {}).values():
        _checked_bytes(root / tax["file"], tax["sha256"], root)
        hashes[tax["file"]] = tax["sha256"]
    records, seen = [], set()
    contracts = {}
    for row, meta in zip(rows, metadata, strict=True):
        iid, subtask = meta["id"], meta["subtask"]
        if not isinstance(iid, str) or not iid or iid in seen or meta.get("pack") != pack:
            raise ValueError("Duplicate/invalid record ID or metadata pack")
        expected_split = ("r2-val" if variant == "round2" else "r2c-val") if split == "val" else split
        if meta.get("split") != expected_split:
            raise ValueError("Metadata split differs from the requested split")
        seen.add(iid)
        messages = row.get("messages", [])
        if [m.get("role") for m in messages] != ["system", "user", "assistant"]:
            raise ValueError("Expected system, user and assistant messages")
        if any(not isinstance(m.get("content"), str) or not m["content"].strip() for m in messages):
            raise ValueError("Dataset messages must contain text")
        if subtask not in contracts:
            values = []
            for area, suffix in (("schemas", "schema.json"), ("prompts", "system.txt")):
                key = f"../../{area}/{pack}.{subtask}.{suffix}"
                path = data / key
                expected = original["sha256"][key]
                values.append(_checked_bytes(path, expected, root).decode("utf-8"))
                hashes[path.resolve().relative_to(root.resolve()).as_posix()] = expected
            # Match Path.read_text's universal-newline semantics used by the
            # generators, while still hashing the exact bytes above.
            prompt_text = values[1].replace("\r\n", "\n").replace("\r", "\n")
            contracts[subtask] = json.loads(values[0]), prompt_text.rstrip("\n")
        schema, prompt = contracts[subtask]
        if messages[0]["content"] != prompt:
            raise ValueError("System prompt differs from the frozen prompt")
        gold = parse_json_object(messages[-1]["content"])
        if gold is None or canonical_hash(gold) != canonical_hash(meta["target"]):
            raise ValueError("Gold and metadata disagree")
        Draft202012Validator(schema).validate(gold)
        records.append({"id": iid, "pack": pack, "split": split,
                        "variant": variant if split == "val" else None,
                        "subtask": subtask, "difficulty": meta["difficulty"],
                        "messages": deepcopy(messages[:2]), "input": messages[1]["content"],
                        "gold": gold, "schema": schema})
    digest = canonical_hash(hashes)
    return [{**r, "source_sha256": digest} for r in records]


def agreement_signal(samples: list[dict], schema: dict) -> int:
    """Compute confidence without a gold label; caller records two actual calls."""
    if len(samples) != 2:
        return 0
    ids = [s.get("sample_id") for s in samples]
    if any(not isinstance(i, str) or not i for i in ids) or ids[0] == ids[1]:
        raise ValueError("Agreement needs two independently recorded sample IDs")
    if samples[0].get("request_id") and samples[0]["request_id"] == samples[1].get("request_id"):
        raise ValueError("One service response cannot count as two samples")
    parsed = []
    for sample in samples:
        output = sample.get("output")
        if sample.get("error") is not None or not isinstance(output, str) or not output.strip():
            return 0
        value = parse_json_object(output)
        if value is None or list(Draft202012Validator(schema).iter_errors(value)):
            return 0
        leaves = previous.scalar_leaves(value)
        if not leaves or any(v is None or v == "UNKNOWN" for v in leaves.values()):
            return 0
        parsed.append(value)
    return int(canonical_hash(parsed[0]) == canonical_hash(parsed[1]))


def score_samples(record: dict, samples: list[dict], kind: str) -> dict:
    """Score the first final answer, never promote reasoning or a later sample."""
    if kind not in {"code", "extract"} or len(samples) not in {1, 2}:
        raise ValueError("One or two recorded samples and a known task kind are required")
    if any(not isinstance(s.get("output"), str) for s in samples):
        raise ValueError("Every sample must explicitly record its final output, including empty strings")
    ids = [s.get("sample_id") for s in samples]
    if any(not isinstance(i, str) or not i for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("Samples must have distinct nonempty IDs")
    first = samples[0]
    # Only the explicit final-output field enters the inherited scorer.
    scored = previous.score_row({**deepcopy(record), "output": "" if first.get("error") is not None else first["output"],
                                "error": first.get("error"),
                                "finish_reason": first.get("finish_reason")}, kind)
    invalid = not scored["schema_valid"] or first.get("error") is not None
    return {**scored, "samples": deepcopy(samples), "kind": kind,
            "correct": bool(scored["correct"] and not invalid),
            "empty": first.get("error") is None and not first["output"].strip(), "invalid": invalid,
            "agreement_score": agreement_signal(samples, record["schema"]),
            "agreement_available": len(samples) == 2}


def _rows(rows: list[dict], *, validation=False, expected_ids=None) -> None:
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Rows must be nonempty and have unique IDs")
    for key in ("pack", "split", "source_sha256"):
        if len({r[key] for r in rows}) != 1:
            raise ValueError(f"Rows mix {key} values")
    if validation and (len(rows) != SIZES["val"] or any(r["split"] != "val" for r in rows)):
        raise ValueError("Selection and calibration require all 200 validation rows only")
    if expected_ids is not None and {r["id"] for r in rows} != set(expected_ids):
        raise ValueError("Validation IDs differ from the predeclared complete split")


def wilson_interval(successes: int, n: int) -> dict:
    """Two-sided 95% Wilson score interval; undefined when nothing is accepted."""
    if type(n) is not int or type(successes) is not int or not 0 <= successes <= n:
        raise ValueError("Invalid binomial counts")
    if n == 0:
        return {"low": None, "high": None, "confidence": .95, "method": "Wilson score", "n": 0}
    z = 1.959963984540054
    p = successes / n
    denominator = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return {"low": max(0, center - half), "high": min(1, center + half),
            "confidence": .95, "method": "Wilson score", "n": n}


def summarize(rows: list[dict], kind: str, *, parents=None) -> dict:
    _rows(rows)
    result = previous.summarize(rows, kind, parents=parents)
    n = len(rows)
    empty, invalid = sum(r["empty"] for r in rows), sum(r["invalid"] for r in rows)
    result.update(first_attempt_n=n, empty_n=empty, empty_rate=empty / n,
                  request_error_n=sum(r["samples"][0].get("error") is not None for r in rows),
                  invalid_n=invalid, invalid_rate=invalid / n,
                  empty_or_invalid_n=sum(r["empty"] or r["invalid"] for r in rows),
                  schema_valid_rate=sum(r["schema_valid"] for r in rows) / n,
                  empty_rate_ci95=wilson_interval(empty, n),
                  invalid_rate_ci95=wilson_interval(invalid, n),
                  invalid_below_one_percent=invalid / n < .01,
                  invalid_threshold_scope="observed first-attempt rate, not a population guarantee",
                  agreement_available_n=sum(r["agreement_available"] for r in rows),
                  agreement_eligible_n=sum(r["agreement_score"] for r in rows),
                  quality_sample="first final answer only; no output retry or reasoning fallback")
    return result


def calibrate_gate(rows: list[dict], *, expected_validation_ids=None) -> dict:
    """Freeze one binary agreement gate from validation only, with no test search."""
    _rows(rows, validation=True, expected_ids=expected_validation_ids)
    if not all(r["agreement_available"] for r in rows):
        raise ValueError("Agreement calibration requires two samples on every validation item")
    eligible = [r for r in rows if r["agreement_score"] == 1]
    correct = sum(r["correct"] for r in eligible)
    precision = correct / len(eligible) if eligible else None
    gate = {"signal": SIGNAL, "pack": rows[0]["pack"], "calibration_split": "val",
            "calibration_source_sha256": rows[0]["source_sha256"],
            "calibration_n": len(rows), "eligible_n": len(eligible),
            "precision": precision, "precision_ci95": wilson_interval(correct, len(eligible)),
            "target_precision": TARGET_PRECISION,
            "threshold": 1 if precision is not None and precision >= TARGET_PRECISION else None,
            "calibration_sha256": canonical_hash(rows),
            "selection": "Accept agreement score 1 if empirical validation precision reaches 99%; otherwise accept none",
            "note": "Observed precision is not a guarantee. The interval reports sampling uncertainty; validation selection adds uncertainty."}
    return {**gate, "sha256": canonical_hash(gate)}


def _check_gate(gate: dict, pack: str) -> None:
    payload = {k: v for k, v in gate.items() if k != "sha256"}
    if (gate.get("sha256") != canonical_hash(payload) or gate.get("pack") != pack
            or gate.get("signal") != SIGNAL or gate.get("calibration_split") != "val"
            or gate.get("calibration_n") != SIZES["val"] or gate.get("threshold") not in {None, 1}
            or gate.get("target_precision") != TARGET_PRECISION):
        raise ValueError("Gate is changed, uncalibrated or belongs to another pack")


def gate_metrics(rows: list[dict], gate: dict) -> dict:
    _rows(rows)
    _check_gate(gate, rows[0]["pack"])
    if not all(r["agreement_available"] for r in rows):
        raise ValueError("Applying the gate requires two samples per item")
    selected = [r for r in rows if gate["threshold"] == 1 and r["agreement_score"] == 1]
    correct = sum(r["correct"] for r in selected)
    precision = correct / len(selected) if selected else None
    coverage = len(selected) / len(rows)
    target_met = precision is not None and precision >= TARGET_PRECISION
    return {"n": len(rows), "accepted_n": len(selected), "correct_accepted_n": correct,
            "coverage": coverage, "precision": precision,
            "precision_ci95": wilson_interval(correct, len(selected)),
            "target_precision": TARGET_PRECISION, "observed_target_met": target_met,
            "auto_share_at_99pct_precision": coverage if target_met else 0.0,
            "rule_sha256": gate["sha256"],
            "note": "Frozen validation rule, applied unchanged. The observed 99% criterion is not a precision guarantee."}


def _paired_rows(base: list[dict], tuned: list[dict]) -> tuple[list[dict], list[dict]]:
    _rows(base)
    _rows(tuned)
    index = {r["id"]: r for r in tuned}
    if set(index) != {r["id"] for r in base}:
        raise ValueError("Paired runs must contain the same complete item IDs")
    tuned = [index[r["id"]] for r in base]
    for a, b in zip(base, tuned, strict=True):
        if any(canonical_hash(a[k]) != canonical_hash(b[k])
               for k in ("pack", "split", "source_sha256", "messages", "gold", "schema")):
            raise ValueError("Paired item, prompt, gold or source differs")
    return base, tuned


def compare_rows(base: list[dict], tuned: list[dict], kind: str, *,
                 base_gate=None, tuned_gate=None, resamples=2000) -> dict:
    """Paired 95% intervals with matching items and fixed, separate model gates."""
    base, tuned = _paired_rows(base, tuned)
    result = previous.compare_split(base, tuned, kind, resamples=resamples)
    for field in ("empty", "invalid"):
        result[field + "_rate"] = paired_bootstrap([r[field] for r in base], [r[field] for r in tuned],
                                                    n_resamples=resamples, higher_is_better=False)
    if (base_gate is None) != (tuned_gate is None):
        raise ValueError("Both frozen gates are needed to compare acceptance")
    if base_gate is not None:
        gate_metrics(base, base_gate)
        gate_metrics(tuned, tuned_gate)
        ba = [int(base_gate["threshold"] == 1 and r["agreement_score"] == 1) for r in base]
        ta = [int(tuned_gate["threshold"] == 1 and r["agreement_score"] == 1) for r in tuned]
        result["acceptance_coverage"] = paired_bootstrap(ba, ta, n_resamples=resamples)
        result["correctly_accepted_share"] = paired_bootstrap(
            [a * r["correct"] for a, r in zip(ba, base, strict=True)],
            [a * r["correct"] for a, r in zip(ta, tuned, strict=True)], n_resamples=resamples)
    return result


def select_candidate(candidates: list[dict], expected_validation_ids, *,
                     required_epochs=(1, 2, 3), resamples=2000) -> dict:
    """Select on 200 validation rows, retain every failure and rejection.

    Candidate keys are candidate_id, pack, epochs, learning_rate_multiplier,
    status (complete or failed), and rows. Rejected runs remain in the result.
    Find the best primary point estimate (field F1 for extraction, accuracy
    for coding). Among valid candidates whose paired 95% primary delta to that
    best candidate includes zero, prefer fewer epochs, then primary score,
    exact-match rate, smaller LR, medium before high effort, and candidate ID.
    These intervals are exploratory selection evidence, not held-out claims.
    Distinct request settings need distinct candidate IDs. Final selection
    requires all three epochs for each LR and every run complete or failed;
    diagnostics may explicitly pass required_epochs=None to inspect a subset.
    """
    expected = list(expected_validation_ids)
    if len(expected) != 200 or len(set(expected)) != 200:
        raise ValueError("Exactly 200 unique predeclared validation IDs are required")
    if not candidates or len({c["candidate_id"] for c in candidates}) != len(candidates):
        raise ValueError("Candidate IDs must be nonempty and unique")
    if len({c["pack"] for c in candidates}) != 1:
        raise ValueError("Select each pilot pack independently")
    if candidates[0]["pack"] not in PACKS:
        raise ValueError("Unknown pilot pack")
    if any(c["status"] not in {"complete", "failed"} for c in candidates):
        raise ValueError("Selection waits until every candidate is complete or failed")
    if required_epochs is not None:
        required = set(required_epochs)
        if not required or any(type(ep) is not int or ep not in {1, 2, 3} for ep in required):
            raise ValueError("Required epochs must be drawn from 1, 2 and 3")
        for lr in {c["learning_rate_multiplier"] for c in candidates}:
            present = {c["epochs"] for c in candidates if c["learning_rate_multiplier"] == lr}
            if not required <= present:
                raise ValueError("Selection requires the complete predeclared epoch grid for every learning rate")
    kind = "extract" if candidates[0]["pack"].endswith("extract") else "code"
    metric = "field_f1" if kind == "extract" else "accuracy"
    reports, eligible, sources = [], [], set()
    for candidate in candidates:
        report = {k: candidate[k] for k in ("candidate_id", "pack", "epochs", "learning_rate_multiplier", "status")}
        if not isinstance(candidate["candidate_id"], str) or not candidate["candidate_id"]:
            raise ValueError("Candidate IDs must be nonempty strings")
        report.update({k: candidate[k] for k in ("job_id", "request_options", "data_variant") if k in candidate})
        if type(candidate["epochs"]) is not int or candidate["epochs"] not in {1, 2, 3}:
            raise ValueError("Candidate epochs must be 1, 2 or 3")
        lr = candidate["learning_rate_multiplier"]
        if isinstance(lr, bool) or not isinstance(lr, (float, int)) or not math.isfinite(lr) or lr <= 0:
            raise ValueError("Invalid learning rate multiplier")
        rows = candidate.get("rows", [])
        if candidate["status"] != "complete":
            if any(r.get("split") != "val" for r in rows):
                raise ValueError("Candidate history may contain validation rows only")
            report.update(eligible=False, reason="run not complete", recorded_rows=len(rows))
        else:
            _rows(rows, validation=True, expected_ids=expected)
            if rows[0]["pack"] != candidate["pack"]:
                raise ValueError("Candidate rows belong to another pack")
            sources.add(rows[0]["source_sha256"])
            invalid = sum(r["invalid"] for r in rows)
            exact = sum(r["correct"] for r in rows) / len(rows)
            primary = previous.summarize(rows, kind)[metric]
            allowed = invalid / len(rows) < .01
            report.update(eligible=allowed, validation_n=len(rows), invalid_n=invalid,
                          invalid_rate=invalid / len(rows), exact_match=exact,
                          primary_metric=metric, primary_value=primary,
                          validation_sha256=canonical_hash(rows),
                          reason="eligible" if allowed else "first-attempt invalid rate is not below 1%")
            if allowed:
                eligible.append(report)
        reports.append(report)
    if len(sources) > 1:
        raise ValueError("Candidates were evaluated against different validation sources")
    if len({c["learning_rate_multiplier"] for c in candidates}) > 2:
        raise ValueError("At most two learning rate multipliers may be compared")
    def request_order(report):
        return {"medium": 0, "high": 1}.get(report.get("request_options", {}).get("reasoning_effort"), 2)
    best_order = sorted(eligible, key=lambda r: (-r["primary_value"], -r["exact_match"], r["epochs"],
                                               r["learning_rate_multiplier"], request_order(r), r["candidate_id"]))
    compatible = []
    if best_order:
        by_id = {c["candidate_id"]: c for c in candidates}
        best_id = best_order[0]["candidate_id"]
        best_rows = by_id[best_id]["rows"]
        for report in eligible:
            before, best = _paired_rows(by_id[report["candidate_id"]]["rows"], best_rows)
            if kind == "code":
                interval = paired_bootstrap([r["correct"] for r in before], [r["correct"] for r in best],
                                            n_resamples=resamples)
            else:
                def micro(values):
                    tp, fp, fn = (sum(r["counts"][key] for r in values) for key in ("tp", "fp", "fn"))
                    return 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0
                interval = paired_bootstrap(before, best, metric=micro, n_resamples=resamples)
            within = interval["ci_low"] <= 0 <= interval["ci_high"]
            report.update(paired_primary_delta_to_best=interval,
                          within_best_validation_ci=within,
                          comparison_scope="Exploratory validation selection; intervals are not adjusted for candidate search")
            if within:
                compatible.append(report)
    selected = sorted(compatible, key=lambda r: (r["epochs"], -r["primary_value"], -r["exact_match"],
                                                r["learning_rate_multiplier"], request_order(r), r["candidate_id"]))
    return {"status": "selected" if selected else "no_eligible_candidate",
            "selected_candidate_id": selected[0]["candidate_id"] if selected else None,
            "point_best_candidate_id": best_order[0]["candidate_id"] if best_order else None,
            "within_best_validation_ci": [r["candidate_id"] for r in compatible],
            "selection_split": "val", "validation_n": len(expected),
            "validation_ids_sha256": canonical_hash(sorted(expected)), "runs": reports,
            "primary_metric": metric,
            "required_epochs": sorted(required_epochs) if required_epochs is not None else None,
            "rule": "invalid rate <1%; find best validation field F1 (extraction) or accuracy (coding); prefer fewest epochs among candidates whose paired 95% primary delta to best includes zero, then primary score, exact match, smaller LR, medium before high effort, then ID",
            "selection_inference_note": "Exploratory validation selection with no multiplicity adjustment. Only frozen held-out comparisons can support a reported improvement."}
