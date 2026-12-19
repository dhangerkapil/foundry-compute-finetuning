"""MC-1: deploy and call an open model on Managed Compute (helpers for mc01_deploy_and_call.ipynb).

One Managed Compute deployment of gpt-oss-20b on one A100 80 GB GPU (the cheapest
template that makes the point), called over Chat Completions, measured with Azure
Monitor, and deleted. Anything billable needs both flags (gate G7):

    MC_EXECUTE=1 MC_APPROVE_BILLABLE=1        (notebook)
    --execute --approve-billable              (scripts)

Ownership: a deployment is deleted only when this run's receipt sent its create,
the live deployment serves the planned model and accelerator, and its
systemData.createdAt falls inside the create call (30 s allowance). A separate
delete-by guard process (``python labs/mc01/mc01.py guard --receipt ...``)
deletes it at the delete-by time if the notebook stops early.

Sources checked 2026-12-14:
https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview
https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed
https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices
docs/PLAN.md V2.6 (HC-1 verified facts)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))

from fsi_ft import managed  # noqa: E402
from fsi_ft.cleanup import _mark, read_registry, record_resource  # noqa: E402
from fsi_ft.gates import gate7, require_billable  # noqa: E402

OWNER_TASK = "T100"
MODEL = "azureml://registries/azure-huggingface/models/openai--gpt-oss-20b/versions/10"
TEMPLATE = ("azureml://registries/azure-huggingface/deploymenttemplates/"
            "openai--gpt-oss-20b--128k-nvidia-a100/labels/latest")
ACCELERATOR, SKU, CAPACITY, GPUS = "A100_80GB", "GlobalManagedCompute", 1, 1
LIFETIME_MINUTES = 75
PRICE_FALLBACK = 3.95  # USD per A100 GPU-hour, Global, East US 2 (PLAN V2.6, Retail Prices API 14 Dec 2026)
RETAIL = "https://prices.azure.com/api/retail/prices"
METRICS_API = "2023-10-01"
CLOCK_SKEW = timedelta(seconds=30)
REGISTRY = ROOT / "evidence/RESOURCES.md"

NEUTRAL_PROMPT = ("A team has 120 support tickets. Each person closes 8 tickets an hour and works 6 hours a day. "
                  "How many people are needed to clear the backlog in one day? Answer with the number and one sentence.")
FSI_PROMPT = ("A cardholder writes: 'I was charged twice for the same hotel stay on 3 March, 212.40 each time. "
              "I only stayed one night. Please refund the duplicate.' Reply with one JSON object only: "
              "{\"category\": one of [\"duplicate_charge\", \"fraud\", \"goods_not_received\", \"other\"], "
              "\"amount\": number, \"needs_escalation\": true or false}.")


def stamp(value: datetime | None = None) -> str:
    return (value or datetime.now(UTC)).isoformat(timespec="seconds")


def settings():
    return managed._settings()


def credential(s):
    return managed._credential(s)


def output_dir() -> Path:
    """outputs/mc01 (git-ignored) unless the workshop's own build run sets MC_BUILD=1."""
    out = ROOT / ("evidence/v2/mc/mc01" if os.environ.get("MC_BUILD") == "1" else "outputs/mc01")
    out.mkdir(parents=True, exist_ok=True)
    return out


def save(obj: Any, path: Path, s) -> Path:
    managed.write_json(path, managed.sanitized(obj, s))
    return path


def billable_flags() -> dict:
    """The notebook form of --execute --approve-billable: both environment variables must be 1."""
    return {"execute": os.environ.get("MC_EXECUTE") == "1",
            "approve_billable": os.environ.get("MC_APPROVE_BILLABLE") == "1"}


def account_id(s) -> str:
    return (f"/subscriptions/{s.subscription_id}/resourceGroups/{s.resource_group}"
            f"/providers/Microsoft.CognitiveServices/accounts/{s.account_name}")


def _arm_get(cred, path: str, params: dict) -> Any:
    import httpx
    token = cred.get_token("https://management.azure.com/.default").token
    return httpx.get(f"https://management.azure.com{path}", params=params,
                     headers={"Authorization": f"Bearer {token}"}, timeout=60)


# ------------------------------------------------------------ step 1: quota and price


def quota(s, cred) -> list[dict]:
    """Managed Compute quota is counted in GPUs, per accelerator and scope (Global or Data Zone)."""
    client = managed.make_backend(s, cred, "sdk").client
    return [quota_row(u.as_dict() if hasattr(u, "as_dict") else dict(u))
            for u in client.managed_compute_usages_operation_group.list(s.location)]


def quota_row(d: dict) -> dict:
    """One usage row. The SDK's as_dict() uses the wire key ``currentValue``; keep zero-limit rows."""
    name = d.get("name") or {}
    used = d.get("currentValue", d.get("current_value"))
    limit = d.get("limit")
    free = limit - used if isinstance(limit, (int, float)) and isinstance(used, (int, float)) else None
    return {"quota": name.get("value") if isinstance(name, dict) else name,
            "used": used, "limit": limit, "free": free, "unit": d.get("unit")}


def quota_check(rows: list[dict], *, accelerator: str = ACCELERATOR, sku: str = SKU, needed: int = GPUS * CAPACITY) -> dict:
    """Is there enough free GPU quota for this plan's accelerator and scope? Fails closed when unknown."""
    scope = "Global" if sku == "GlobalManagedCompute" else "DataZone"
    match = [r for r in rows if r["quota"] and scope.lower() in r["quota"].lower()
             and accelerator.lower() in r["quota"].lower()]
    if not match:
        return {"ok": False, "needed": needed, "reason": f"no {scope} {accelerator} quota row in this region"}
    row = match[0]
    if row["free"] is None:
        return {"ok": False, "needed": needed, "row": row, "reason": "usage not reported; check the portal's Quota page"}
    return {"ok": row["free"] >= needed, "needed": needed, "row": row,
            "reason": f"{row['free']} of {row['limit']} GPUs free, {needed} needed"}


def gpu_prices(region: str) -> dict:
    """Public list prices per GPU-hour from the Retail Prices API (no billing API; O30)."""
    import httpx
    flt = f"productName eq 'Managed Compute' and armRegionName eq '{region}'"
    try:
        items = httpx.get(RETAIL, params={"api-version": "2023-01-01-preview", "$filter": flt},
                          timeout=60).json().get("Items", [])
    except Exception as exc:  # a planning figure; keep the run going
        return {"a100_global_usd_per_gpu_hour": PRICE_FALLBACK, "source": f"fallback (PLAN V2.6): {type(exc).__name__}"}
    meters = sorted({(i.get("meterName"), i.get("retailPrice"), i.get("unitOfMeasure")) for i in items})
    rows = [{"meter": m, "usd": p, "unit": u} for m, p, u in meters]
    a100 = [r for r in rows if "A100" in (r["meter"] or "") and "dz" not in (r["meter"] or "").lower()]
    return {"a100_global_usd_per_gpu_hour": a100[0]["usd"] if a100 else PRICE_FALLBACK, "meters": rows,
            "filter": flt, "source": RETAIL if a100 else "fallback (PLAN V2.6)"}


def plan(name: str, price: float) -> dict:
    est = round(GPUS * CAPACITY * price * LIFETIME_MINUTES / 60, 2)
    return {"name": name, "model": MODEL, "template": TEMPLATE, "accelerator": ACCELERATOR, "sku": SKU,
            "capacity": CAPACITY, "gpus": GPUS, "owner_task": OWNER_TASK, "lifetime_minutes": LIFETIME_MINUTES,
            "usd_per_gpu_hour": price, "estimate_usd_full_lifetime": est}


def cli_command(p: dict) -> str:
    """The equivalent preview Azure CLI command. Shown, not run: the notebook uses the SDK."""
    return ("az cognitiveservices account managed-compute-deployment create \\\n"
            "  --name <foundry-account> --resource-group <resource-group> \\\n"
            f"  --deployment-name {p['name']} \\\n"
            f"  --model \"{p['model']}\" \\\n"
            f"  --deployment-template \"{p['template']}\" \\\n"
            f"  --accelerator-type {p['accelerator']} --sku-name {p['sku']} --sku-capacity {p['capacity']} \\\n"
            "  --version-upgrade-option NoAutoUpgrade")


# ------------------------------------------------------------ step 2: create (billable)


class Receipt:
    """A small JSON receipt: a create is sent once, and only an owned deployment is deleted."""

    def __init__(self, path: Path, s, p: dict | None = None):
        self.path, self.s = path, s
        self.data = (json.loads(path.read_text(encoding="utf-8")) if path.exists()
                     else {"plan": p, "events": [], "status": "planned"})

    def save(self) -> None:
        save(self.data, self.path, self.s)

    def event(self, what: str, **details: Any) -> None:
        self.data["events"].append({"at": stamp(), "what": what, **details})
        self.save()


def backend(s, cred):
    return managed.make_backend(s, cred, "sdk")


def create(s, cred, receipt: Receipt, *, execute: bool, approve_billable: bool) -> dict:
    require_billable(execute=execute, approve_billable=approve_billable)
    p = receipt.data["plan"]
    if receipt.data.get("create_requested_at"):
        receipt.event("create_skipped", reason="this receipt already sent its create")
        return receipt.data
    b = backend(s, cred)
    if b.get_target(p["name"]) is not None:
        raise SystemExit(f"{p['name']} already exists and this receipt did not create it; pick a new name")
    now = datetime.now(UTC)
    delete_by = stamp(now + timedelta(minutes=p["lifetime_minutes"]))
    body = {"sku": {"name": p["sku"], "capacity": p["capacity"]},
            "tags": {"workshop": "fsi-ft", "owner-task": p["owner_task"]},
            "properties": {"model": p["model"], "deploymentTemplate": p["template"],
                           "acceleratorType": p["accelerator"], "versionUpgradeOption": "NoAutoUpgrade"}}
    receipt.data.update(delete_by=delete_by, g7=gate7(execute=execute, approve_billable=approve_billable),
                        request_body=body, api_version=managed.SDK_API_VERSION)
    record_resource(p["name"], "managed-compute-deployment", owner_task=p["owner_task"], delete_by=delete_by,
                    registry=REGISTRY, status="active", created=stamp(now))
    receipt.data.update(create_requested_at=stamp(), status="create_requested")
    receipt.save()
    for attempt in range(1, 11):
        try:
            b.create_target(p["name"], body)
            break
        except Exception as exc:  # noqa: BLE001
            # RequestConflict: another operation holds the Foundry account; nothing was created, so retrying is safe.
            if "RequestConflict" not in str(exc) or attempt == 10:
                raise
            receipt.event("create_conflict_retry", attempt=attempt)
            time.sleep(60)
    receipt.data.update(create_accepted_at=stamp(), status="active")
    receipt.event("create_accepted")
    return receipt.data


def wait_ready(s, cred, receipt: Receipt, *, timeout: float = 45 * 60, poll: float = 30) -> dict:
    b, name, started = backend(s, cred), receipt.data["plan"]["name"], time.time()
    while True:
        t = b.get_target(name)
        state = managed.state_of(t)
        if t is not None and not receipt.data.get("created_at"):
            receipt.data["created_at"] = managed.created_at(t)
            receipt.save()
        if state == "Succeeded":
            receipt.data.update(ready_at=stamp(), served=summary(t))
            receipt.event("ready", wait_seconds=round(time.time() - started))
            return summary(t)
        if state in managed.FAILED:
            receipt.event("failed", state=state)
            raise RuntimeError(f"{name} ended in {state}")
        if time.time() - started > timeout:
            raise TimeoutError(f"{name} not ready after {timeout / 60:.0f} minutes (last state {state})")
        time.sleep(poll)


def summary(resource: dict | None) -> dict | None:
    if resource is None:
        return None
    props = resource.get("properties") or {}
    drop = {"systemData"}
    return {"sku": resource.get("sku"), "tags": resource.get("tags"), "created_at": managed.created_at(resource),
            "properties": {k: v for k, v in props.items() if k not in drop}}


# ------------------------------------------------------------ step 3: call


def call(s, name: str, prompt: str, *, reasoning: str = "low", max_tokens: int = 800) -> dict:
    from fsi_ft.clients import chat
    result = chat(s, name, [{"role": "user", "content": prompt}], timeout=180, max_retries=2,
                  reasoning_effort=reasoning, max_tokens=max_tokens)
    diag = result.response_diagnostics or {}
    return {"deployment": name, "output": result.output, "latency_seconds": round(result.latency_seconds, 3),
            "prompt_tokens": result.prompt_tokens, "completion_tokens": result.completion_tokens,
            "finish_reason": diag.get("finish_reason"),
            "tokens_per_second": (round(result.completion_tokens / result.latency_seconds, 1)
                                  if result.completion_tokens and result.latency_seconds else None)}


def content_safety(s, cred, prompt: str, output: str) -> dict:
    """Managed Compute has no built-in content filter, so call Azure AI Content Safety yourself."""
    from azure.identity import get_bearer_token_provider
    from fsi_ft.content_safety import ContentSafety
    cs = ContentSafety(s.openai_endpoint,
                       get_bearer_token_provider(cred, "https://cognitiveservices.azure.com/.default"))
    return {"input": cs.check_input([{"role": "user", "content": prompt}]), "output": cs.check_output(output)}


# ------------------------------------------------------------ step 4: metrics


def metric_definitions(s, cred) -> list[dict]:
    r = _arm_get(cred, account_id(s) + "/providers/Microsoft.Insights/metricDefinitions", {"api-version": METRICS_API})
    r.raise_for_status()
    return [{"name": d["name"]["value"], "unit": d.get("unit"),
             "dimensions": [x["value"] for x in d.get("dimensions") or []]} for d in r.json().get("value", [])]


def metrics(s, cred, name: str, since: str, names: list[str]) -> dict:
    """Azure Monitor platform metrics for one deployment, one-minute grain. They lag a few minutes."""
    # 'Z' form: a '+00:00' offset reaches the metrics API as a space and is rejected (HTTP 400).
    zulu = lambda t: t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    start = datetime.fromisoformat(since.replace("Z", "+00:00"))
    end = datetime.now(UTC) + timedelta(minutes=1)
    params = {"api-version": METRICS_API, "metricnames": ",".join(names), "interval": "PT1M",
              "aggregation": "Total,Average,Maximum", "timespan": f"{zulu(start)}/{zulu(end)}",
              "$filter": f"ModelDeploymentName eq '{name}'"}
    r = _arm_get(cred, account_id(s) + "/providers/Microsoft.Insights/metrics", params)
    if r.status_code != 200:
        return {"status": r.status_code, "error": r.text[:400]}
    out = {}
    for m in r.json().get("value", []):
        points = [p for ts in m.get("timeseries", []) for p in ts.get("data", [])
                  if any(p.get(k) for k in ("total", "average", "maximum"))]
        out[m["name"]["value"]] = {"unit": m.get("unit"), "points": points,
                                   "total": round(sum(p.get("total") or 0 for p in points), 3)}
    return {"status": 200, "filter": params["$filter"], "metrics": out}


def wait_for_metrics(s, cred, name: str, since: str, names: list[str], *, tries: int = 12, sleep: float = 60) -> dict:
    """Poll until at least one metric has a non-zero point (platform metrics arrive a few minutes late)."""
    result: dict = {}
    for attempt in range(1, tries + 1):
        result = metrics(s, cred, name, since, names)
        if result.get("status") == 200 and any(v["points"] for v in result["metrics"].values()):
            result["attempts"] = attempt
            return result
        time.sleep(sleep)
    result["attempts"] = tries
    return result


# ------------------------------------------------------------ step 5: delete


def owned(receipt: Receipt, resource: dict | None) -> bool:
    d = receipt.data
    if resource is None or not d.get("create_accepted_at"):
        return False
    props = resource.get("properties") or {}
    if props.get("model") != d["plan"]["model"] or props.get("acceleratorType") != d["plan"]["accelerator"]:
        return False
    created = managed.created_at(resource)
    if not created:
        return False
    when = datetime.fromisoformat(created.replace("Z", "+00:00"))
    lo = datetime.fromisoformat(d["create_requested_at"]) - CLOCK_SKEW
    hi = datetime.fromisoformat(d["create_accepted_at"]) + CLOCK_SKEW
    return lo <= when <= hi


def delete(s, cred, receipt: Receipt, *, timeout: float = 30 * 60) -> dict:
    name = receipt.data["plan"]["name"]
    if receipt.data.get("status") == "deleted":
        return receipt.data
    if not receipt.data.get("create_requested_at"):
        receipt.data["status"] = "nothing_created"
        receipt.event("nothing_to_delete")
        return receipt.data
    b = backend(s, cred)
    t = b.get_target(name)
    if t is None:
        receipt.data.update(deleted_confirmed_at=stamp(), status="deleted")
        receipt.event("already_absent")
        _close_row(receipt)
        return receipt.data
    if not owned(receipt, t):
        receipt.event("delete_refused", reason="not created by this receipt")
        raise managed.OwnershipError(f"{name} was not created by this receipt; delete it by hand only if it is yours")
    receipt.data["delete_requested_at"] = stamp()
    receipt.save()
    b.delete_target(name)
    started = time.time()
    while b.get_target(name) is not None:
        if time.time() - started > timeout:
            raise TimeoutError(f"{name} still present after {timeout / 60:.0f} minutes")
        time.sleep(15)
    receipt.data.update(deleted_confirmed_at=stamp(), status="deleted")
    receipt.event("deleted")
    _close_row(receipt)
    return receipt.data


def _close_row(receipt: Receipt) -> None:
    for item in read_registry(REGISTRY):
        if (item.name == receipt.data["plan"]["name"] and item.status == "active"
                and item.owner_task == receipt.data["plan"]["owner_task"]):
            _mark(REGISTRY, item, "deleted")


def cost(receipt: Receipt) -> dict:
    d = receipt.data
    start = datetime.fromisoformat(d["create_requested_at"])
    end = datetime.fromisoformat(d.get("deleted_confirmed_at") or stamp())
    hours = (end - start).total_seconds() / 3600
    p = d["plan"]
    return {"window": "create request to confirmed delete (an upper bound on billed time)",
            "hours": round(hours, 3), "gpus": p["gpus"] * p["capacity"], "usd_per_gpu_hour": p["usd_per_gpu_hour"],
            "estimate_usd": round(hours * p["gpus"] * p["capacity"] * p["usd_per_gpu_hour"], 2)}


def guard(receipt_path: Path, *, poll: float = 60) -> int:
    """Delete-by guard: wait for the receipt's delete-by time, then delete the deployment if it is still there."""
    s = settings()
    cred = credential(s)
    while True:
        if receipt_path.exists():
            r = Receipt(receipt_path, s)
            if r.data.get("status") in {"deleted", "nothing_created"}:
                print(f"guard: {r.data['status']}")
                return 0
            due = r.data.get("delete_by")
            if due and datetime.now(UTC) >= datetime.fromisoformat(due):
                r.event("guard_delete", reason="delete-by reached")
                delete(s, cred, r)
                print("guard: deleted at delete-by")
                return 0
        time.sleep(poll)


def start_or_resume(out: Path, s, price: float) -> tuple[Receipt, bool]:
    """Step 2. Returns (receipt, resumed). An active earlier receipt is loaded, never overwritten,
    so Step 6 (or ``mc01.py delete --receipt ...``) can still delete what it created."""
    path = out / "receipt.json"
    if path.exists():
        earlier = Receipt(path, s)
        if earlier.data.get("status") in ("create_requested", "active"):
            return earlier, True
        path.unlink()
    r = Receipt(path, s, plan(new_name(), price))
    r.save()
    return r, False


def new_name() -> str:
    return f"fsi-mc01-gptoss20b-{uuid.uuid4().hex[:6]}"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for cmd in ("guard", "delete"):
        sub.add_parser(cmd).add_argument("--receipt", type=Path, required=True)
    args = ap.parse_args(argv)
    if args.cmd == "guard":
        return guard(args.receipt)
    s = settings()
    print(json.dumps(delete(s, credential(s), Receipt(args.receipt, s)).get("status")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
