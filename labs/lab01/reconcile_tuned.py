"""Read-only reconciliation of complete tuned runs and their retained ceilings.

No inference, training, rescore or ledger mutation occurs. Hosting is a separate
planning scenario. Retail estimates and conservative reservations are not bills.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import re

from fsi_ft.artifacts import read_bytes, content_sha256
from fsi_ft.config import Settings
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, save, stamp
from labs.lab01 import evaluate as ev

ROOT = ev.ROOT
USAGE_KEYS = ("prompt_tokens", "completion_tokens", "total_tokens")
IDENTITY_KEYS = ("deployment", "model_id", "model_version", "incarnation_sha256", "endpoint_sha256", "options")
MONEY_KEYS = ("successful_inference_estimate_usd", "saved_error_reservations_usd",
              "saved_unknown_usage_reservations_usd", "unresolved_attempt_reservations_usd")
INFERENCE_ALLOWANCE = Decimal("2.50")
TRAINING_ALLOWANCE = Decimal("40")
HOSTING_HOURS = 24
TOLERANCE = Decimal("0.000000001")


def amount(value, label="amount") -> Decimal:
    if type(value) not in (int, float, Decimal):
        raise ValueError(f"Invalid {label}")
    try:
        result = Decimal(str(value))
    except InvalidOperation as error:
        raise ValueError(f"Invalid {label}") from error
    if not result.is_finite() or result < 0:
        raise ValueError(f"Invalid {label}")
    return result


def same_amount(left, right) -> bool:
    return abs(amount(left) - amount(right)) <= TOLERANCE


def usage_cost(response: dict, price: dict) -> Decimal | None:
    """Never price an error as zero, even when it accidentally reports zeros."""
    for key in USAGE_KEYS:
        value = response.get(key)
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError("Usage must be nonnegative integers or unknown")
    if response.get("error") is not None or any(response.get(key) is None for key in USAGE_KEYS[:2]):
        return None
    if response.get("total_tokens") is not None and response["total_tokens"] != response["prompt_tokens"] + response["completion_tokens"]:
        raise ValueError("Total usage differs from prompt plus completion")
    return (Decimal(response["prompt_tokens"]) * amount(price["input_per_million"]) +
            Decimal(response["completion_tokens"]) * amount(price["output_per_million"])) / 1_000_000


def reservation(request: dict, price: dict) -> Decimal:
    # Deliberately reconstruct the existing guard independently. A regression
    # test compares its semantics to CostBudget.ceiling without opening a ledger.
    tokens = request["options"]["max_completion_tokens"]
    if type(tokens) is not int or tokens <= 0:
        raise ValueError("Request must have a positive completion ceiling")
    prompt = len(json.dumps(request["messages"], ensure_ascii=False).encode("utf-8")) + 1024
    return (prompt * amount(price["input_per_million"]) + tokens * amount(price["output_per_million"])) / 1_000_000


class Sources:
    """Hash the bytes actually parsed, then verify the entire snapshot at end."""
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.hashes = {}
        self.directories = {}

    def capture(self, path: Path) -> bytes:
        path = path.resolve()
        key = path.relative_to(self.root).as_posix()
        raw = read_bytes(path)
        digest = hashlib.sha256(raw).hexdigest()
        if key in self.hashes and self.hashes[key] != digest:
            raise ValueError(f"Source changed during reconciliation: {key}")
        self.hashes[key] = digest
        return raw

    def read(self, path: Path):
        return json.loads(self.capture(path).decode("utf-8"))

    def responses(self, directory: Path) -> dict:
        paths = sorted(directory.glob("*.json"))
        self.directories[directory] = {p.name for p in paths}
        return {p.stem: self.read(p) for p in paths}

    def verify(self):
        for relative, expected in self.hashes.items():
            if content_sha256(self.root / relative) != expected:
                raise ValueError(f"Source changed during reconciliation: {relative}")
        for directory, expected in self.directories.items():
            if {p.name for p in directory.glob("*.json")} != expected:
                raise ValueError("Response cache membership changed during reconciliation")


def provenance(submit, status, summary, events, deployment, readiness, contract, price,
               *, pack, account_sha256, endpoint_sha256, manifest_sha256) -> dict:
    job = submit["response"]["id"]
    model = status["fine_tuned_model"]
    arm = deployment["deployment"]
    created = arm["systemData"]["createdAt"]
    if (submit["pack"] != pack or submit["account_sha256"] != account_sha256 or
            deployment["account_sha256"] != account_sha256 or submit["data_manifest_sha256"] != manifest_sha256):
        raise ValueError("Training submission or deployment belongs to another account or frozen pack")
    if (status["id"] != job or summary["job_id"] != job or deployment["job_id"] != job or
            readiness["job_id"] != job or status["status"] != "succeeded" or summary["status"] != "succeeded"):
        raise ValueError("Training receipts do not identify one successful job")
    if (not model or summary["fine_tuned_model"] != model or summary["model_id"] != model or
            arm["properties"]["model"]["name"] != model or readiness["fine_tuned_model"] != model):
        raise ValueError("Training, deployment and readiness artifact identities differ")
    if (deployment["name"] != arm["name"] or readiness["name"] != deployment["name"] or
            arm["properties"]["provisioningState"] != "Succeeded"):
        raise ValueError("Deployment and readiness identities differ")
    if datetime.fromisoformat(readiness["at"]) < datetime.fromisoformat(created):
        raise ValueError("Readiness predates this deployment creation")
    expected = {"deployment": deployment["name"], "model_id": model, "model_version": summary["model_version"],
                "incarnation_sha256": canonical_hash(account_sha256 + ":" + created), "endpoint_sha256": endpoint_sha256}
    if any(contract.get(key) != value for key, value in expected.items()):
        raise ValueError("Run identity differs from the saved deployment incarnation")
    if (contract.get("pack") != pack or contract.get("serving") != "serverless" or
            contract.get("base_model_id") != "gpt-oss-20b" or
            contract.get("base_model_version") != summary["base_model_version"]):
        raise ValueError("Run lineage differs from training")
    for key in ("training_file", "validation_file"):
        if not submit[key] or submit[key] != status[key] or submit[key] != submit["response"][key]:
            raise ValueError("Training file identities differ")
    if (submit["response"]["model"] != status["model"] or summary["model"] != status["model"] or
            status["metadata"]["base_model"] != contract["base_model_id"] or
            status["metadata"]["model_version"] != contract["base_model_version"]):
        raise ValueError("Training base model identities differ")
    if (submit["requested_training_type"] != "global" or summary["requested_training_type"] != "global" or
            status["trainingType"] != "globalStandard" or summary["training_type"] != status["trainingType"] or
            submit["requested_hyperparameters"] != {"n_epochs": 1} or
            summary["requested_hyperparameters"] != {"n_epochs": 1} or
            status["hyperparameters"]["n_epochs"] != 1 or summary["hyperparameters"] != status["hyperparameters"]):
        raise ValueError("Receipts differ from the predeclared one-epoch Global training")
    billed_events = [int(match[1]) for event in events
                     if (match := re.fullmatch(r"Training tokens billed: (\d+)", event.get("message", "")))]
    if len(billed_events) != 1 or summary.get("billed_training_tokens") != billed_events[0]:
        raise ValueError("Training estimate needs exactly one matching billed-token event")
    if type(status["trained_tokens"]) is not int or status["trained_tokens"] < 0 or summary["trained_tokens"] != status["trained_tokens"]:
        raise ValueError("Trained-token telemetry differs")
    cost = billed_events[0] * amount(price["training_per_million"]) / 1_000_000
    if (summary["rate_as_of"] != price["as_of"] or summary["price_source"] != price["source"] or
            not same_amount(summary["rate_usd_per_million"], price["training_per_million"]) or
            not same_amount(summary["training_cost_estimate_usd"], cost) or cost > TRAINING_ALLOWANCE):
        raise ValueError("Training rates, estimate or allowance differ")
    smoke_cost = usage_cost(readiness["smoke"], price)
    if smoke_cost is None or not readiness["smoke"].get("output"):
        raise ValueError("Readiness lacks a successful response with known usage")
    return {"job_id": job, "deployment": deployment["name"], "model_id": model,
            "model_version": summary["model_version"], "incarnation_sha256": expected["incarnation_sha256"],
            "deployment_created_at": created, "deployment_sku": arm["sku"],
            "training": {"billed_tokens": billed_events[0], "trained_tokens": status["trained_tokens"],
                         "estimate_usd": float(cost), "allowance_usd": float(TRAINING_ALLOWANCE),
                         "basis": "Explicit saved service event reporting billed training tokens; retail rate, not invoice."},
            "readiness_smoke": {**{key: readiness["smoke"][key] for key in USAGE_KEYS},
                                "estimate_usd": float(smoke_cost), "recorded_responses": 1},
            "hosting_scenario": {"hours": HOSTING_HOURS, "rate_usd_per_hour": price["hosting_per_hour"],
                                 "estimate_usd": float(HOSTING_HOURS * amount(price["hosting_per_hour"])),
                                 "status": "PLANNED_WINDOW_NOT_OBSERVED_SPEND"}}


def reconcile_ledger(rows: list[dict], envelopes: dict, ledger: dict, price: dict, contract: dict) -> dict:
    row_by_hash = {row["request_sha256"]: row for row in rows}
    if len(row_by_hash) != len(rows) or set(row_by_hash) != set(envelopes):
        raise ValueError("Saved responses and unique scored requests must match exactly")
    expected_rates = {key: price[key] for key in ("input_per_million", "output_per_million")}
    if ledger["rates"] != expected_rates:
        raise ValueError("Guard and dated rate card differ")
    maximum = amount(ledger["limit_usd"], "inference allowance")
    if maximum != INFERENCE_ALLOWANCE:
        raise ValueError("Inference allowance differs from the existing USD 2.50 guard")
    costs, ceilings, splits, reconstruction_hashes = {}, {}, {}, {}
    for digest, envelope in envelopes.items():
        request, response = envelope["contract"], envelope["response"]
        if canonical_hash(request) != digest or any(request[key] != contract[key] for key in IDENTITY_KEYS):
            raise ValueError("Cached request or deployment identity differs")
        row = row_by_hash[digest]
        if request["messages"] != row["messages"] or request.get("route") != "openai/v1":
            raise ValueError("Cached request differs from the scored prompt")
        if not isinstance(response.get("output"), str):
            raise ValueError("Saved response must contain output text, including empty text")
        if (row.get("captured_at") != envelope.get("captured_at") or
                any(row.get(key) != response.get(key) for key in ("output", *USAGE_KEYS, "latency_seconds", "_budget_attempt_id")) or
                any(row.get(key) != value for key, value in response.items())):
            raise ValueError("Scored row differs from its saved response")
        if row.get("error") != response.get("error"):
            raise ValueError("Scored error differs from its saved response")
        costs[digest], ceilings[digest] = usage_cost(response, price), reservation(request, price)
        split = row["split"]
        if split not in splits:
            splits[split] = {"rows": 0, "successful_usage_observations": 0, "saved_errors": 0,
                             "saved_unknown_usage": 0, "unresolved_attempts": 0, "reconstructed_responses": 0,
                             "derived_total_observations": 0,
                             **dict.fromkeys(USAGE_KEYS, 0), **dict.fromkeys(MONEY_KEYS, Decimal(0))}
        group = splits[split]
        group["rows"] += 1
        reconstruction = {"envelope": envelope.get("reconstruction"), "response": response.get("error_reconstruction")}
        if any(value is not None for value in reconstruction.values()):
            group["reconstructed_responses"] += 1
            reconstruction_hashes[digest] = canonical_hash(reconstruction)
        if response.get("error") is not None:
            group["saved_errors"] += 1
        elif costs[digest] is None:
            group["saved_unknown_usage"] += 1
        else:
            group["successful_usage_observations"] += 1
            for key in USAGE_KEYS:
                group[key] += (response["prompt_tokens"] + response["completion_tokens"]
                               if key == "total_tokens" and response.get(key) is None else response[key])
            group["derived_total_observations"] += response.get("total_tokens") is None
    seen_ids, settled = set(), set()
    counts = Counter()
    for attempt in ledger["attempts"]:
        aid, digest, status = attempt["id"], attempt["request_sha256"], attempt["status"]
        if not isinstance(aid, str) or not aid or aid in seen_ids:
            raise ValueError("Budget attempt IDs must be unique and nonempty")
        seen_ids.add(aid)
        if digest not in envelopes:
            raise ValueError("Budget attempt is outside the complete frozen request set")
        response = envelopes[digest]["response"]
        charged, reserved = amount(attempt["charged_usd"]), amount(attempt["reserved_usd"])
        if charged > reserved + TOLERANCE or not same_amount(reserved, ceilings[digest]):
            raise ValueError("Invalid charge or changed request reservation")
        group = splits[row_by_hash[digest]["split"]]
        counts[status] += 1
        if status == "reserved_before_dispatch":
            if response.get("_budget_attempt_id") == aid or not same_amount(charged, reserved):
                raise ValueError("Unresolved attempt must retain its ceiling and cannot own a saved response")
            group["unresolved_attempts"] += 1
            group["unresolved_attempt_reservations_usd"] += charged
            continue
        if status not in {"response_saved", "error_response_saved"}:
            raise ValueError("Tuned response requires an original settled budget attempt")
        if digest in settled:
            raise ValueError("A saved response has duplicate settled charges")
        settled.add(digest)
        if response.get("_budget_attempt_id") != aid:
            raise ValueError("Saved response and budget attempt identities differ")
        is_error = response.get("error") is not None
        if (status == "error_response_saved") != is_error:
            raise ValueError("Budget status differs from saved error state")
        if costs[digest] is None:
            if not same_amount(charged, reserved):
                raise ValueError("Errors and missing usage must retain their full reservation")
            key = "saved_error_reservations_usd" if is_error else "saved_unknown_usage_reservations_usd"
        else:
            if not same_amount(charged, costs[digest]):
                raise ValueError("Settled charge differs from saved usage")
            key = "successful_inference_estimate_usd"
        group[key] += charged
    if settled != set(envelopes):
        raise ValueError("Every saved response must have exactly one settled attempt")
    totals = {key: sum((group[key] for group in splits.values()), Decimal(0)) for key in MONEY_KEYS}
    total = sum(totals.values(), Decimal(0))
    if total > maximum + TOLERANCE:
        raise ValueError("Guard exceeds its inference allowance")
    for group in splits.values():
        group["charged_or_reserved_usd"] = sum(group[key] for key in MONEY_KEYS)
        for key, value in group.items():
            if isinstance(value, Decimal):
                group[key] = float(value)
    return {**{key: float(value) for key, value in totals.items()}, "charged_or_reserved_usd": float(total),
            "limit_usd": float(maximum), "remaining_guard_allowance_usd": float(maximum - total),
            "attempts": len(seen_ids), "attempt_status_counts": dict(counts), "by_split": splits,
            "reconstructed_saved_responses": len(reconstruction_hashes),
            "reconstruction_basis_sha256": reconstruction_hashes}


def validate_run(run: dict, pack: str):
    ev.validate_frozen_run(run, pack)
    expected = ev.load_records(pack, sweep=pack.endswith("code"))
    if (len(run["rows"]) != len(expected) or {row["id"] for row in run["rows"]} != {row["id"] for row in expected} or
            Counter(row["split"] for row in run["rows"]) != Counter(row["split"] for row in expected)):
        raise ValueError("Complete tuned accounting requires every coding sweep and frozen row")
    if run["key"] != "tuned" or run["scoring_code_sha256"] != ev.SCORING_CODE_SHA256:
        raise ValueError("Run key or scoring version is stale; finish offline rescoring first")
    if canonical_hash(expected) != run["data_sha256"]:
        raise ValueError("Run data hash differs from the complete frozen records")
    if any(ev.score_row(row, run["kind"]) != row for row in run["rows"]):
        raise ValueError("Saved row scores differ from the current scorer")


def reconcile_pack(pack: str, price: dict, sources: Sources, *, account_sha256, endpoint_sha256) -> dict:
    data, evidence = ev.locations(pack)
    local = ROOT / "outputs/pattern-evaluation" / pack / "tuned"
    manifest = sources.read(data / "manifest.json")
    for relative in manifest["sha256"]:
        sources.capture(data / relative)
    for taxonomy in manifest["taxonomies"].values():
        sources.capture(ROOT / taxonomy["file"])
    run = sources.read(evidence / "runs/tuned.json")
    validate_run(run, pack)
    contract = sources.read(local / "contract.json")
    if contract != run["contract"]:
        raise ValueError("Local cache and scored run contracts differ")
    receipts = [sources.read(evidence / name) for name in ("training-submit.json", "training-status.json",
                "training-summary.json", "training-events.json", "deployment.json", "deployment-readiness.json")]
    proof = provenance(*receipts, contract, price, pack=pack, account_sha256=account_sha256,
                       endpoint_sha256=endpoint_sha256,
                       manifest_sha256=sources.hashes[(data / "manifest.json").relative_to(ROOT).as_posix()])
    envelopes = sources.responses(local / "responses")
    ledger = sources.read(local / "budget.json")
    cost = reconcile_ledger(run["rows"], envelopes, ledger, price, contract)
    for split, group in cost["by_split"].items():
        telemetry = run["telemetry"][split]
        selected = [row for row in run["rows"] if row["split"] == split]
        # The evaluator exposes partial per-field totals when usage is missing.
        # Validate those raw fields separately from the fully known, priceable
        # response subset exported above; never price a partial row as zero.
        expected_usage = {key: sum(row.get(key) or 0 for row in selected) for key in USAGE_KEYS[:2]}
        expected_usage["total_tokens"] = sum(row["total_tokens"] if row.get("total_tokens") is not None else
                                            (row.get("prompt_tokens") or 0) + (row.get("completion_tokens") or 0)
                                            for row in selected)
        if any(telemetry[key] != value for key, value in expected_usage.items()):
            raise ValueError("Saved telemetry differs from recorded response usage")
        if telemetry["token_observations"] != sum(row.get("prompt_tokens") is not None and
                                                  row.get("completion_tokens") is not None for row in selected):
            raise ValueError("Saved telemetry usage coverage differs from recorded responses")
        if group["successful_usage_observations"] == group["rows"]:
            if not same_amount(telemetry["cost"]["token_usd"], group["successful_inference_estimate_usd"]):
                raise ValueError("Saved token cost differs from known response usage")
        elif telemetry["cost"]["status"] != "unavailable" or telemetry["cost"].get("token_usd") is not None:
            raise ValueError("Incomplete usage cannot provide a complete measured split cost")
    allowance = run["inference_allowance"]
    if (not same_amount(allowance["limit_usd"], cost["limit_usd"]) or
            not same_amount(allowance["charged_or_reserved_usd"], cost["charged_or_reserved_usd"]) or
            allowance["attempts"] != cost["attempts"]):
        raise ValueError("Run allowance snapshot differs from the final ledger")
    return {"pack": pack, "status": "TUNED_ACCOUNTING_RECONCILED", "rows": len(run["rows"]),
            "counts": dict(Counter(row["split"] for row in run["rows"])), **proof,
            "data_sha256": run["data_sha256"], "scoring_code_sha256": run["scoring_code_sha256"],
            "request_set_sha256": canonical_hash(sorted(envelopes)), "cost": cost}


def build_report(*, account_sha256: str, endpoint_sha256: str) -> tuple[dict, Sources]:
    sources = Sources(ROOT)
    for path in (Path(__file__), ROOT / "labs/lab01/evaluate.py", ROOT / "harness/fsi_ft/evaluate.py", ROOT / "harness/fsi_ft/stats.py"):
        sources.capture(path)
    price = sources.read(ROOT / "evidence/lab00/prices.json")["prices"]["tuned"]
    if not price.get("source") or not price.get("as_of"):
        raise ValueError("Dated price source is required")
    for key in ("input_per_million", "output_per_million", "training_per_million", "hosting_per_hour"):
        amount(price[key], "rate")
    runs = [reconcile_pack(pack, price, sources, account_sha256=account_sha256, endpoint_sha256=endpoint_sha256) for pack in ev.PACKS]
    totals = {key: float(sum((Decimal(str(run["cost"][key])) for run in runs), Decimal(0)))
              for key in (*MONEY_KEYS, "charged_or_reserved_usd", "limit_usd")}
    totals.update(rows=sum(run["rows"] for run in runs),
                  training_estimate_usd=sum(run["training"]["estimate_usd"] for run in runs),
                  readiness_smoke_estimate_usd=sum(run["readiness_smoke"]["estimate_usd"] for run in runs))
    report = {"schema_version": 1, "created_at": stamp(), "owner_task": "T64",
              "status": "FOUR_TUNED_RUNS_ACCOUNTING_RECONCILED", "inference_calls_made": 0,
              "source_mutations_made": 0, "runs": runs, "totals": totals, "rate_card": price,
              "hosting_scenario": {"deployments": len(runs), "hours_each": HOSTING_HOURS,
                                   "estimate_usd": sum(run["hosting_scenario"]["estimate_usd"] for run in runs),
                                   "status": "PLANNED_WINDOW_NOT_OBSERVED_SPEND"},
              "source_files_sha256": sources.hashes,
              "accounting_limits": [
                  "Dated retail estimates, not invoice. The applicable billed service tier remains UNVERIFIED.",
                  "Successful inference uses known response usage. Errors, missing usage and unresolved attempts retain full reservation ceilings, not measured charges.",
                  "When total_tokens is absent but prompt and completion counts are known, the total is derived from their sum and counted in derived_total_observations.",
                  "Unresolved attempts include retained 429 retry ceilings and requests interrupted in flight. The ledger does not distinguish those causes.",
                  "Reconstructed error envelopes are counted separately and their claimed basis is hashed. Original reconstruction source logs and historical budget snapshots are not independently reverified by this receipt.",
                  "Readiness smoke covers its recorded successful response only. Unrecorded requests are outside these totals.",
                  "Hosting is a separate planned 24-hour window per deployment, not observed elapsed spend. Later retention needs separate accounting.",
                  "Workflow inference, comparators, baseline GPU operations and other tasks are outside these tuned totals.",
                  "This receipt validates accounting inputs. Paired quality conclusions and final workshop acceptance remain in the evidence packs and parent T6 review."]}
    sources.verify()
    return report, sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "evidence/lab01/tuned-reconciliation.json")
    args = parser.parse_args()
    enabled()
    cfg = Settings.load(ROOT / ".env")
    report, sources = build_report(account_sha256=hashlib.sha256(cfg.account_resource_id.encode()).hexdigest(),
                                   endpoint_sha256=canonical_hash(cfg.openai_endpoint))
    output = args.output.resolve()
    relative = output.relative_to(ROOT).as_posix()
    if relative in sources.hashes or relative.startswith("outputs/"):
        raise ValueError("Reconciliation output cannot replace a source or an inference cache")
    sources.verify()
    save(output, report)
    print(json.dumps({"output": relative, "totals": report["totals"], "hosting_scenario": report["hosting_scenario"]}), flush=True)


if __name__ == "__main__":
    main()
