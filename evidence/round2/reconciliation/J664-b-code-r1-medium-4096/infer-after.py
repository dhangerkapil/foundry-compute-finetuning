"""Resumable, first-attempt validation inference for T78.

Invoke live work through an BuildCoordinator durable job. Every independent sample has
one paid dispatch at most. An interrupted dispatch requires reconciliation;
empty, invalid and failed responses are recorded, never sampled again.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from contextlib import contextmanager
import hashlib
import json
import math
import os
from pathlib import Path
import re
import time
import threading

from fsi_ft.clients import _response_diagnostics, make_client, TOKEN_SCOPE
from fsi_ft.config import Settings
from fsi_ft.deploy import account_path, get_deployment
from fsi_ft.evaluate import canonical_hash, summarize_telemetry
from labs.lab00.run_cloud import enabled, safe, stamp
from labs.lab00.run_cloud import save
from labs.lab01.evaluate import CostBudget, SerialTokenCredential
from . import evaluate

ROOT = Path(__file__).resolve().parents[2]
PRICE_FILE = ROOT / "evidence/lab00/prices.json"


class PendingInferenceError(RuntimeError):
    """A dispatch might have reached the service; never silently repeat it."""


@contextmanager
def file_lock(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as handle:
        handle.seek(0)
        if not handle.read(1):
            handle.write(b"0"); handle.flush()
        handle.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == "nt":
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def allowance(root: Path) -> dict:
    value = read(root / "evidence/round2/allowance.json")
    recipe_bytes = (root / "evidence/round2/recipe.json").read_bytes()
    maximum = value.get("inference_usd")
    if (value.get("task") != "T78" or value.get("recipe_sha256") != hashlib.sha256(recipe_bytes).hexdigest()
            or type(maximum) not in (int, float) or not math.isfinite(maximum) or maximum <= 0):
        raise ValueError("Inference allowance must bind the frozen T78 recipe and a positive budget")
    return value


def reserve_allowance(root: Path, key: str, contract_sha: str, maximum: float, *, settled=None):
    """Reserve across all validation keys; release unused ceiling on completion."""
    spec = allowance(root)
    path = root / "outputs/round2/validation-allowance.json"
    with file_lock(path.with_suffix(".lock")):
        state = read(path) if path.exists() else {"task": "T78", "runs": {}}
        old = state["runs"].get(key)
        if old and old["contract_sha256"] != contract_sha:
            raise ValueError("Global inference reservation belongs to another run contract")
        reserved = maximum if settled is None else settled
        if reserved > maximum or reserved < 0:
            raise ValueError("Invalid inference allowance settlement")
        used_elsewhere = sum(v["reserved_or_charged_usd"] for k, v in state["runs"].items() if k != key)
        if used_elsewhere + reserved > spec["inference_usd"] + 1e-12:
            raise ValueError("Cumulative T78 validation inference allowance would be exceeded")
        state["runs"][key] = {"contract_sha256": contract_sha, "reserved_or_charged_usd": reserved,
                              "status": "complete" if settled is not None else "reserved", "at": stamp()}
        save(path, state)


class QuotaPacer:
    """Spread first dispatches using ARM quota and conservative token estimates."""
    def __init__(self, limits, path: Path, *, clock=time.time, sleep=time.sleep):
        self.path, self.clock, self.sleep = path, clock, sleep
        self.mutex = threading.Lock()
        self.rates = {}
        for key in ("request", "token"):
            found = [x for x in limits if x.get("key") == key]
            if not found:
                raise ValueError("Live ARM quota omits " + key + " pacing limit")
            rates = []
            for item in found:
                count, seconds = item.get("count"), item.get("renewalPeriod")
                if (type(count) not in (int, float) or type(seconds) not in (int, float)
                        or not math.isfinite(count) or not math.isfinite(seconds) or count <= 0 or seconds <= 0):
                    raise ValueError("Invalid ARM quota rate")
                rates.append(count / seconds)
            self.rates[key] = min(rates)

    def acquire(self, contract):
        # Same conservative plain-text token reservation as CostBudget.
        tokens = len(json.dumps(contract["messages"], ensure_ascii=False).encode("utf-8")) + 1024
        tokens += contract["options"]["max_completion_tokens"]
        interval = max(1., 1. / self.rates["request"], tokens / self.rates["token"])
        with self.mutex, file_lock(self.path.with_suffix(".lock")):
            prior = read(self.path) if self.path.exists() else {}
            when = max(self.clock(), prior.get("next_dispatch_at", 0))
            save(self.path, {"next_dispatch_at": when + interval, "interval_seconds": interval,
                             "estimated_tokens": tokens, "rates_per_second": self.rates})
        while True:
            remaining = when - self.clock()
            if remaining <= 0:
                break
            enabled()
            self.sleep(min(30., remaining))
        return {"estimated_tokens": tokens, "spacing_seconds": interval}


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_once(path: Path, value: dict) -> None:
    """Exclusive creation; partial writes remain visible and fail closed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())


def source_hash(path: Path) -> str:
    return hashlib.sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def deployment_identity(settings: Settings, name: str, *, expected_model: str | None = None) -> dict:
    """Pin the live serverless resource, omitting private connection values."""
    value = get_deployment(settings, name)
    expected_id = account_path(settings) + "/deployments/" + name
    if value.get("name") != name or str(value.get("id", "")).casefold() != expected_id.casefold():
        raise ValueError("ARM deployment does not belong to the configured account")
    props = value.get("properties", {})
    if props.get("provisioningState") != "Succeeded":
        raise ValueError("Deployment is not ready")
    model = props.get("model", {})
    if not isinstance(model, dict) or not isinstance(model.get("name"), str) or not model["name"]:
        raise ValueError("Deployment omitted its model identity")
    model = {k: model[k] for k in ("name", "format", "version") if k in model}
    if expected_model is not None and model["name"] != expected_model:
        raise ValueError("Live deployment differs from the expected trained artifact")
    created = value.get("systemData", {}).get("createdAt")
    if not isinstance(created, str) or not created:
        raise ValueError("Deployment omitted its creation time; incarnation cannot be pinned")
    sku = value.get("sku", {})
    if sku.get("name") not in {"GlobalStandard", "DataZoneStandard", "Developer"}:
        raise ValueError("Validation runner requires a supported serverless deployment")
    return {"deployment": name, "model": model, "created_at": created,
            "sku": {k: sku[k] for k in ("name", "capacity") if k in sku},
            "account_sha256": hashlib.sha256(settings.account_resource_id.encode()).hexdigest(),
            "endpoint_sha256": canonical_hash(settings.openai_endpoint),
            "tenant_sha256": canonical_hash(settings.tenant_id),
            "rate_limits": [{k: item[k] for k in ("key", "renewalPeriod", "count") if k in item}
                            for item in props.get("rateLimits", [])]}


def price_for(identity: dict, price_file: Path = PRICE_FILE) -> tuple[str, dict]:
    model = identity["model"]["name"]
    if re.fullmatch(r"gpt-oss-20b-\d+\.ft-[A-Za-z0-9_.-]+", model):
        key = "tuned"
    elif model == "gpt-oss-120b":
        key = "oss120b"
    elif model == "gpt-6-astra":
        key = "frontier"
    else:
        raise ValueError("No approved serverless price card for the live model")
    price = read(price_file)["prices"][key]
    if key == "frontier" and price.get("model_version") != identity["model"].get("version"):
        raise ValueError("Frontier deployment version differs from the dated price card")
    return key, price


def request_contract(record: dict, identity: dict, options: dict, sample_index: int) -> dict:
    if sample_index not in (0, 1):
        raise ValueError("Only two independent samples are allowed")
    messages = record["messages"]
    if [m.get("role") for m in messages] != ["system", "user"]:
        raise ValueError("Inference must contain only the frozen system and user messages")
    return {"record_id": record["id"], "sample_index": sample_index,
            "source_sha256": record["source_sha256"],
            "incarnation_sha256": canonical_hash(identity),
            "deployment": identity["deployment"], "model": identity["model"],
            "endpoint_sha256": identity["endpoint_sha256"], "route": "openai/v1/chat/completions",
            "messages": messages, "options": options}


def _capture(client, contract: dict, *, settings=None) -> dict:
    started = time.perf_counter()
    try:
        response = client.chat.completions.create(
            model=contract["deployment"], messages=contract["messages"], **contract["options"])
    except Exception as error:
        # Never copy arbitrary error strings, request URLs or headers.
        status = getattr(error, "status_code", None)
        return {"output": "", "error": {"type": type(error).__name__,
                "status_code": status if type(status) is int else None},
                "request_id": getattr(error, "request_id", None),
                "latency_seconds": time.perf_counter() - started,
                "prompt_tokens": None, "completion_tokens": None, "total_tokens": None,
                "finish_reason": None, "response_diagnostics": {},
                "attempts": 1, "sdk_max_retries": 0}
    usage = response.usage
    choices = response.choices
    choice = choices[0] if choices else None
    content = getattr(getattr(choice, "message", None), "content", None)
    error = None
    if choice is None:
        error = {"type": "MissingChoice"}
    elif content is not None and not isinstance(content, str):
        error = {"type": "NonTextFinalContent"}
    result = {"output": content if isinstance(content, str) else "", "error": error,
              "latency_seconds": time.perf_counter() - started,
              "prompt_tokens": getattr(usage, "prompt_tokens", None),
              "completion_tokens": getattr(usage, "completion_tokens", None),
              "total_tokens": getattr(usage, "total_tokens", None),
              "finish_reason": getattr(choice, "finish_reason", None),
              "request_id": getattr(response, "_request_id", None),
              "response_id": getattr(response, "id", None),
              "model_reported": getattr(response, "model", None),
              "response_diagnostics": _response_diagnostics(choice, usage) if choice else {},
              "attempts": 1, "sdk_max_retries": 0}
    return safe(result, settings) if settings else result


def sample_once(record: dict, sample_index: int, identity: dict, options: dict,
                directory: Path, client, budget: CostBudget, *, settings=None, pacer=None) -> dict:
    contract = request_contract(record, identity, options, sample_index)
    digest = canonical_hash(contract)
    target = directory / "responses" / (digest + ".json")
    pending = directory / "pending" / (digest + ".json")
    if target.exists():
        envelope = read(target)
        if (envelope.get("contract") != contract or envelope.get("request_sha256") != digest
                or not isinstance(envelope.get("response", {}).get("output"), str)
                or envelope.get("response_sha256") != canonical_hash(envelope["response"])):
            raise ValueError("Saved response does not match its immutable request contract")
    else:
        if pending.exists() or any(a["request_sha256"] == digest and a.get("status") != "not_sent"
                                   for a in budget.state["attempts"]):
            raise PendingInferenceError("Unresolved inference dispatch; reconcile it before proceeding: " + digest)
        pacing = pacer.acquire(contract) if pacer is not None else None
        attempt = budget.reserve(contract)
        write_once(pending, {"contract": contract, "request_sha256": digest,
                            "budget_attempt_id": attempt, "created_at": stamp(),
                            "status": "dispatch_may_have_been_sent", "pacing": pacing})
        response = _capture(client, contract, settings=settings)
        response["_budget_attempt_id"] = attempt
        envelope = {"contract": contract, "request_sha256": digest,
                    "captured_at": stamp(), "response": response,
                    "response_sha256": canonical_hash(response)}
        # The paid response is durable before parsing, scoring or settlement.
        write_once(target, envelope)
    response = envelope["response"]
    budget.settle(response, request_sha256=digest)
    return {**response, "sample_id": digest, "sample_index": sample_index,
            "request_sha256": digest, "captured_at": envelope["captured_at"]}


def _check_arguments(args) -> None:
    if args.pack not in evaluate.PACKS or args.reasoning_effort not in {"low", "medium", "high"}:
        raise ValueError("Unknown pack or unsupported reasoning effort")
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", args.key):
        raise ValueError("Use a lowercase, path-safe run key")
    if not re.fullmatch(r"[A-Za-z0-9_.()-]+", args.deployment):
        raise ValueError("Invalid deployment name")
    if type(args.samples) is not int or args.samples not in (1, 2):
        raise ValueError("Only one or two independent samples are allowed")
    if type(args.concurrency) is not int or not 1 <= args.concurrency <= 8:
        raise ValueError("Concurrency must be between 1 and 8")
    if type(args.max_completion_tokens) is not int or not 1 <= args.max_completion_tokens <= 32768:
        raise ValueError("Completion token cap must be between 1 and 32768")
    if args.limit is not None and (type(args.limit) is not int or not 1 <= args.limit <= 200):
        raise ValueError("Smoke limit must be between 1 and 200")
    if type(args.max_cost_usd) not in (int, float) or not math.isfinite(args.max_cost_usd) or args.max_cost_usd <= 0:
        raise ValueError("A positive, finite inference allowance is required")


def run_validation(args, *, settings=None, client=None, records=None, provenance=None,
                   root: Path = ROOT) -> dict:
    """Run only validation. Injected client/records/provenance support offline tests."""
    _check_arguments(args)
    enabled()
    settings = settings or Settings.load(ROOT / ".env")
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    expected_model = getattr(args, "expected_model", None)
    live_identity = provenance is None
    if live_identity and not expected_model:
        raise ValueError("Live validation requires the exact --expected-model artifact")
    identity = provenance or deployment_identity(settings, args.deployment, expected_model=expected_model)
    if identity["deployment"] != args.deployment or (expected_model and identity["model"]["name"] != expected_model):
        raise ValueError("Provenance does not match the requested deployment/artifact")
    price_key, price = price_for(identity, root / "evidence/lab00/prices.json")
    records = records if records is not None else evaluate.load_records(args.pack, "val", variant="round2", root=root)
    if (len(records) != 200 or len({r["id"] for r in records}) != 200
            or any(r["split"] != "val" or r["pack"] != args.pack or r["variant"] != "round2" for r in records)
            or len({r["source_sha256"] for r in records}) != 1):
        raise ValueError("Validation requires the exact complete round2 split of 200 unique rows")
    selected = records[:args.limit] if args.limit is not None else records
    options = {"reasoning_effort": args.reasoning_effort, "max_completion_tokens": args.max_completion_tokens,
               "temperature": 1.0}
    directory = root / "outputs/round2" / args.pack / "validation" / args.key
    destination = root / "evidence/round2" / args.pack / "validation" / (args.key + ".json")
    contract = {"schema_version": 1, "pack": args.pack, "split": "val", "variant": "round2",
                "key": args.key, "identity": identity, "options": options,
                "samples_per_item": args.samples, "limit": args.limit,
                "source_sha256": records[0]["source_sha256"],
                "records_sha256": canonical_hash(selected), "n": len(selected),
                "price_key": price_key, "price": price,
                "implementation_sha256": {"infer": source_hash(Path(__file__)),
                    "evaluate": source_hash(Path(evaluate.__file__))},
                "sample_policy": "one dispatch per independent sample; first final answer scored; no content retries",
                "sdk_max_retries": 0}
    allowance(root)  # Before reservations or any network inference.
    with ExitStack() as stack:
        budget = stack.enter_context(CostBudget(directory, price, args.max_cost_usd))
        contract_path = directory / "contract.json"
        if contract_path.exists():
            if read(contract_path) != contract:
                raise ValueError("Run key belongs to a different immutable contract; use a new key")
        else:
            write_once(contract_path, contract)
        reserve_allowance(root, args.pack + "/" + args.key, canonical_hash(contract), args.max_cost_usd)
        # Refuse any unresolved historical dispatch before another paid call.
        # The budget also covers a crash between reservation and intent write.
        reserved = {a["request_sha256"] for a in budget.state["attempts"] if a.get("status") != "not_sent"}
        for record in selected:
            for index in range(args.samples):
                digest = canonical_hash(request_contract(record, identity, options, index))
                if not (directory / "responses" / (digest + ".json")).exists() and (
                        (directory / "pending" / (digest + ".json")).exists() or digest in reserved):
                    raise PendingInferenceError("Unresolved inference dispatch requires reconciliation: " + digest)
        if client is None:
            from azure.identity import AzureCliCredential
            credential = SerialTokenCredential(
                AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120), settings.tenant_id, TOKEN_SCOPE)
            credential.get_token(TOKEN_SCOPE, tenant_id=settings.tenant_id)
            client = stack.enter_context(make_client(settings, timeout=120, max_retries=0, credential=credential))
        pacer = QuotaPacer(identity["rate_limits"], root / "outputs/round2/pacing" / (canonical_hash(identity) + ".json")) if live_identity else None
        kind = args.pack.split("-", 1)[1]

        def one(record):
            enabled()
            samples = [sample_once(record, i, identity, options, directory, client, budget, settings=settings, pacer=pacer)
                       for i in range(args.samples)]
            scored = evaluate.score_samples(record, samples, kind)
            print(json.dumps({"record_id": record["id"], "sample_count": len(samples),
                              "empty": scored["empty"], "invalid": scored["invalid"]}), flush=True)
            return scored

        with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
            rows = list(pool.map(one, selected))
        if live_identity and deployment_identity(settings, args.deployment, expected_model=expected_model) != identity:
            raise ValueError("Deployment incarnation changed during capture; retain receipts for reconciliation")
        summary = evaluate.summarize(rows, kind)
        samples = [s for row in rows for s in row["samples"]]
        summary.update(sample_count=len(samples), sample_error_n=sum(s.get("error") is not None for s in samples),
                       sample_empty_n=sum(s.get("error") is None and not s["output"].strip() for s in samples),
                       telemetry=summarize_telemetry(samples, price),
                       telemetry_unit="independent requests; two-sample runs use two requests per item")
        result = {"schema_version": 1, "created_at": stamp(), "contract": contract,
                  "contract_sha256": canonical_hash(contract), "complete": args.limit is None,
                  "selection_eligible": args.limit is None, "summary": summary,
                  "budget": budget.report(), "rows": rows, "rows_sha256": canonical_hash(rows),
                  "scope": "validation only; no frozen test, realistic or sealed-v2 items read"}
        reserve_allowance(root, args.pack + "/" + args.key, canonical_hash(contract), args.max_cost_usd,
                          settled=budget.report()["charged_or_reserved_usd"])
        if destination.exists():
            previous = read(destination)
            if previous["contract_sha256"] != result["contract_sha256"] or previous["rows_sha256"] != result["rows_sha256"]:
                raise ValueError("Refusing to overwrite published validation evidence")
            return previous
        write_once(destination, result)
        return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="Evaluate round2 validation only")
    validate.add_argument("--pack", choices=sorted(evaluate.PACKS), required=True)
    validate.add_argument("--deployment", required=True)
    validate.add_argument("--key", required=True)
    validate.add_argument("--reasoning-effort", choices=("low", "medium", "high"), required=True)
    validate.add_argument("--max-completion-tokens", type=int, default=8192)
    validate.add_argument("--samples", type=int, choices=(1, 2), default=1)
    validate.add_argument("--limit", type=int)
    validate.add_argument("--max-cost-usd", type=float, required=True)
    validate.add_argument("--concurrency", type=int, default=4)
    validate.add_argument("--expected-model", required=True)
    args = parser.parse_args(argv)
    result = run_validation(args)
    print(json.dumps({"complete": result["complete"], "summary": result["summary"], "budget": result["budget"]}), flush=True)
    return result


if __name__ == "__main__":
    main()
