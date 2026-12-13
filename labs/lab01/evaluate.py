"""Frozen evaluation and paired evidence for both tracks of Labs 1 and 2.

Live calls must run in an BuildCoordinator durable job. This module never trains,
creates deployments, or writes spend/resource ledgers. Its owner records the
estimate before invoking ``run``. ``inspect`` and ``render`` are offline.
"""
from __future__ import annotations

from fsi_ft.artifacts import read_json, resolve_json, json_exists, content_sha256, compress_json

import argparse
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from contextlib import ExitStack
import csv
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
import hashlib
import html
import json
import math
import os
from pathlib import Path
import time
import threading
import uuid

from jsonschema import Draft202012Validator

from fsi_ft.data import hash_file, read_jsonl
from fsi_ft.evaluate import (canonical_hash, classification_metrics, extraction_metrics,
                             parse_json_object, summarize_telemetry)
from fsi_ft.stats import paired_bootstrap, paired_bootstrap_metric
from labs.lab00.run_cloud import enabled, save, stamp

ROOT = Path(__file__).resolve().parents[2]


def source_sha256(path: Path) -> str:
    """Ignore platform newline conversion, while binding every source character."""
    return hashlib.sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


SCORING_CODE_SHA256 = canonical_hash({
    "pattern_evaluator": source_sha256(Path(__file__)),
    "shared_metrics": source_sha256(ROOT / "harness/fsi_ft/evaluate.py"),
    "shared_statistics": source_sha256(ROOT / "harness/fsi_ft/stats.py"),
})
PACKS = ("a-extract", "b-extract", "a-code", "b-code")
UNTUNED_MODELS = {"gpt-oss-20b", "gpt-oss-120b", "gpt-6-astra"}
OPTIONS = {"max_completion_tokens": 4096}
RATE_SOURCE = "https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management"
TELEMETRY_SOURCE = "https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/01-rft-countdown"

def pairing_caveat(base: dict, tuned: dict) -> str:
    b, t = base["contract"], tuned["contract"]
    versions_differ = b["model_version"] != t["base_model_version"]
    serving_differs = b["serving"] != t["serving"]
    statement = (f"Untuned model: {b['model_id']}, recorded version {b['model_version']}, serving {b['serving']}. "
                 f"Tuned base lineage: {t['base_model_id']}, recorded version {t['base_model_version']}, serving {t['serving']}. ")
    statement += "The recorded version identifiers differ. " if versions_differ else "The recorded version identifiers match. "
    if serving_differs or versions_differ:
        statement += ("Weight identity, runtime and quantization equivalence are UNVERIFIED. "
                      "The observed paired difference does not isolate the effect of fine-tuning.")
    else:
        statement += "The comparison uses matching recorded version and serving identifiers; review the complete deployment provenance."
    return statement


def repository_link(path: str, output: Path, fragment="") -> str:
    return Path(os.path.relpath((ROOT / path).resolve(), output.resolve())).as_posix() + fragment


def locations(pack: str) -> tuple[Path, Path]:
    if pack not in PACKS:
        raise ValueError("Unknown pack")
    lab = "lab01" if pack.endswith("extract") else "lab02"
    return ROOT / "data/packs" / pack, ROOT / "evidence" / lab / ("trackA" if pack[0] == "a" else "trackB")


def verify_pack(pack: str) -> dict:
    data, _ = locations(pack)
    manifest = read_json(data / "manifest.json")
    for relative, expected in manifest["sha256"].items():
        if hash_file(data / relative) != expected:
            raise ValueError(f"Frozen pack changed: {pack}/{relative}")
    for taxonomy in manifest["taxonomies"].values():
        if hash_file(ROOT / taxonomy["file"]) != taxonomy["sha256"]:
            raise ValueError(f"Frozen taxonomy changed: {taxonomy['file']}")
    return manifest


def load_records(pack: str, splits=("val", "test", "realistic"), *, sweep=False) -> list[dict]:
    """Read paired chat/metadata rows; gold never enters the inference messages."""
    data, _ = locations(pack)
    manifest = verify_pack(pack)
    paths = [(split, data / f"{split}.jsonl") for split in splits]
    if any(split not in {"val", "test", "realistic"} for split in splits):
        raise ValueError("Only val, test and realistic may be evaluated")
    if sweep:
        if not pack.endswith("code"):
            raise ValueError("Label sweep is only available for coding packs")
        paths += [("sweep/" + key, data / "label_subsets" / (key + ".jsonl"))
                  for key in sorted(manifest["label_sweep"])]
    records = []
    for split, path in paths:
        rows, metadata = read_jsonl(path), read_jsonl(path.with_suffix(".meta.jsonl"))
        if len(rows) != len(metadata):
            raise ValueError(f"Mismatched metadata: {path.name}")
        subset = None
        if split.startswith("sweep/"):
            subset = read_json(path.with_suffix(".json"))
        for row, meta in zip(rows, metadata, strict=True):
            messages = row["messages"]
            if [m["role"] for m in messages] != ["system", "user", "assistant"]:
                raise ValueError("Pack messages must be system/user/assistant")
            gold = json.loads(messages[-1]["content"])
            if gold != meta["target"]:
                raise ValueError("Gold and metadata disagree")
            subtask = meta["subtask"]
            schema = read_json(ROOT / "data/schemas" / f"{pack}.{subtask}.schema.json")
            if subset:
                schema["properties"]["code"]["enum"] = list(subset["codes"]) + ["UNKNOWN"]
            Draft202012Validator(schema).validate(gold)
            records.append({"id": meta["id"], "split": split, "subtask": subtask,
                            "difficulty": meta["difficulty"], "messages": messages[:-1],
                            "input": messages[1]["content"], "gold": gold, "schema": schema})
    if len({r["id"] for r in records}) != len(records):
        raise ValueError("Evaluation IDs must be unique")
    return records


def receipt_identity(receipt: dict, deployment: str) -> dict:
    required = ("name", "account_sha256", "created_at", "create_requested_at", "accepted_at", "request")
    if receipt.get("name") != deployment or any(not receipt.get(k) for k in required):
        raise ValueError("Managed deployment receipt is incomplete or names another deployment")
    return {k: receipt[k] for k in required}


def read_managed_receipt(path: Path) -> dict:
    # Share the lifecycle writer's bounded Windows PermissionError retry.
    from labs.lab00.managed_base import read_receipt
    return read_receipt(path)


def check_live_receipt(path: Path, identity: dict, *, now=None) -> None:
    receipt = read_managed_receipt(path)
    # Retry time consumes the same freshness and deletion windows.
    now = now or datetime.now(UTC)
    if receipt_identity(receipt, identity["name"]) != identity:
        raise ValueError("Managed deployment incarnation changed")
    if receipt.get("status") != "ready":
        raise ValueError("Managed deployment is not ready")
    updated = datetime.fromisoformat(receipt["updated_at"])
    deadline = datetime.fromisoformat(receipt["delete_by"])
    if not 0 <= (now - updated).total_seconds() <= 180:
        raise ValueError("Managed lifecycle receipt is stale")
    if (deadline - now).total_seconds() < 180:
        raise ValueError("Managed deployment is too close to its deletion deadline")


def request_contract(record: dict, *, endpoint: str, deployment: str, model_id: str,
                     model_version: str, incarnation: str, options: dict) -> dict:
    return {"endpoint_sha256": canonical_hash(endpoint), "deployment": deployment,
            "model_id": model_id, "model_version": model_version, "incarnation_sha256": incarnation,
            "messages": record["messages"], "options": options, "route": "openai/v1"}


def cached_call(record: dict, contract: dict, cache: Path, call, before_call=None, after_save=None) -> dict:
    """Persist every answer before parsing it, including empty/truncated answers."""
    digest = canonical_hash(contract)
    path = cache / f"{digest}.json"
    if path.exists():
        envelope = read_json(path)
        if envelope.get("contract") != contract:
            raise ValueError("Cached request contract was changed")
    else:
        if before_call:
            before_call()
        response = call(contract)
        envelope = {"contract": contract, "response": response, "captured_at": stamp()}
        save(path, envelope)
    response = envelope["response"]
    if not isinstance(response.get("output"), str):
        raise ValueError("Cached response must contain text, including empty text")
    if after_save:
        after_save(response, request_sha256=digest)
    return {**record, **response, "request_sha256": digest, "captured_at": envelope["captured_at"]}


class CostBudget:
    """Durable per-key inference allowance, including outstanding requests.

    Prompt UTF-8 bytes plus 1,024 overhead tokens bound the plain-text request;
    completions reserve the full token cap. SDK retries are disabled when this
    guard is active. An interrupted/failed attempt keeps its full reservation,
    since the client cannot establish that the service did no billable work.
    """
    def __init__(self, directory: Path, price: dict, maximum: float):
        if not price or not math.isfinite(maximum) or maximum <= 0:
            raise ValueError("--max-cost-usd requires a positive allowance and a complete price card")
        if any(type(price.get(key)) not in (int, float) or not math.isfinite(price[key]) or price[key] < 0
               for key in ("input_per_million", "output_per_million")):
            raise ValueError("Inference allowance requires finite, nonnegative input/output rates")
        self.directory, self.price, self.maximum = directory, price, maximum
        self.path = directory / "budget.json"
        self.mutex = threading.Lock()
        self.handle = None
        self.state = {}

    def __enter__(self):
        self.directory.mkdir(parents=True, exist_ok=True)
        try:
            self.handle = (self.directory / "budget.lock").open("a+b")
            self.handle.seek(0)
            if not self.handle.read(1):
                self.handle.write(b"0"); self.handle.flush()
            self.handle.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(self.handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            if self.handle: self.handle.close()
            self.handle = None
            raise ValueError("Another process owns this run key's cost ledger")
        rates = {key: self.price[key] for key in ("input_per_million", "output_per_million")}
        try:
            self.state = read_json(self.path) if self.path.exists() else {"rates": rates, "attempts": []}
            if self.state["rates"] != rates:
                raise ValueError("Cannot change rates in an existing cost ledger")
            recorded = {item["request_sha256"] for item in self.state["attempts"]}
            for path in sorted((self.directory / "responses").glob("*.json")):
                if path.stem in recorded:
                    continue
                envelope = read_json(path)
                if canonical_hash(envelope["contract"]) != path.stem:
                    raise ValueError("Cannot import a mismatched cached request into the cost ledger")
                ceiling = self.ceiling(envelope["contract"])
                cost = self.actual(envelope["response"], ceiling)
                self.state["attempts"].append({"id": "cached-" + path.stem, "request_sha256": path.stem,
                    "reserved_usd": ceiling, "charged_usd": cost, "status": "imported_cached_response"})
            self.state["limit_usd"] = self.maximum
            save(self.path, self.state)
            if self.spent() > self.maximum + 1e-12:
                raise ValueError("Existing paid/cached work already exceeds this allowance")
        except BaseException:
            self.__exit__(None, None, None)
            raise
        return self

    def __exit__(self, *_):
        if self.handle:
            self.handle.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(self.handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.handle.fileno(), fcntl.LOCK_UN)
            self.handle.close(); self.handle = None

    def ceiling(self, request: dict) -> float:
        prompt = len(json.dumps(request["messages"], ensure_ascii=False).encode("utf-8")) + 1024
        completion = request["options"]["max_completion_tokens"]
        return (prompt * self.price["input_per_million"] + completion * self.price["output_per_million"]) / 1e6

    def actual(self, response: dict, ceiling: float) -> float:
        if response.get("error") is not None:
            return ceiling  # A generated-output error has no verified billable usage.
        p, c = response.get("prompt_tokens"), response.get("completion_tokens")
        if type(p) is not int or type(c) is not int or p < 0 or c < 0:
            return ceiling
        return (p * self.price["input_per_million"] + c * self.price["output_per_million"]) / 1e6

    def spent(self) -> float:
        return sum(item["charged_usd"] for item in self.state["attempts"])

    def reserve(self, request: dict) -> str:
        with self.mutex:
            ceiling = self.ceiling(request)
            if self.spent() + ceiling > self.maximum + 1e-12:
                raise ValueError(f"Inference allowance reached: spent/reserved ${self.spent():.4f}, next ceiling ${ceiling:.4f}, limit ${self.maximum:.2f}. Cached outputs are retained.")
            attempt = uuid.uuid4().hex
            self.state["attempts"].append({"id": attempt, "request_sha256": canonical_hash(request),
                "reserved_usd": ceiling, "charged_usd": ceiling, "status": "reserved_before_dispatch", "at": stamp()})
            save(self.path, self.state)
            return attempt

    def settle(self, response: dict, *, request_sha256=None):
        attempt = response.get("_budget_attempt_id")
        if attempt is None:
            return
        with self.mutex:
            item = next((item for item in self.state["attempts"] if item["id"] == attempt), None)
            if item is None:
                raise ValueError("Cached response has an unknown budget attempt")
            if request_sha256 is not None and item["request_sha256"] != request_sha256:
                raise ValueError("Cached response budget attempt belongs to another request")
            cost = self.actual(response, item["reserved_usd"])
            item.update(charged_usd=cost,
                        status="error_response_saved" if response.get("error") is not None else "response_saved",
                        settled_at=stamp())
            save(self.path, self.state)
            if cost > item["reserved_usd"] + 1e-12 or self.spent() > self.maximum + 1e-12:
                raise ValueError("Observed usage exceeded its conservative reservation; stop and reconcile the saved response")

    def report(self):
        return {"limit_usd": self.maximum, "charged_or_reserved_usd": self.spent(),
                "attempts": len(self.state["attempts"]), "sdk_max_retries": 0,
                "pending_reservations": sum(item["status"] == "reserved_before_dispatch" for item in self.state["attempts"]),
                "saved_error_reservations": sum(item["status"] == "error_response_saved" for item in self.state["attempts"]),
                "note": "Includes cached successful usage and full ceilings for unverified usage, including saved error responses; rates are estimates, not invoices."}


class SerialTokenCredential:
    """Keep a tenant/scope-bound token only in memory and serialize refresh.

    Warm once before starting request threads so they do not all launch Azure
    CLI processes concurrently on an initially empty SDK provider cache.
    """
    def __init__(self, credential, tenant: str, scope: str, *, clock=time.time):
        self.credential, self.tenant, self.scope, self.clock = credential, tenant, scope, clock
        self._token = None
        self._lock = threading.Lock()

    def get_token(self, *scopes, **kwargs):
        if scopes != (self.scope,) or kwargs.get("tenant_id", self.tenant) != self.tenant:
            raise ValueError("Token cache cannot cross a tenant or scope")
        with self._lock:
            # Claims challenges must be sent to the underlying credential.
            if kwargs.get("claims"):
                return self.credential.get_token(*scopes, **{**kwargs, "tenant_id": self.tenant})
            if self._token is None or self._token.expires_on <= self.clock() + 300:
                self._token = self.credential.get_token(*scopes, **{**kwargs, "tenant_id": self.tenant})
            return self._token


def rate_limit_delay(error, retry: int, *, now=None) -> float:
    """Use the service's retry delay, including Azure's millisecond headers."""
    headers = error.response.headers
    for name, scale in (("retry-after-ms", .001), ("x-ms-retry-after-ms", .001), ("retry-after", 1.0)):
        raw = headers.get(name)
        if raw is None:
            continue
        try:
            seconds = float(raw) * scale
        except (TypeError, ValueError):
            if name != "retry-after":
                continue
            try:
                when = parsedate_to_datetime(raw)
                if when.tzinfo is None:
                    when = when.replace(tzinfo=UTC)
                seconds = max(0.0, when.timestamp() - (time.time() if now is None else now))
            except (TypeError, ValueError, OverflowError):
                continue
        if math.isfinite(seconds) and seconds >= 0:
            return seconds
    return min(60.0, 2.0 ** retry)


@dataclass(frozen=True)
class GeneratedOutputFailure:
    diagnostics: dict


def generated_output_error(error) -> dict | None:
    """Recognize the two observed HTTP500 output-parser diagnostics, not generic 5xx.

    Never copy arbitrary service bodies, exception text or headers into evidence.
    The SDK may expose either the complete error body or its outer error object.
    """
    from openai import APIStatusError
    if not isinstance(error, APIStatusError) or error.status_code != 500:
        return None
    body = error.body
    if isinstance(body, dict) and isinstance(body.get("error"), dict):
        body = body["error"]
    if not isinstance(body, dict) or not isinstance(body.get("message"), str):
        return None
    try:
        detail = json.loads(body["message"])
    except (ValueError, TypeError):
        return None
    detail = detail.get("error") if isinstance(detail, dict) else None
    if (not isinstance(detail, dict) or not isinstance(detail.get("message"), str) or
            detail.get("type") != "InternalServerError" or detail.get("code") != 500):
        return None
    message = detail["message"]
    if message == "Unknown role: assistant<|channel|>commentary":
        safe_message = {"code": "unknown_assistant_role", "message": message}
    elif (message.startswith('unexpected tokens remaining in message header: Some("<|constrain|>') and
          message.endswith('\")')):
        safe_message = {"code": "unexpected_message_header_tokens",
                        "message": "unexpected tokens remaining in message header: Some(...)",
                        "message_sha256": hashlib.sha256(message.encode("utf-8")).hexdigest(),
                        "payload_redacted": True}
    else:
        return None
    return {"kind": "generated_output_parser_error", "http_status": 500,
            **safe_message,
            "output_basis": "Empty sentinel because no assistant response was returned",
            "retry_policy": "not retried"}


def generated_output_response(failure: GeneratedOutputFailure, latency_seconds, attempt=None) -> dict:
    """Use an invalid empty output with unknown usage; retain this failed case."""
    return {"output": "", "latency_seconds": latency_seconds,
            "prompt_tokens": None, "completion_tokens": None, "total_tokens": None,
            "finish_reason": "generated_output_error", "response_id": None,
            "model_reported": None, "request_id": None, "error": failure.diagnostics,
            **({"_budget_attempt_id": attempt} if attempt is not None else {})}


def rate_limited_request(create, request: dict, budget=None, *, max_retries=5, sleep=time.sleep):
    """Retry HTTP429 only; return the observed output-parser error without retry."""
    from openai import APIStatusError, RateLimitError
    if type(max_retries) is not int or not 0 <= max_retries <= 5:
        raise ValueError("Rate-limit retries must be an integer from zero to five")
    for retry in range(max_retries + 1):
        attempt = budget.reserve(request) if budget else None
        try:
            return create(), attempt
        except RateLimitError as error:
            if error.status_code != 429 or retry == max_retries:
                raise
            # Retain this attempt's full reservation: no successful usage receipt exists.
            delay = rate_limit_delay(error, retry)
            print(json.dumps({"event": "rate_limit_wait", "retry": retry + 1,
                              "maximum_retries": max_retries, "delay_seconds": delay}), flush=True)
            sleep(delay)
        except APIStatusError as error:
            diagnostics = generated_output_error(error)
            if diagnostics is None:
                raise
            return GeneratedOutputFailure(diagnostics), attempt


def scalar_leaves(value, prefix="") -> dict:
    """Paths for UNKNOWN accounting, including nested issue and page arrays."""
    if isinstance(value, dict):
        return {leaf: item for key, child in value.items()
                for leaf, item in scalar_leaves(child, f"{prefix}.{key}" if prefix else key).items()}
    if isinstance(value, list):
        return {leaf: item for index, child in enumerate(value)
                for leaf, item in scalar_leaves(child, f"{prefix}[{index}]").items()}
    return {prefix: value}


def score_row(row: dict, kind: str) -> dict:
    parsed = parse_json_object(row["output"])
    valid = parsed is not None and not list(Draft202012Validator(row["schema"]).iter_errors(parsed))
    result = {**row, "parsed": parsed, "schema_valid": valid}
    if kind == "code":
        code = parsed.get("code") if valid else "<INVALID>"
        result.update(prediction=code, correct=code == row["gold"]["code"],
                      gate_score=int(valid and code != "UNKNOWN"))
    else:
        metrics = extraction_metrics([row["gold"]], [row["output"]])
        predicted_leaves = scalar_leaves(parsed or {})
        gold_leaves = scalar_leaves(row["gold"])
        predicted_unknown = sum(v == "UNKNOWN" for v in predicted_leaves.values())
        correct_unknown = sum(v == "UNKNOWN" and gold_leaves.get(k) == "UNKNOWN"
                              for k, v in predicted_leaves.items())
        known_gold = sum(v != "UNKNOWN" for v in gold_leaves.values())
        result.update(prediction=parsed, correct=metrics["record_exact_match"] == 1,
                      counts=metrics["counts"], fields=metrics["per_field"],
                      predicted_unknown=predicted_unknown, correct_unknown=correct_unknown,
                      known_gold=known_gold,
                      gate_score=int(valid and all(v != "UNKNOWN" for v in predicted_leaves.values())))
    return result


def calibrate_gate(rows: list[dict]) -> dict:
    validation = [r for r in rows if r["split"] == "val"]
    if not validation:
        return {"status": "unavailable", "reason": "No validation split was evaluated", "threshold": None}
    selected = [r for r in validation if r["gate_score"] == 1]
    precision = sum(r["correct"] for r in selected) / len(selected) if selected else None
    threshold = 1 if precision is not None and precision >= .99 else None
    return {"status": "calibrated", "threshold": threshold, "target_precision": .99,
            "calibration_n": len(validation), "eligible_n": len(selected), "precision": precision,
            "calibration_sha256": canonical_hash([{k: r[k] for k in ("id", "gold", "messages")} for r in validation]),
            "score_definition": "1 for schema-valid output with no UNKNOWN; 0 otherwise",
            "selection": "Accept score 1 only if its validation precision reaches 99%; otherwise accept none",
            "note": "This binary gate is conservative. Validation and held-out precision are empirical, not guarantees."}


def gate_metrics(rows: list[dict], gate: dict) -> dict:
    accepted = [r for r in rows if gate.get("threshold") is not None and r["gate_score"] >= gate["threshold"]]
    precision = sum(r["correct"] for r in accepted) / len(accepted) if accepted else None
    share = len(accepted) / len(rows)
    safe_share = share if precision is not None and precision >= .99 else 0
    return {"accepted_n": len(accepted), "coverage": share, "precision": precision,
            "target_precision": .99, "target_met": precision is not None and precision >= .99,
            "auto_share_at_99pct_precision": safe_share,
            "review_minutes_saved_per_1000": safe_share * 1000 * 3,
            "review_minutes_assumption": "3 minutes per automatically accepted record; scenario estimate, not measured"}


def parent_map(pack: str) -> dict:
    manifest = verify_pack(pack)
    parents = {"UNKNOWN": "UNKNOWN"}
    for taxonomy in manifest["taxonomies"].values():
        value = read_json(ROOT / taxonomy["file"])
        parents.update({x["code"]: x.get("parent", x["code"]) for x in value["labels"]})
    return parents


def correct_untuned_lineage(contract: dict) -> dict | None:
    """Repair the old CLI default from the recorded, explicit untuned model ID.

    Request identity excludes lineage metadata, so this never changes or
    reattributes an inference request. Tuned/custom IDs are never inferred.
    """
    if contract["model_id"] not in UNTUNED_MODELS:
        return None
    before = {k: contract[k] for k in ("base_model_id", "base_model_version")}
    after = {"base_model_id": contract["model_id"], "base_model_version": contract["model_version"]}
    if before == after:
        return None
    contract.update(after)
    return {"at": stamp(), "before": before, "after": after,
            "reason": "Corrected legacy CLI lineage defaults using this run's explicit untuned model ID/version. Request hashes and cached answers are unchanged."}


def summarize(rows: list[dict], kind: str, *, gate=None, parents=None) -> dict:
    if not rows:
        raise ValueError("Cannot summarize an empty set")
    if kind == "code":
        labels = sorted({r["subtask"] + "::" + code for r in rows for code in r["schema"]["properties"]["code"]["enum"]})
        gold = [r["subtask"] + "::" + r["gold"]["code"] for r in rows]
        pred = [r["subtask"] + "::" + r["prediction"] for r in rows]
        result = classification_metrics(gold, pred, labels)
        parents = parents or {}
        result["parent_accuracy"] = sum(r["schema_valid"] and parents.get(r["prediction"], r["prediction"]) ==
            parents.get(r["gold"]["code"], r["gold"]["code"]) for r in rows) / len(rows)
        supported = [v["recall"] for v in result["per_class"].values() if v["support"]]
        result["lowest_supported_class_recall"] = min(supported) if supported else None
        result["macro_f1_scope"] = "All allowed labels, including labels with zero held-out support"
    else:
        totals = Counter()
        fields = {}
        for row in rows:
            totals.update(row["counts"])
        for subtask in sorted({r["subtask"] for r in rows}):
            selected = [r for r in rows if r["subtask"] == subtask]
            metric = extraction_metrics([r["gold"] for r in selected], [r["output"] for r in selected])
            fields.update({subtask + "." + k: v for k, v in metric["per_field"].items()})
        tp, fp, fn = (totals[x] for x in ("tp", "fp", "fn"))
        unknown = sum(r["predicted_unknown"] for r in rows)
        result = {"n": len(rows), "field_f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0,
                  "field_precision": tp / (tp + fp) if tp + fp else 0,
                  "field_recall": tp / (tp + fn) if tp + fn else 0,
                  "json_validity": totals["valid"] / len(rows),
                  "schema_validity": sum(r["schema_valid"] for r in rows) / len(rows),
                  "record_exact_match": totals["exact"] / len(rows),
                  "invented_field_rate": totals["invented"] / totals["asserted"] if totals["asserted"] else 0,
                  "abstention_precision": sum(r["correct_unknown"] for r in rows) / unknown if unknown else None,
                  "predicted_unknown_fields": unknown, "per_field": fields, "counts": dict(totals)}
    if gate is not None:
        result["gate"] = gate_metrics(rows, gate)
    result["finish_reasons"] = dict(Counter(str(r.get("finish_reason")) for r in rows))
    result["request_failures"] = sum(r.get("error") is not None for r in rows)
    return result


def run_live(args) -> dict:
    from azure.identity import AzureCliCredential
    from fsi_ft.clients import make_client, _response_diagnostics, TOKEN_SCOPE
    from fsi_ft.config import Settings
    enabled()
    cfg = Settings.load(ROOT / ".env")
    if cfg.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = cfg.azure_config_dir
    price = None
    if args.price_key:
        card = read_json(args.price_file)
        price = card.get("prices", card)[args.price_key]
        if args.serving == "managed" and (price.get("input_per_million") != 0 or price.get("output_per_million") != 0):
            raise ValueError("Managed Compute must use a GPU hosting card with zero token rates")
    # Price validation happens before a single paid request.
    from fsi_ft.evaluate import estimate_cost
    estimate_cost(0, 0, 1, price, hosting_hours=args.hosting_hours, amortization_items=args.amortization_items)
    if args.max_cost_usd is not None and (price is None or args.serving == "managed"):
        raise ValueError("The inference allowance requires a serverless price card; managed lifetime is guarded by its lifecycle")
    manifest = verify_pack(args.pack)
    records = load_records(args.pack, args.splits.split(","), sweep=args.sweep)
    complete = args.limit is None
    if args.limit is not None:
        if args.limit < 1:
            raise ValueError("--limit must be positive")
        records = records[:args.limit]
    identity = None
    if args.deployment_receipt:
        receipt = read_managed_receipt(args.deployment_receipt)
        identity = receipt_identity(receipt, args.deployment)
        if identity["account_sha256"] != hashlib.sha256(cfg.account_resource_id.encode()).hexdigest():
            raise ValueError("Managed receipt belongs to another account")
        incarnation = canonical_hash(identity)
    elif args.incarnation:
        incarnation = canonical_hash(args.incarnation)
    else:
        raise ValueError("Supply --deployment-receipt or --incarnation to identify this deployment creation")
    if args.serving == "managed" and not args.deployment_receipt:
        raise ValueError("Managed inference requires a current lifecycle receipt")
    _, evidence = locations(args.pack)
    key = args.key + ("-smoke" if not complete else "")
    local = ROOT / "outputs" / "pattern-evaluation" / args.pack / key
    contract = {"pack": args.pack, "deployment": args.deployment, "model_id": args.model_id,
                "model_version": args.model_version, "base_model_id": args.base_model_id or args.model_id,
                "base_model_version": args.base_model_version or args.model_version, "serving": args.serving,
                "incarnation_sha256": incarnation, "endpoint_sha256": canonical_hash(cfg.openai_endpoint),
                "options": OPTIONS, "frozen_hashes": manifest["sha256"],
                "taxonomy_hashes": {k: v["sha256"] for k, v in manifest["taxonomies"].items()}}
    prior = local / "contract.json"
    if prior.exists():
        previous = read_json(prior)
        if previous != contract:
            correction = correct_untuned_lineage(previous)
            if previous != contract:
                raise ValueError("Run key belongs to another request contract. Choose a new --key.")
            if correction:
                journal = local / "lineage-corrections.json"
                history = read_json(journal) if journal.exists() else []
                save(journal, history + [correction])
    save(prior, contract)
    cache = local / "responses"
    before = (lambda: check_live_receipt(args.deployment_receipt, identity)) if identity else None
    rows = [None] * len(records)
    budget = None
    with ExitStack() as stack:
        if args.max_cost_usd is not None:
            budget = stack.enter_context(CostBudget(local, price, args.max_cost_usd))
        credential = SerialTokenCredential(
            AzureCliCredential(tenant_id=cfg.tenant_id, process_timeout=120), cfg.tenant_id, TOKEN_SCOPE)
        credential.get_token(TOKEN_SCOPE, tenant_id=cfg.tenant_id)
        print(json.dumps({"event": "credential_warmed", "pack": args.pack, "key": key}), flush=True)
        client = stack.enter_context(make_client(cfg, timeout=120, max_retries=0,
                     credential=credential))
        def call(request):
            started = time.perf_counter()
            response, attempt = rate_limited_request(
                lambda: client.chat.completions.create(model=args.deployment, messages=request["messages"], **OPTIONS),
                request, budget)
            if isinstance(response, GeneratedOutputFailure):
                return generated_output_response(response, time.perf_counter() - started, attempt)
            if not response.choices:
                raise ValueError("Response omitted choices")
            choice = response.choices[0]
            usage = response.usage
            return {"output": choice.message.content or "", "latency_seconds": time.perf_counter() - started,
                    "prompt_tokens": usage.prompt_tokens if usage else None,
                    "completion_tokens": usage.completion_tokens if usage else None,
                    "total_tokens": usage.total_tokens if usage else None,
                    "finish_reason": choice.finish_reason, "response_id": response.id,
                    "model_reported": response.model, "request_id": getattr(response, "_request_id", None),
                    "response_diagnostics": _response_diagnostics(choice, usage),
                    **({"_budget_attempt_id": attempt} if budget else {})}
        def one(record):
            request = request_contract(record, endpoint=cfg.openai_endpoint, deployment=args.deployment,
                                       model_id=args.model_id, model_version=args.model_version,
                                       incarnation=incarnation, options=OPTIONS)
            return score_row(cached_call(record, request, cache, call, before, budget.settle if budget else None), manifest["kind"])
        pending, cursor, done = {}, 0, 0
        pool = ThreadPoolExecutor(max_workers=args.concurrency)
        try:
            while cursor < len(records) or pending:
                while cursor < len(records) and len(pending) < args.concurrency:
                    pending[pool.submit(one, records[cursor])] = cursor
                    cursor += 1
                finished, _ = wait(pending, return_when=FIRST_COMPLETED)
                for future in finished:
                    rows[pending.pop(future)] = future.result()
                    done += 1
                    if done % 20 == 0 or done == len(records):
                        print(json.dumps({"pack": args.pack, "key": key, "completed": done, "total": len(records)}), flush=True)
        finally:
            pool.shutdown(wait=True, cancel_futures=True)
    gate = calibrate_gate(rows)
    parents = parent_map(args.pack)
    groups = {split: [r for r in rows if r["split"] == split] for split in sorted({r["split"] for r in rows})}
    value = {"schema_version": 1, "created_at": stamp(), "contract": contract, "complete": complete,
             "kind": manifest["kind"], "key": key, "rows": rows, "gate": gate,
             "data_sha256": canonical_hash(records),
             "scoring_code_sha256": SCORING_CODE_SHA256,
             "metrics": {split: summarize(selected, manifest["kind"], gate=gate, parents=parents) for split, selected in groups.items()},
             "telemetry": {split: summarize_telemetry(selected, price, hosting_hours=args.hosting_hours,
                              amortization_items=args.amortization_items) for split, selected in groups.items()}}
    if budget:
        value["inference_allowance"] = budget.report()
    save(evidence / "runs" / f"{key}.json", value)
    stored = compress_json(evidence / "runs" / f"{key}.json", replace_existing=True)
    return {"pack": args.pack, "key": key, "records": len(rows), "output": stored.relative_to(ROOT).as_posix()}


def rescore_run(args) -> dict:
    """Recompute derived metrics from preserved responses, with no cloud calls."""
    _, evidence = locations(args.pack)
    path = evidence / "runs" / f"{args.key}.json"
    run = read_json(path)
    correction = correct_untuned_lineage(run["contract"])
    if correction:
        run.setdefault("lineage_corrections", []).append(correction)
    manifest = verify_pack(args.pack)
    if run["contract"]["frozen_hashes"] != manifest["sha256"]:
        raise ValueError("Saved run uses another frozen pack")
    splits = sorted({r["split"] for r in run["rows"] if not r["split"].startswith("sweep/")})
    expected = load_records(args.pack, splits, sweep=any(r["split"].startswith("sweep/") for r in run["rows"]))
    expected_by_id = {r["id"]: r for r in expected}
    for row in run["rows"]:
        if row["id"] not in expected_by_id or any(row[k] != v for k, v in expected_by_id[row["id"]].items()):
            raise ValueError("Saved row does not match frozen data")
        c = run["contract"]
        request = {"endpoint_sha256": c["endpoint_sha256"], "deployment": c["deployment"],
                   "model_id": c["model_id"], "model_version": c["model_version"],
                   "incarnation_sha256": c["incarnation_sha256"], "messages": row["messages"],
                   "options": c["options"], "route": "openai/v1"}
        if canonical_hash(request) != row["request_sha256"]:
            raise ValueError("Saved row request does not match its deployment contract")
    run["rows"] = [score_row(row, run["kind"]) for row in run["rows"]]
    run["gate"] = calibrate_gate(run["rows"])
    parents = parent_map(args.pack)
    run["metrics"] = {split: summarize([r for r in run["rows"] if r["split"] == split], run["kind"], gate=run["gate"], parents=parents)
                      for split in sorted({r["split"] for r in run["rows"]})}
    run["scoring_code_sha256"] = SCORING_CODE_SHA256
    run["rescored_at"] = stamp()
    save(path, run)
    stored = compress_json(path, replace_existing=True)
    return {"path": str(stored), "records": len(run["rows"]), "cloud_calls": 0}


def check_pair(base: dict, tuned: dict) -> None:
    if not base.get("complete") or not tuned.get("complete"):
        raise ValueError("Smoke or partial runs cannot produce the final evidence pack")
    for key in ("pack", "frozen_hashes", "taxonomy_hashes", "options"):
        if base["contract"].get(key) != tuned["contract"].get(key):
            raise ValueError(f"Paired runs have different {key}")
    if base["contract"]["model_id"] != "gpt-oss-20b" or tuned["contract"]["base_model_id"] != "gpt-oss-20b":
        raise ValueError("Final pairing requires untuned gpt-oss-20b and its tuned lineage")
    if base["contract"]["model_id"] == tuned["contract"]["model_id"]:
        raise ValueError("Tuned model must have a distinct model ID")
    for run, fields in ((base, ("model_version", "base_model_version", "serving")),
                        (tuned, ("model_version", "base_model_version", "serving"))):
        if any(not isinstance(run["contract"].get(field), str) or not run["contract"][field].strip() for field in fields):
            raise ValueError("Pairing requires explicit nonempty version and serving identifiers")
    if base["contract"]["base_model_version"] != base["contract"]["model_version"]:
        raise ValueError("Untuned baseline lineage must match its own recorded model version; run offline rescore")
    if base["scoring_code_sha256"] != tuned["scoring_code_sha256"]:
        raise ValueError("Score both runs with the same evaluator version")
    for run in (base, tuned):
        frozen = [{k: r[k] for k in ("id", "split", "subtask", "difficulty", "messages", "input", "gold", "schema")} for r in run["rows"]]
        if canonical_hash(frozen) != run["data_sha256"]:
            raise ValueError("Run data hash does not match its rows")
        if not {"val", "test", "realistic"} <= {r["split"] for r in run["rows"]}:
            raise ValueError("Final evidence requires val, test and realistic splits")
    b = {r["id"]: r for r in base["rows"]}
    t = {r["id"]: r for r in tuned["rows"]}
    if len(b) != len(base["rows"]) or len(t) != len(tuned["rows"]) or set(b) != set(t):
        raise ValueError("Paired runs must contain the same unique case IDs")
    for key in b:
        for field in ("split", "messages", "input", "gold", "schema"):
            if b[key][field] != t[key][field]:
                raise ValueError(f"Paired item {key} has different {field}")


def validate_frozen_run(run: dict, pack: str) -> None:
    """Check every mandatory ID/input/prompt and request, not only presence."""
    manifest = verify_pack(pack)
    if not run.get("complete") or run["contract"]["pack"] != pack:
        raise ValueError("Expected a complete run for this pack")
    if run["contract"]["frozen_hashes"] != manifest["sha256"]:
        raise ValueError("Run differs from the current frozen manifest")
    expected = load_records(pack, sweep=any(r["split"].startswith("sweep/") for r in run["rows"]))
    expected_by_id = {r["id"]: r for r in expected}
    if len(run["rows"]) != len(expected) or {r["id"] for r in run["rows"]} != set(expected_by_id):
        raise ValueError("Run must contain every frozen validation, test, realistic and requested sweep item")
    c = run["contract"]
    for row in run["rows"]:
        if any(row.get(k) != v for k, v in expected_by_id[row["id"]].items()):
            raise ValueError("Result input, gold, schema or prompt differs from frozen pack")
        request = {"endpoint_sha256": c["endpoint_sha256"], "deployment": c["deployment"],
                   "model_id": c["model_id"], "model_version": c["model_version"],
                   "incarnation_sha256": c["incarnation_sha256"], "messages": row["messages"],
                   "options": c["options"], "route": "openai/v1"}
        if canonical_hash(request) != row["request_sha256"]:
            raise ValueError("Result request differs from recorded deployment contract")


def compare_split(base: list[dict], tuned: list[dict], kind: str, *, resamples=2000) -> dict:
    tuned_map = {r["id"]: r for r in tuned}
    tuned = [tuned_map[r["id"]] for r in base]
    result = {"record_exact_match" if kind == "extract" else "accuracy":
              paired_bootstrap([r["correct"] for r in base], [r["correct"] for r in tuned], n_resamples=resamples)}
    if kind == "extract":
        def micro(rows):
            counts = Counter()
            for row in rows:
                counts.update(row["counts"])
            tp, fp, fn = (counts[k] for k in ("tp", "fp", "fn"))
            return 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0
        result["field_f1"] = paired_bootstrap(base, tuned, metric=micro, n_resamples=resamples)
    else:
        labels = sorted({r["subtask"] + "::" + code for r in base for code in r["schema"]["properties"]["code"]["enum"]})
        gold = [r["subtask"] + "::" + r["gold"]["code"] for r in base]
        def macro(g, p):
            # Avoid materializing a full confusion matrix for every bootstrap draw.
            gc, pc, pairs = Counter(g), Counter(p), Counter(zip(g, p))
            return sum(2 * pairs[label, label] / (gc[label] + pc[label])
                       if gc[label] + pc[label] else 0 for label in labels) / len(labels)
        result["macro_f1"] = paired_bootstrap_metric(gold,
            [r["subtask"] + "::" + r["prediction"] for r in base],
            [r["subtask"] + "::" + r["prediction"] for r in tuned], macro, n_resamples=resamples)
    return result


def fmt(value):
    return "unavailable" if value is None else f"{value:.4f}" if isinstance(value, (float, int)) else str(value)


def training_telemetry(path: Path | None) -> dict:
    """Normalize the public training summary and its CSVs, without cloud calls."""
    if path is None:
        return {}
    source = read_json(path)
    allowed = {"at", "job_id", "status", "model", "model_id", "model_version", "base_model_version",
               "fine_tuned_model", "hyperparameters", "requested_hyperparameters", "service_reported_hyperparameters", "trained_tokens", "billed_training_tokens",
               "training_cost_estimate_usd", "cost_basis", "price_source", "rate_as_of", "rate_usd_per_million",
                 "training_type", "requested_training_type", "seed", "result_files", "training_curve"}
    result = {key: value for key, value in source.items() if key in allowed}
    observations = list(result.get("training_curve", []))
    files = []
    for relative in result.get("result_files", []):
        if not isinstance(relative, str):
            continue
        csv_path = (ROOT / relative).resolve()
        if not csv_path.is_relative_to(ROOT.resolve()) or not csv_path.is_file() or csv_path.suffix.lower() != ".csv":
            raise ValueError("Training result CSV must be an existing repository file")
        files.append({"path": csv_path.relative_to(ROOT).as_posix(), "sha256": hash_file(csv_path)})
        with csv_path.open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                step = row.get("step") or row.get("steps")
                loss = row.get("train_loss") or row.get("training_loss")
                valid = row.get("valid_loss") or row.get("validation_loss") or row.get("eval_loss")
                if step in (None, "") or (loss in (None, "") and valid in (None, "")):
                    continue
                item = {"step": float(step)}
                if loss not in (None, ""):
                    item["train_loss"] = float(loss)
                if valid not in (None, ""):
                    item["valid_loss"] = float(valid)
                observations.append(item)
    if any(not math.isfinite(float(point[field])) for point in observations for field in point):
        raise ValueError("Training curve contains non-finite observations")
    result["training_curve"] = sorted(observations, key=lambda point: point["step"])
    result["result_file_hashes"] = files
    return result


def check_training_lineage(training: dict, tuned: dict) -> str | None:
    """Bind supplied training telemetry to the successful tuned artifact."""
    if training.get("status") != "succeeded":
        raise ValueError("Training receipt must report status succeeded")
    model_ids = [training[key] for key in ("model_id", "fine_tuned_model") if training.get(key)]
    if not model_ids or any(model != tuned["contract"]["model_id"] for model in model_ids):
        raise ValueError("Training receipt model does not match the tuned run")
    version = training.get("base_model_version")
    if version == "UNREPORTED":
        return ("Training receipt base model version is UNREPORTED. Its lineage matches the tuned model ID, "
                "but the recorded training-base version could not be independently checked against this receipt.")
    if not isinstance(version, str) or not version.strip() or version != tuned["contract"]["base_model_version"]:
        raise ValueError("Training receipt base model version does not match the tuned run")
    return None


def render_pack(args) -> dict:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    _, evidence = locations(args.pack)
    base = read_json(evidence / "runs" / f"{args.base_key}.json")
    tuned = read_json(evidence / "runs" / f"{args.tuned_key}.json")
    check_pair(base, tuned)
    validate_frozen_run(base, args.pack)
    validate_frozen_run(tuned, args.pack)
    if base["kind"] == "code" and not any(r["split"].startswith("sweep/") for r in base["rows"]):
        raise ValueError("Final Lab 2 pack requires both models' label-space sweep")
    training = training_telemetry(args.training_receipt)
    training_caveat = check_training_lineage(training, tuned) if args.training_receipt is not None else None
    if training_caveat:
        training["lineage_caveat"] = training_caveat
    output = args.output_dir or evidence
    caveat = pairing_caveat(base, tuned)
    checks_link = repository_link("evidence/CHECKS.md", output)
    plan_link = repository_link("the build plan (not published)", output, "#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab")
    cross_contract = (base["contract"]["serving"] != tuned["contract"]["serving"] or
                      base["contract"]["model_version"] != tuned["contract"]["base_model_version"])
    output.mkdir(parents=True, exist_ok=True)
    charts = output / "charts"
    charts.mkdir(exist_ok=True)
    kind = base["kind"]
    keys = ["field_f1", "record_exact_match", "json_validity", "schema_validity", "invented_field_rate", "abstention_precision"] if kind == "extract" else ["accuracy", "macro_f1", "parent_accuracy", "invalid_label_rate", "lowest_per_class_recall", "lowest_supported_class_recall"]
    runs = {args.base_key: base, args.tuned_key: tuned}
    comparator_keys = args.comparator_key or ["oss120b", "frontier"]
    if len(comparator_keys) != 2 or len(set(comparator_keys)) != 2:
        raise ValueError("Exactly two distinct comparator keys are required")
    for key in comparator_keys:
        path = evidence / "runs" / f"{key}.json"
        if json_exists(path):
            run = read_json(path)
            validate_frozen_run(run, args.pack)
            for field in ("pack", "frozen_hashes", "taxonomy_hashes", "options"):
                if run["contract"].get(field) != base["contract"].get(field):
                    raise ValueError(f"Comparator {key} has incompatible {field}")
            runs[key] = run
        else:
            raise ValueError(f"Final evidence requires the {key} comparator run")
    if any(run["scoring_code_sha256"] != SCORING_CODE_SHA256 for run in runs.values()):
        raise ValueError("The evaluator has changed. Run offline rescore for each role before rendering.")
    fixture = any(run.get("fixture", False) for run in runs.values())
    if fixture and not all(run.get("fixture", False) for run in runs.values()):
        raise ValueError("Fixture and live runs cannot be combined")
    def save_figure(fig, path, dpi=160):
        if fixture:
            fig.suptitle("FIXTURE ONLY: generated outputs for render verification", color="#9f2222", fontsize=12)
        fig.tight_layout(rect=(0, 0, 1, .96) if fixture else None)
        fig.savefig(path, dpi=dpi)
        plt.close(fig)
    intervals = {}
    lines = [f"# {args.pack}: paired evaluation", "", *( ["**FIXTURE: fabricated outputs used only to test rendering. No cloud results.**", ""] if fixture else []), f"Generated {stamp()}.", "", caveat,
             f"[Serving provenance]({checks_link}).", "", *([training_caveat, ""] if training_caveat else []), "Synthetic results are always shown beside the 20-item realistic set. The realistic set is agent-written and is **not human gold**.", "",
             "| Model | Split | n | " + " | ".join(keys) + " |", "|---|---|---:|" + "---:|" * len(keys)]
    for key, run in runs.items():
        for split in ("test", "realistic"):
            metric = run["metrics"][split]
            lines.append(f"| {key} | {split} | {metric['n']} | " + " | ".join(fmt(metric.get(m)) for m in keys) + " |")
    failures = [(key, split, run) for key, run in runs.items() for split in sorted(run["metrics"])
                if run["metrics"][split].get("request_failures", 0)]
    if failures:
        lines += ["", "## Request failures", "",
                  "The service returned no assistant output for these requests. Each saved error is an invalid empty-output sentinel, remains in the quality and paired denominators, and is not retried. Missing usage stays unavailable; its full inference reservation is retained. Latency summaries use only known observations.", "",
                  "| Model | Split | Failed requests / n | Usage observations / n | Latency observations / n |",
                  "|---|---|---:|---:|---:|"]
        for key, split, run in failures:
            metric, telemetry = run["metrics"][split], run["telemetry"][split]
            n = metric["n"]
            lines.append(f"| {key} | {split} | {metric['request_failures']} / {n} | {telemetry['token_observations']} / {n} | {telemetry['latency_observations']} / {n} |")
    lines += ["", "## Paired tuned minus base", "", "| Split | Metric | Difference | 95% interval | Assessment |", "|---|---|---:|---|---|"]
    for split in ("test", "realistic"):
        b = [r for r in base["rows"] if r["split"] == split]
        t = [r for r in tuned["rows"] if r["split"] == split]
        intervals[split] = compare_split(b, t, kind, resamples=args.resamples)
        for name, ci in intervals[split].items():
            conclusion = ci["conclusion"]
            if cross_contract and conclusion == "improvement":
                conclusion = "observed favorable difference; tuning effect not isolated"
            elif cross_contract and conclusion == "regression":
                conclusion = "observed unfavorable difference; tuning effect not isolated"
            lines.append(f"| {split} | {name} | {ci['delta']:.4f} | [{ci['low']:.4f}, {ci['high']:.4f}] | {conclusion} |")
    lines += ["", "The paired percentile bootstrap uses independent document resampling, 95% confidence, seed 42. Template correlation can make these intervals optimistic. A difference whose interval includes zero is reported as no significant difference.", "",
              "## Validation-selected gate", "", "The score is 1 only for a schema-valid answer with no UNKNOWN. The frozen threshold accepts that group only when its validation precision reaches 99%. Otherwise all records go to review. This preserves the original prompt. It is an empirical gate, not a probability model or a precision guarantee.", "",
              "| Model | Validation precision | Threshold | Test auto share | Test precision | Realistic auto share | Realistic precision |", "|---|---:|---|---:|---:|---:|---:|"]
    for key, run in runs.items():
        gate = run["gate"]
        tg, rg = run["metrics"]["test"]["gate"], run["metrics"]["realistic"]["gate"]
        lines.append(f"| {key} | {fmt(gate.get('precision'))} | {gate.get('threshold') if gate.get('threshold') is not None else 'accept none'} | {fmt(tg['coverage'])} | {fmt(tg['precision'])} | {fmt(rg['coverage'])} | {fmt(rg['precision'])} |")
    lines += ["", "## Provenance", "", "| Model | Deployment | Model ID | Version |", "|---|---|---|---|"]
    for key, run in runs.items():
        c = run["contract"]
        lines.append(f"| {key} | {c['deployment']} | {c['model_id']} | {c['model_version']} |")
    lines += ["", "Field/class details: [before and after table](field-class-details.md)."]
    lines += ["", f"Frozen test SHA-256: `{base['contract']['frozen_hashes']['test.jsonl']}`.",
              f"Realistic SHA-256: `{base['contract']['frozen_hashes']['realistic.jsonl']}`.", "", "## Sources", "",
              f"- [Workshop evidence contract]({plan_link})",
              f"- [Training telemetry limitations]({TELEMETRY_SOURCE})", f"- [Cost management]({RATE_SOURCE})"]
    text = "\n".join(lines) + "\n"
    (output / "scorecard.md").write_text(text, encoding="utf-8")
    import mistune
    page = "<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><title>Pattern lab scorecard</title><style>body{font:16px system-ui;max-width:1200px;margin:2rem auto;padding:1rem}table{border-collapse:collapse;display:block;overflow-x:auto}td,th{border:1px solid #bbb;padding:.5rem}code{overflow-wrap:anywhere}</style><body>" + mistune.create_markdown(escape=True, plugins=["table"])(text) + "</body></html>"
    (output / "scorecard.html").write_text(page, encoding="utf-8")
    for split in ("test", "realistic"):
        fig, ax = plt.subplots(figsize=(10, 4))
        shown = [key for key in keys if base["metrics"][split].get(key) is not None and tuned["metrics"][split].get(key) is not None]
        xs = list(range(len(shown)))
        ax.bar([x - .2 for x in xs], [base["metrics"][split][k] for k in shown], .4, label="Base")
        ax.bar([x + .2 for x in xs], [tuned["metrics"][split][k] for k in shown], .4, label="Tuned")
        ax.set_xticks(xs, [k.replace("_", " ") for k in shown], rotation=20, ha="right")
        ax.set_ylim(0, 1.05); ax.set_title(args.pack + ": " + split + (" (not human gold)" if split == "realistic" else " (synthetic)")); ax.legend()
        save_figure(fig, charts / f"{split}-metrics.png")
    per_key = "per_field" if kind == "extract" else "per_class"
    metric_name = "exact_match" if kind == "extract" else "recall"
    detail_lines = [f"# {args.pack}: field/class details", "", "Each split is reported separately. The realistic split is not human gold.", "",
                    "| Split | Field or class | Base support | Base " + metric_name + " | Tuned " + metric_name + " | Base F1 | Tuned F1 |",
                    "|---|---|---:|---:|---:|---:|---:|"]
    for split in ("test", "realistic"):
        before, after = base["metrics"][split][per_key], tuned["metrics"][split][per_key]
        for name in sorted(before):
            bmetric, tmetric = before[name], after[name]
            detail_lines.append(f"| {split} | {name} | {bmetric['support']} | {fmt(bmetric[metric_name])} | {fmt(tmetric[metric_name])} | {fmt(bmetric['f1'])} | {fmt(tmetric['f1'])} |")
    (output / "field-class-details.md").write_text("\n".join(detail_lines) + "\n", encoding="utf-8")
    field_base = base["metrics"]["test"][per_key]
    field_tuned = tuned["metrics"]["test"][per_key]
    field_names = sorted(field_base, key=lambda k: field_tuned[k][metric_name] - field_base[k][metric_name])
    # Split long taxonomies into readable pages rather than tiny labels.
    for start in range(0, len(field_names), 40):
        names = field_names[start:start + 40]
        fig, ax = plt.subplots(figsize=(10, max(4, len(names) * .23)))
        delta = [field_tuned[k][metric_name] - field_base[k][metric_name] for k in names]
        ax.barh(names, delta, color=["#14804a" if d >= 0 else "#bd3030" for d in delta]); ax.axvline(0, color="black", lw=.5)
        ax.set_xlabel("Tuned minus base " + metric_name); ax.set_title("Synthetic test: per-field/per-class difference")
        save_figure(fig, charts / f"delta-{start // 40 + 1}.png", dpi=150)
    if kind == "code":
        for key, run in (("base", base), ("tuned", tuned)):
            for subtask in sorted({r["subtask"] for r in run["rows"] if r["split"] == "test"}):
                selected = [r for r in run["rows"] if r["split"] == "test" and r["subtask"] == subtask]
                labels = sorted({r["gold"]["code"] for r in selected} | {r["prediction"] for r in selected})
                # Full numeric matrix is in run JSON; annotate only small matrices.
                matrix = [[sum(r["gold"]["code"] == g and r["prediction"] == p for r in selected) for p in labels] for g in labels]
                save(charts / f"confusion-{key}-{subtask}.json", {"labels": labels, "rows": "gold", "columns": "predicted", "matrix": matrix})
                fig, ax = plt.subplots(figsize=(max(6, len(labels) * .12), max(5, len(labels) * .12)))
                im = ax.imshow(matrix, cmap="Blues"); fig.colorbar(im, ax=ax)
                ax.set_xlabel("Predicted label"); ax.set_ylabel("Gold label"); ax.set_title(f"{key}: {subtask} (synthetic test)")
                if len(labels) <= 50:
                    ax.set_xticks(range(len(labels)), labels, rotation=90, fontsize=6); ax.set_yticks(range(len(labels)), labels, fontsize=6)
                save_figure(fig, charts / f"confusion-{key}-{subtask}.png")
        sweep_keys = sorted(k for k in base["metrics"] if k.startswith("sweep/"))
        if not sweep_keys:
            raise ValueError("Final Lab 2 pack requires both models' label-space sweep")
        sweep_rows = []
        fig, ax = plt.subplots(figsize=(9, 5))
        for subtask in sorted({key.split("/")[1] for key in sweep_keys}):
            for key, run in (("base", base), ("tuned", tuned)):
                points = []
                for split in sweep_keys:
                    if split.split("/")[1] != subtask:
                        continue
                    selected = [r for r in run["rows"] if r["split"] == split]
                    nlabels = len(selected[0]["schema"]["properties"]["code"]["enum"]) - 1
                    points.append((nlabels, run["metrics"][split]["accuracy"]))
                    sweep_rows.append({"model": key, "subtask": subtask, "size": nlabels, "split": split, "n": len(selected), "accuracy": run["metrics"][split]["accuracy"]})
                points.sort(); ax.plot([p[0] for p in points], [p[1] for p in points], marker="o", linestyle="--" if key == "base" else "-", label=f"{subtask}: {key}")
        ax.set_xlabel("Allowed non-UNKNOWN labels"); ax.set_ylabel("Accuracy"); ax.set_ylim(0, 1.05); ax.legend(fontsize=8); ax.set_title("Frozen subset sets; trained once on full taxonomy")
        save_figure(fig, charts / "label-space-sweep.png")
        save(output / "label-space-sweep.json", sweep_rows)
    b = {r["id"]: r for r in base["rows"] if r["split"] in {"test", "realistic"}}
    t = {r["id"]: r for r in tuned["rows"] if r["split"] in {"test", "realistic"}}
    wins = [k for k in b if not b[k]["correct"] and t[k]["correct"]]
    regressions = [k for k in b if b[k]["correct"] and not t[k]["correct"]]
    unchanged = [k for k in b if b[k]["correct"] == t[k]["correct"]]
    example_lines = [f"# {args.pack}: observed examples", "", f"Available record-level wins: {len(wins)}; regressions: {len(regressions)}; unchanged: {len(unchanged)}. No examples are invented.", ""]
    for label, chosen in (("Win", wins[:5]), ("Regression or unchanged", (regressions + unchanged)[:2])):
        for key in chosen:
            example_lines += [f"## {label}: {key} ({b[key]['split']})", "", "Input:", "```text", b[key]["input"], "```", "", "| Base | Tuned | Gold |", "|---|---|---|",
                "| " + " | ".join(html.escape(str(v)).replace("|", "&#124;").replace("\n", "<br>") for v in (b[key]["output"], t[key]["output"], json.dumps(b[key]["gold"], ensure_ascii=False))) + " |", ""]
    (output / "examples.md").write_text("\n".join(example_lines), encoding="utf-8")
    save(output / "training-telemetry.json", training)
    curve = training.get("training_curve", [])
    fig, ax = plt.subplots(figsize=(9, 4))
    if curve:
        train = [r for r in curve if r.get("train_loss") is not None]
        if train: ax.plot([r["step"] for r in train], [r["train_loss"] for r in train], label="Training loss")
        val = [r for r in curve if r.get("valid_loss") is not None]
        if val: ax.plot([r["step"] for r in val], [r["valid_loss"] for r in val], label="Validation loss")
        ax.set_xlabel("Step"); ax.set_ylabel("Loss"); ax.legend()
    else:
        ax.text(.5, .5, "Training telemetry not supplied.\nNo curve or loss values are fabricated.", ha="center", va="center", transform=ax.transAxes); ax.set_axis_off()
    ax.set_title("Supporting telemetry; not proof of quality"); save_figure(fig, output / "training.png")
    costs = ["# Cost and latency", "", "Values are estimates from supplied rate cards. Missing prices or usage remain unavailable. Token totals below include known observations only; missing values are not measured zeroes. Latency summaries use only known observations. Managed Compute is GPU hosting, not token billing. Hosting amortization is a scenario and not an invoice.", "", "| Model | Split | Input tokens observed | Output tokens observed | Usage observations / n | Latency observations / n | p50 seconds | p95 seconds | USD per 1,000 |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for key, run in runs.items():
        for split in ("test", "realistic"):
            v = run["telemetry"][split]
            amount = fmt(v['cost']['per_1000_items_usd'])
            if v["cost"].get("source"):
                amount = f"[{amount}]({v['cost']['source']})"
            n = run["metrics"][split]["n"]
            costs.append(f"| {key} | {split} | {v['prompt_tokens']} | {v['completion_tokens']} | {v['token_observations']} / {n} | {v['latency_observations']} / {n} | {fmt(v['latency_p50_seconds'])} | {fmt(v['latency_p95_seconds'])} | {amount} |")
    costs += ["", "## Hosting assumptions", "", "| Model | Hosting hours | Amortization items | Status |", "|---|---:|---:|---|"]
    for key, run in runs.items():
        cost = run["telemetry"]["test"]["cost"]
        status = cost["status"] + (": " + cost["reason"] if cost.get("reason") else "")
        costs.append(f"| {key} | {fmt(cost.get('hosting_hours'))} | {fmt(cost.get('hosting_amortization_items'))} | {status} |")
    bc, tc = base["telemetry"]["test"]["cost"], tuned["telemetry"]["test"]["cost"]
    break_even = None
    if all(v.get("token_usd") is not None and v.get("hosting_usd") is not None for v in (bc, tc)):
        cb = bc["token_usd"] / base["metrics"]["test"]["n"]
        ct = tc["token_usd"] / tuned["metrics"]["test"]["n"]
        if cb != ct:
            candidate = (tc["hosting_usd"] - bc["hosting_usd"]) / (cb - ct)
            if candidate >= 0:
                break_even = candidate
    costs += ["", f"Break-even volume under the recorded hosting windows: {fmt(break_even)} items. "
              "V = (H_tuned - H_base) / (c_base - c_tuned), where H is the fixed hosting cost and c is variable token cost per item. "
              "It is unavailable when token usage is missing for some rows, rate cards are incomplete, variable costs are equal, or the intersection is negative. "
              "Use the same time horizon for both hosting windows. Review minutes saved assume three minutes per record accepted by a gate whose held-out precision meets 99%; otherwise savings are zero. This is a scenario, not an operational observation.", "", "## Sources", "", f"- [Microsoft Foundry cost management]({RATE_SOURCE})"]
    (output / "cost_latency.md").write_text("\n".join(costs) + "\n", encoding="utf-8")
    result = {"pack": args.pack, "created_at": stamp(), "fixture": fixture, "runs": {k: {"contract": v["contract"], "data_sha256": v["data_sha256"], "scoring_code_sha256": v["scoring_code_sha256"]} for k, v in runs.items()},
              "paired_intervals": intervals, "training": training, "pairing_caveat": caveat,
              "grading": {"kind": kind, "strict_json": "Duplicate keys, nonfinite values, markdown and extra schema keys fail validation",
                          "extraction": "Exact field/value micro F1; wrong values count as both FP and FN; UNKNOWN is abstention; arrays are whole field values for F1",
                          "classification": "Frozen allowed label macro F1 includes zero-support labels; invalid outputs stay in the denominator",
                          "bootstrap": {"confidence": .95, "resamples": args.resamples, "seed": 42, "unit": "document"},
                          "gates": {key: run["gate"] for key, run in runs.items()}},
              "break_even_volume": break_even,
              "cost_estimates": {key: {split: run["telemetry"][split]["cost"] for split in ("test", "realistic")} for key, run in runs.items()},
              "training_telemetry_status": "available" if curve else "unavailable",
              "realistic_set": "20 agent-written documents; not human gold", "examples": {"wins": len(wins), "regressions": len(regressions), "unchanged": len(unchanged)}}
    save(output / "manifest.json", result)
    return {"output": str(output), "pack": args.pack, "comparators": list(runs), "training_telemetry": result["training_telemetry_status"]}


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    inspect = sub.add_parser("inspect", help="Verify frozen inputs without cloud calls")
    inspect.add_argument("--pack", choices=PACKS, required=True)
    run = sub.add_parser("run", help="Paid inference using resumable request-bound caches")
    run.add_argument("--pack", choices=PACKS, required=True)
    run.add_argument("--key", required=True)
    run.add_argument("--deployment", required=True)
    run.add_argument("--model-id", required=True)
    run.add_argument("--model-version", required=True)
    run.add_argument("--base-model-id", help="Required explicit base lineage for tuned models; untuned defaults to --model-id")
    run.add_argument("--base-model-version", help="Required explicit base lineage for tuned models; untuned defaults to --model-version")
    run.add_argument("--serving", choices=("managed", "serverless"), required=True)
    run.add_argument("--incarnation")
    run.add_argument("--deployment-receipt", type=Path)
    run.add_argument("--splits", default="val,test,realistic")
    run.add_argument("--sweep", action="store_true")
    run.add_argument("--limit", type=int)
    run.add_argument("--concurrency", type=int, default=8)
    run.add_argument("--price-file", type=Path, default=ROOT / "evidence/lab00/prices.json")
    run.add_argument("--price-key")
    run.add_argument("--hosting-hours", type=float, default=0)
    run.add_argument("--amortization-items", type=int, default=1000)
    run.add_argument("--max-cost-usd", type=float, help="Durable per-key serverless inference allowance, including cached usage and outstanding attempts")
    rescore = sub.add_parser("rescore", help="Recompute metrics from saved responses without cloud calls")
    rescore.add_argument("--pack", choices=PACKS, required=True)
    rescore.add_argument("--key", required=True)
    render = sub.add_parser("render", help="Create evidence from completed recorded runs")
    render.add_argument("--pack", choices=PACKS, required=True)
    render.add_argument("--base-key", default="base")
    render.add_argument("--tuned-key", default="tuned")
    render.add_argument("--comparator-key", action="append", help="Repeat exactly twice; defaults are oss120b and frontier")
    render.add_argument("--output-dir", type=Path)
    render.add_argument("--training-receipt", type=Path)
    render.add_argument("--resamples", type=int, default=2000)
    return p


def main():
    args = parser().parse_args()
    if args.action == "inspect":
        manifest = verify_pack(args.pack)
        rows = load_records(args.pack, sweep=args.pack.endswith("code"))
        result = {"pack": args.pack, "counts": manifest["counts"], "evaluation_rows_including_sweep": len(rows), "status": "verified"}
    elif args.action == "run":
        if not 1 <= args.concurrency <= 32:
            raise ValueError("Concurrency must be between 1 and 32")
        if not args.key or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in args.key):
            raise ValueError("Run key must contain only letters, digits, underscores and hyphens")
        result = run_live(args)
    elif args.action == "rescore":
        result = rescore_run(args)
    else:
        result = render_pack(args)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
