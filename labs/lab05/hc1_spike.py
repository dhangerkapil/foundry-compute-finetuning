"""V2 HC-1 verification spike: one gpt-oss-120b LoRA target, two adapters, calls, then delete.

Modes (all mutating modes touch only the HC-1 names below):

    registry  read-only: list project models with and without the Foundry-Features
              header, and read each LoRA model's base model fields.
    create    create the target with azure-mgmt-cognitiveservices 15.1.0b1, pinned to the
              adapters' base model version with NoAutoUpgrade. Does not wait.
    guard     durable delete-by enforcement: at target creation + LIFETIME, delete every
              adapter on the target, then the target, and confirm absence.
    run       wait for the target, attach one adapter with the SDK and one with the
              preview Azure CLI, call base and adapters on both Entra scopes, measure
              tokens per second sequentially, then delete adapters first and the target.
    cleanup   delete adapters first, then the target, and confirm absence.

The adapters are partial RFT checkpoints of T11's cancelled gpt-oss-120b pilot,
registered by the service and kept as T41's adapter source. They show serving only;
no quality claim is made from these calls.

Sources checked 2026-12-14:
https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute
https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview
https://learn.microsoft.com/cli/azure/cognitiveservices/account/adapter-deployment
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime, timedelta
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "evidence/v2/hc1"
TARGET = "fsi-hc1-lora-87a"
SDK_ADAPTER = ("fsi-hc1-sdk-87a", "model_381d4bf8-10", "1")
CLI_ADAPTER = ("fsi-hc1-cli-87a", "model_381d4bf8-5", "1")
ADAPTERS = (SDK_ADAPTER, CLI_ADAPTER)
TEMPLATE = ("azureml://registries/azure-huggingface/deploymenttemplates/"
            "openai--gpt-oss-120b--lora-64k-nvidia-2xh100/labels/latest")
ACCELERATOR, SKU, CAPACITY = "H100_80GB", "GlobalManagedCompute", 1
TAGS = {"workshop": "fsi-ft", "owner-task": "T87"}
LIFETIME = timedelta(minutes=100)
SCOPES = ("https://ai.azure.com/.default", "https://cognitiveservices.azure.com/.default")
SPEED_PROMPT = ("Explain to a new bank operations analyst, in about 200 words, how a card "
                "chargeback moves from the cardholder's dispute to the merchant's response.")
SPEED_REPEATS = 20
MAX_TOKENS = 600


def now() -> datetime:
    return datetime.now(UTC)


def stamp(value: datetime | None = None) -> str:
    return (value or now()).isoformat(timespec="seconds")


def settings():
    sys.path.insert(0, str(ROOT / "harness"))
    from fsi_ft.config import Settings
    value = Settings.load(ROOT / ".env")
    if value.azure_config_dir:
        os.environ.setdefault("AZURE_CONFIG_DIR", value.azure_config_dir)
    return value


def credential(s):
    from azure.identity import AzureCliCredential
    return AzureCliCredential(tenant_id=s.tenant_id, process_timeout=120)


def save(name: str, value: Any, s) -> None:
    sys.path.insert(0, str(ROOT / "labs/lab00"))
    from managed_base import sanitized, write_receipt
    try:
        write_receipt(EVIDENCE / name, sanitized(value, s))
    except Exception as exc:  # a receipt failure never stops deletion
        print(f"receipt {name} not written: {type(exc).__name__}: {exc}", file=sys.stderr)


def client(s):
    from azure.mgmt.cognitiveservices import CognitiveServicesManagementClient
    c = CognitiveServicesManagementClient(credential(s), s.subscription_id)
    assert hasattr(c, "managed_compute_deployments") and hasattr(c, "adapter_deployments")
    return c


def as_dict(resource: Any) -> dict | None:
    if resource is None:
        return None
    return resource.as_dict() if hasattr(resource, "as_dict") else dict(resource)


def get_or_none(fn, *args) -> dict | None:
    from azure.core.exceptions import ResourceNotFoundError
    try:
        return as_dict(fn(*args))
    except ResourceNotFoundError:
        return None


def source_id(s, model: str, version: str) -> str:
    return f"azureai://accounts/{s.account_name}/projects/{s.project_name}/models/{model}/versions/{version}"


# ---------------------------------------------------------------- registry (read-only)

def list_models(s, scope: str, header: bool) -> dict:
    import httpx
    token = credential(s).get_token(scope).token
    headers = {"Authorization": f"Bearer {token}"}
    if header:
        headers["Foundry-Features"] = "Models=V1Preview"
    url, items, pages, status = f"{s.project_endpoint.rstrip('/')}/models?api-version=v1", [], 0, None
    with httpx.Client(timeout=60) as h:
        while url and pages < 20:
            r = h.get(url, headers=headers)
            status, pages = r.status_code, pages + 1
            if r.status_code != 200:
                return {"status": status, "error": r.text[:400], "count": len(items), "items": items}
            body = r.json()
            items += body.get("data") or body.get("value") or []
            url = body.get("nextLink") or body.get("next_link")
    return {"status": status, "pages": pages, "count": len(items), "items": items}


def registry(s) -> dict:
    out: dict[str, Any] = {"checked_at": stamp(), "mutations": 0, "paid_operations": 0, "calls": {}}
    for scope in SCOPES:
        for header in (True, False):
            key = f"{scope.split('//')[1].split('/')[0]} header={'Models=V1Preview' if header else 'none'}"
            try:
                result = list_models(s, scope, header)
            except Exception as exc:
                result = {"error": f"{type(exc).__name__}: {str(exc)[:300]}"}
            items = result.pop("items", [])
            lora = [m for m in items if isinstance(m, dict) and m.get("weightType") == "LoRA"]
            result["lora_count"] = len(lora)
            result["keys_seen"] = sorted({k for m in items if isinstance(m, dict) for k in m})
            result["lora"] = [{k: m.get(k) for k in ("name", "version", "weightType", "managedBy", "baseModel",
                                                      "derivedModelInformation", "createdAt", "source", "tags")
                               if k in m} for m in lora]
            out["calls"][key] = result
    return out


# ---------------------------------------------------------------- create

def create(s) -> dict:
    c = client(s)
    model = base_model_of_adapters(s)
    body = {"sku": {"name": SKU, "capacity": CAPACITY}, "tags": TAGS,
            "properties": {"model": model, "deploymentTemplate": TEMPLATE, "acceleratorType": ACCELERATOR,
                           "versionUpgradeOption": "NoAutoUpgrade"}}
    receipt = {"mode": "create", "requested_at": stamp(), "target": TARGET, "body": body,
               "sdk": "azure-mgmt-cognitiveservices " + sdk_version(), "api_version": c._config.api_version}
    if get_or_none(c.managed_compute_deployments.get, s.resource_group, s.account_name, TARGET) is not None:
        receipt["state"] = "already_exists"
    else:
        poller = c.managed_compute_deployments.begin_create_or_update(s.resource_group, s.account_name,
                                                                      TARGET, body)
        receipt["state"] = "submitted"
        receipt["initial_status"] = poller.status()
    receipt["after"] = summary(get_or_none(c.managed_compute_deployments.get, s.resource_group,
                                           s.account_name, TARGET))
    save("create.json", receipt, s)
    return receipt


def sdk_version() -> str:
    from azure.mgmt.cognitiveservices import _version
    return _version.VERSION


def base_model_of_adapters(s) -> str:
    """The base model URI every HC-1 adapter was trained on; they must agree."""
    listing = list_models(s, SCOPES[0], True)
    by_name = {m.get("name"): m for m in listing.get("items", []) if isinstance(m, dict)}
    bases = set()
    for _, model, _ in ADAPTERS:
        m = by_name.get(model) or {}
        base = ((m.get("derivedModelInformation") or {}).get("baseModel")) or m.get("baseModel")
        if not base:
            raise RuntimeError(f"no base model recorded for {model}")
        bases.add(base)
    if len(bases) != 1:
        raise RuntimeError(f"adapters disagree on base model: {sorted(bases)}")
    return bases.pop()


def summary(resource: dict | None) -> dict | None:
    if resource is None:
        return None
    props = resource.get("properties") or {}
    return {"name": resource.get("name"), "sku": resource.get("sku"), "tags": resource.get("tags"),
            "provisioningState": props.get("provisioningState") or props.get("provisioning_state"),
            "properties": props, "systemData": resource.get("systemData") or resource.get("system_data")}


# ---------------------------------------------------------------- cleanup and guard

def wait_absent(fn, *args, timeout: float = 1800) -> str:
    deadline = time.monotonic() + timeout
    while get_or_none(fn, *args) is not None:
        if time.monotonic() > deadline:
            raise RuntimeError("deletion not confirmed in time")
        time.sleep(15)
    return stamp()


def cleanup(s) -> dict:
    """Adapters first (every adapter on the HC-1 target plus the HC-1 names), then the target."""
    c, rg, acct = client(s), s.resource_group, s.account_name
    result: dict[str, Any] = {"adapters": {}, "started_at": stamp()}
    names = {a[0] for a in ADAPTERS}
    for a in c.adapter_deployments.list(rg, acct):
        d = as_dict(a)
        props = d.get("properties") or {}
        if (props.get("targetDeploymentName") or props.get("target_deployment_name")) == TARGET:
            names.add(d.get("name"))
    for name in sorted(names):
        if get_or_none(c.adapter_deployments.get, rg, acct, name) is None:
            result["adapters"][name] = {"already_absent_at": stamp()}
            continue
        c.adapter_deployments.begin_delete(rg, acct, name)
        result["adapters"][name] = {"delete_requested": True,
                                    "confirmed_absent_at": wait_absent(c.adapter_deployments.get, rg, acct, name)}
    if get_or_none(c.managed_compute_deployments.get, rg, acct, TARGET) is None:
        result["target"] = {"already_absent_at": stamp()}
    else:
        c.managed_compute_deployments.begin_delete(rg, acct, TARGET)
        result["target"] = {"delete_requested_at": stamp(),
                            "confirmed_absent_at": wait_absent(c.managed_compute_deployments.get, rg, acct, TARGET)}
    result["remaining_on_target"] = [as_dict(a).get("name") for a in c.adapter_deployments.list(rg, acct)
                                     if ((as_dict(a).get("properties") or {}).get("targetDeploymentName")) == TARGET]
    return result


def created_time(resource: dict | None) -> datetime | None:
    raw = ((resource or {}).get("systemData") or (resource or {}).get("system_data") or {})
    raw = raw.get("createdAt") or raw.get("created_at")
    if not raw:
        return None
    try:
        return datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    except ValueError:
        return None


def guard(s) -> dict:
    c = client(s)
    receipt: dict[str, Any] = {"mode": "guard", "armed_at": stamp(), "state": "waiting_for_target"}
    first_seen = None
    limit = None
    while True:
        try:
            target = get_or_none(c.managed_compute_deployments.get, s.resource_group, s.account_name, TARGET)
            if target is not None and limit is None:
                first_seen = first_seen or now()
                limit = min(created_time(target) or first_seen, first_seen) + LIFETIME
                receipt.update(state="armed", delete_by=stamp(limit), created_at=stamp(limit - LIFETIME))
                save("guard.json", receipt, s)
            if target is None and limit is not None:
                receipt.update(state="already_absent", checked_at=stamp())
                save("guard.json", receipt, s)
                return receipt
            if target is None and now() > datetime.fromisoformat(receipt["armed_at"]) + timedelta(minutes=30):
                receipt.update(state="target_never_appeared", checked_at=stamp())
                save("guard.json", receipt, s)
                return receipt
        except Exception as exc:
            receipt["last_error"] = f"{stamp()} {type(exc).__name__}: {str(exc)[:200]}"
        if limit is not None and now() >= limit:
            break
        time.sleep(60)
    receipt["state"] = "deleting_at_delete_by"
    save("guard.json", receipt, s)
    for attempt in range(1, 31):
        try:
            receipt["cleanup"] = cleanup(s)
            receipt.update(state="deleted_by_guard", finished_at=stamp(), attempts=attempt)
            break
        except Exception as exc:
            receipt["last_error"] = f"{stamp()} {type(exc).__name__}: {str(exc)[:200]}"
            receipt["state"] = "cleanup_retrying"
            save("guard.json", receipt, s)
            time.sleep(60)
    save("guard.json", receipt, s)
    return receipt


# ---------------------------------------------------------------- run

def chat(s, model: str, scope: str, prompt: str, max_tokens: int = MAX_TOKENS) -> dict:
    import httpx
    token = credential(s).get_token(scope).token
    url = s.openai_endpoint.rstrip("/") + "/openai/v1/chat/completions"
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens}
    started = time.monotonic()
    try:
        r = httpx.post(url, json=body, headers={"Authorization": f"Bearer {token}"}, timeout=300)
    except Exception as exc:
        return {"model_requested": model, "scope": scope, "ok": False,
                "error": f"{type(exc).__name__}: {str(exc)[:300]}", "seconds": round(time.monotonic() - started, 3)}
    seconds = round(time.monotonic() - started, 3)
    try:
        data = r.json()
    except ValueError:
        data = {"text": r.text[:400]}
    if r.status_code != 200:
        return {"model_requested": model, "scope": scope, "ok": False, "status": r.status_code,
                "error": json.dumps(data)[:400], "seconds": seconds}
    choice = (data.get("choices") or [{}])[0]
    message = choice.get("message") or {}
    usage = data.get("usage") or {}
    completion = usage.get("completion_tokens")
    return {"model_requested": model, "scope": scope, "ok": True, "status": 200,
            "model_returned": data.get("model"), "finish_reason": choice.get("finish_reason"),
            "content_chars": len(message.get("content") or ""), "content_head": (message.get("content") or "")[:160],
            "reasoning_chars": len(message.get("reasoning_content") or message.get("reasoning") or ""),
            "usage": usage, "seconds": seconds,
            "tokens_per_second": round(completion / seconds, 2) if completion and seconds else None}


def wait_ready(fn, *args, timeout: float = 2700) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        resource = get_or_none(fn, *args)
        props = (resource or {}).get("properties") or {}
        state = props.get("provisioningState") or props.get("provisioning_state")
        if state == "Succeeded":
            return resource
        if state in ("Failed", "Canceled", "Cancelled"):
            raise RuntimeError(f"provisioning ended {state}: {json.dumps(props)[:400]}")
        time.sleep(30)
    raise TimeoutError("not ready in time")


def cli_adapter(s, name: str, model: str, version: str) -> dict:
    az = shutil.which("az") or shutil.which("az.cmd") or "az"
    cmd = [az, "cognitiveservices", "account", "adapter-deployment", "create", "-g", s.resource_group,
           "-n", s.account_name, "--subscription", s.subscription_id, "--adapter-deployment-name", name,
           "--source-model-id", source_id(s, model, version), "--target-deployment-name", TARGET, "-o", "json"]
    started = now()
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    shown = ["az", "cognitiveservices", "account", "adapter-deployment", "create", "-g", "<rg>", "-n", "<account>",
             "--subscription", "<subscription>", "--adapter-deployment-name", name, "--source-model-id",
             f"azureai://accounts/<account>/projects/<project>/models/{model}/versions/{version}",
             "--target-deployment-name", TARGET, "-o", "json"]
    try:
        output = json.loads(p.stdout) if p.stdout.strip() else None
    except ValueError:
        output = {"text": p.stdout[:400]}
    return {"command": " ".join(shown), "returncode": p.returncode, "started_at": stamp(started),
            "finished_at": stamp(), "output": output, "stderr_tail": p.stderr[-600:]}


def run(s) -> dict:
    c, rg, acct = client(s), s.resource_group, s.account_name
    receipt: dict[str, Any] = {"mode": "run", "started_at": stamp(), "target": TARGET,
                               "sdk": "azure-mgmt-cognitiveservices " + sdk_version(),
                               "api_version": c._config.api_version,
                               "label": "partial RFT checkpoints from a cancelled pilot; serving test only, no quality claim"}
    write = lambda: save("run.json", receipt, s)  # noqa: E731
    try:
        target = wait_ready(c.managed_compute_deployments.get, rg, acct, TARGET)
        receipt["target_ready_at"] = stamp()
        receipt["target_ready"] = summary(target)
        write()
        # Adapter 1: Python SDK
        name, model, version = SDK_ADAPTER
        receipt["sdk_adapter_requested_at"] = stamp()
        c.adapter_deployments.begin_create_or_update(rg, acct, name, {"properties": {
            "sourceModelId": source_id(s, model, version), "targetDeploymentName": TARGET}})
        receipt["sdk_adapter"] = summary(wait_ready(c.adapter_deployments.get, rg, acct, name, timeout=1200))
        receipt["sdk_adapter_ready_at"] = stamp()
        write()
        # Adapter 2: preview Azure CLI
        name, model, version = CLI_ADAPTER
        receipt["cli_adapter_create"] = cli_adapter(s, name, model, version)
        write()
        receipt["cli_adapter"] = summary(wait_ready(c.adapter_deployments.get, rg, acct, name, timeout=1200))
        receipt["cli_adapter_ready_at"] = stamp()
        write()
        # Scope and echo checks: each model on each scope, short prompt
        short = "Name the card dispute category for a duplicate restaurant charge, in five words or fewer."
        receipt["scope_checks"] = [chat(s, m, scope, short, 300) for m in (TARGET, SDK_ADAPTER[0], CLI_ADAPTER[0])
                                   for scope in SCOPES]
        write()
        # Speed: base then adapter, one after the other, identical prompt, 20 each (+1 warm-up each)
        speed: dict[str, Any] = {"prompt": SPEED_PROMPT, "repeats": SPEED_REPEATS, "max_tokens": MAX_TOKENS,
                                 "scope": SCOPES[0], "order": "sequential: all base calls, then all adapter calls"}
        for arm, model_name in (("base", TARGET), ("adapter", SDK_ADAPTER[0])):
            speed[f"{arm}_warmup"] = chat(s, model_name, SCOPES[0], SPEED_PROMPT)
            speed[arm] = [chat(s, model_name, SCOPES[0], SPEED_PROMPT) for _ in range(SPEED_REPEATS)]
            receipt["speed"] = speed
            write()
        receipt["speed"] = speed
        receipt["state"] = "called"
    except Exception as exc:
        receipt["error"] = f"{type(exc).__name__}: {str(exc)[:600]}"
        receipt["state"] = receipt.get("state") or "failed"
    finally:
        write()
        for attempt in range(1, 6):
            try:
                receipt["cleanup"] = cleanup(s)
                receipt["cleanup_state"] = "deleted"
                break
            except Exception as exc:
                receipt["cleanup_state"] = f"retrying: {type(exc).__name__}: {str(exc)[:200]}"
                write()
                time.sleep(60)
        receipt["finished_at"] = stamp()
        write()
    return receipt


SERVERLESS = "fsi-hc1-oss120-gs-87a"


def serverless(s) -> dict:
    """Does untuned gpt-oss-120b deploy on serverless Global Standard? Create, call once, delete."""
    from azure.core.exceptions import HttpResponseError
    c, rg, acct = client(s), s.resource_group, s.account_name
    body = {"sku": {"name": "GlobalStandard", "capacity": 1}, "tags": TAGS,
            "properties": {"model": {"format": "OpenAI-OSS", "name": "gpt-oss-120b", "version": "1"}}}
    receipt: dict[str, Any] = {"mode": "serverless", "deployment": SERVERLESS, "body": body, "requested_at": stamp()}
    try:
        c.deployments.begin_create_or_update(rg, acct, SERVERLESS, body).result(timeout=900)
        receipt["created"] = summary(get_or_none(c.deployments.get, rg, acct, SERVERLESS))
        receipt["created_at"] = stamp()
        receipt["call"] = chat(s, SERVERLESS, SCOPES[0], "Name the card dispute category for a duplicate "
                               "restaurant charge, in five words or fewer.", 300)
        receipt["state"] = "deployed_and_called"
    except HttpResponseError as exc:
        receipt["state"] = "refused"
        receipt["error"] = {"status": exc.status_code, "code": getattr(exc.error, "code", None),
                            "message": str(getattr(exc.error, "message", exc))[:600]}
    except Exception as exc:
        receipt["state"] = "failed"
        receipt["error"] = f"{type(exc).__name__}: {str(exc)[:600]}"
    finally:
        if get_or_none(c.deployments.get, rg, acct, SERVERLESS) is not None:
            c.deployments.begin_delete(rg, acct, SERVERLESS)
            receipt["deleted_confirmed_at"] = wait_absent(c.deployments.get, rg, acct, SERVERLESS)
        save("serverless-gpt-oss-120b.json", receipt, s)
    return receipt


TICK_STATE = ROOT / "outputs/hc1/tick.json"  # git-ignored: a monitor never writes tracked files (O15)
COORDINATOR_CLI = Path(os.environ.get("LOCALAPPDATA", "")) / "BuildCoordinator" / "bin" / "coordinator.cmd"
RUN_COMMAND = ".\\.venv\\Scripts\\python.exe labs\\lab05\\hc1_spike.py run"


def agentbus_argv() -> list[str]:
    """Call the CLI's Python entry directly: cmd.exe would split the JSON argument at & and quotes."""
    try:
        paths = re.findall(r'"([^"]+)"', COORDINATOR_CLI.read_text(encoding="utf-8"))
        if len(paths) >= 2:
            return [paths[0], "-X", "utf8", paths[1]]
    except OSError:
        pass
    return [str(COORDINATOR_CLI)]


def tick(s) -> dict:
    """One monitor tick: enforce delete-by, and start the run job once a job slot frees.

    The repo's six-job cap can refuse a durable guard job, so the guard runs as this
    tick every 10 minutes instead. It writes only the git-ignored tick state, plus
    guard.json when it actually deletes.
    """
    try:
        state = json.loads(TICK_STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {}
    state["last_tick"] = stamp()
    c = client(s)
    target = get_or_none(c.managed_compute_deployments.get, s.resource_group, s.account_name, TARGET)
    if target is None:
        state["target"] = "absent"
    else:
        created = created_time(target) or now()
        limit = created + LIFETIME
        state.update(target="present", created_at=stamp(created), delete_by=stamp(limit))
        if now() >= limit:
            receipt = {"mode": "guard (monitor tick)", "state": "deleting_at_delete_by", "delete_by": stamp(limit),
                       "created_at": stamp(created), "deleting_at": stamp()}
            receipt["cleanup"] = cleanup(s)
            receipt.update(state="deleted_by_guard", finished_at=stamp())
            save("guard.json", receipt, s)
            state["guard"] = "deleted_by_guard " + stamp()
        elif not state.get("run_job"):
            p = subprocess.run([*agentbus_argv(), "tool", "start_job", "--as", "agent_a", "--json", json.dumps(
                {"task_id": "T87", "name": "T87 HC-1 run: SDK + CLI adapters, scope checks, base vs adapter tokens/s, "
                 "delete in order", "command": RUN_COMMAND, "cwd": str(ROOT), "timeout_minutes": 150})],
                capture_output=True, text=True, timeout=120)
            found = re.search(r'"job_id":\s*"(J\d+)"', p.stdout)
            if p.returncode == 0 and found:
                state["run_job"] = found.group(1)
            else:
                state["run_job_refused"] = (stamp() + " " + (p.stdout + p.stderr).strip())[:300]
    TICK_STATE.parent.mkdir(parents=True, exist_ok=True)
    TICK_STATE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return state


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("mode", choices=["registry", "create", "guard", "run", "cleanup", "tick", "serverless"])
    args = parser.parse_args()
    s = settings()
    if args.mode == "registry":
        receipt = registry(s)
        save("registry.json", receipt, s)
    elif args.mode == "create":
        receipt = create(s)
    elif args.mode == "guard":
        receipt = guard(s)
    elif args.mode == "run":
        receipt = run(s)
    elif args.mode == "tick":
        receipt = tick(s)
    elif args.mode == "serverless":
        receipt = serverless(s)
    else:
        receipt = {"mode": "cleanup", "at": stamp(), "cleanup": cleanup(s)}
        save("cleanup.json", receipt, s)
    print(json.dumps(receipt, default=str)[:3000])
    failed = receipt.get("mode") == "run" and receipt.get("cleanup_state") != "deleted"
    sys.exit(1 if failed or receipt.get("state") == "cleanup_retrying" else 0)


if __name__ == "__main__":
    main()
