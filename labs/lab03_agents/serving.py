"""Serverless deployments for the Lab 3 agent climb, rungs R0 and R1 (T91, lead decision D3).

Run from the repository root:
    python -m labs.lab03_agents.serving deploy --role specialist --hours 48
    python -m labs.lab03_agents.serving smoke --lab 3A
    python -m labs.lab03_agents.serving release --role specialist
    python -m labs.lab03_agents.serving reconcile --role optimizer   # F952: when the local clock ran ahead
    python -m labs.lab03_agents.serving sweep      # the t91-serving-sweep monitor, every 10 minutes

Three roles. The specialist is gpt-oss-120b Global Standard, called by the
extract_fields and assign_code tools for R0 and R1 (D3). The orchestrator is
gpt-5.4-mini, also the optimizer's eval model. The optimizer role is gpt-5.4,
deployed only for an R1 run. Serverless deployments bill per token, so the
lead keeps the specialist and the orchestrator through R0 and R1 and deletes
them when R1 is recorded; each one still has a delete-by time, and the sweep
deletes it once that time has passed.

Each deployment has one receipt file, evidence/v2/hc5/serving/<name>.json,
with one entry per lifecycle: the intent (written before the create is sent),
the create outcome and the deletion. A lifecycle is pending from its intent
until its deletion is recorded. A deletion only touches a live deployment
whose creation time matches the one this lifecycle recorded.

The smoke test runs the agent code in this process, not in the hosted
container, against the live deployments: one HC-3 optimizer case per family,
scored against its rules-derived gold. It records ids, tool calls, validity,
usage and the score, never packet text.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
RUN = subprocess.run  # the ARM command runner behind the helper; tests replace it
if str(ROOT / "harness") not in sys.path:
    sys.path.insert(0, str(ROOT / "harness"))

OWNER = "T91"
SERVING = ROOT / "evidence" / "v2" / "hc5" / "serving"
REGISTRY = ROOT / "evidence" / "RESOURCES.md"
# Capacity N on Global Standard is N thousand tokens per minute (the HC-1 receipt shows capacity 1 as 1 request
# and 1,000 tokens per minute). Serverless bills per token, so capacity costs nothing while idle.
ROLES = {
    "specialist": {"name": "fsi-lab03-oss120b-91a", "model": "gpt-oss-120b", "model_version": "1",
                   "model_format": "OpenAI-OSS", "sku": "GlobalStandard", "capacity": 1000},
    "orchestrator": {"name": "fsi-lab03-orch-91a", "model": "gpt-5.4-mini", "model_version": "2026-03-17",
                     "model_format": "OpenAI", "sku": "GlobalStandard", "capacity": 500},
    "optimizer": {"name": "fsi-lab03-optmodel-91a", "model": "gpt-5.4", "model_version": "2026-03-05",
                  "model_format": "OpenAI", "sku": "GlobalStandard", "capacity": 100},
}
# The round-3 preregistered request options for gpt-oss-120b (labs/round3/preregister.py), so the specialists
# answer as they did in T83 and T90.
EXTRACT_OPTIONS = {"reasoning_effort": "medium", "max_completion_tokens": 8192, "temperature": 1}
CODE_OPTIONS = {"reasoning_effort": "high", "max_completion_tokens": 8192, "temperature": 1}


def stamp() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def settings():
    from fsi_ft.config import Settings
    return Settings.load()


def receipt_path(role: str) -> Path:
    return SERVING / (ROLES[role]["name"] + ".json")


def lifecycles(role: str) -> list[dict]:
    path = receipt_path(role)
    return json.loads(path.read_text(encoding="utf-8"))["lifecycles"] if path.exists() else []


def save(role: str, items: list[dict]) -> None:
    SERVING.mkdir(parents=True, exist_ok=True)
    value = {"name": ROLES[role]["name"], "owner_task": OWNER, "role": role, "lifecycles": items}
    part = receipt_path(role).with_suffix(".part")
    part.write_bytes((json.dumps(value, indent=1, sort_keys=True) + "\n").encode("utf-8"))
    part.replace(receipt_path(role))


def pending(role: str) -> dict | None:
    items = lifecycles(role)
    return items[-1] if items and "deleted" not in items[-1] else None


def _utc(text: str) -> datetime:
    """An ARM or local ISO time to the second, as UTC (ARM times can carry seven fractional digits)."""
    return datetime.fromisoformat(text[:19]).replace(tzinfo=UTC)


def identity(value: dict) -> dict:
    """What proves which deployment this is: its creation time and model name, nothing account-specific."""
    return {"created_at": (value.get("systemData") or {}).get("createdAt"),
            "model": ((value.get("properties") or {}).get("model") or {}).get("name")}


def failure(error: BaseException) -> dict:
    """A failure for public evidence: its type and service error code only, never the message. A CLI timeout's
    message holds the ARM URL, with the subscription, resource group and account names."""
    code = getattr(error, "error_code", None)
    return {"type": type(error).__name__, **({"error_code": code} if isinstance(code, str) else {})}


def proof(latest: dict) -> str | None:
    """The creation time this lifecycle can prove it created, or None.

    Proof is the identity on_created saved after a PUT this lifecycle sent, created no earlier than that PUT
    was sent (the second it was stamped, before the az process started) and strictly after the intent, and
    unchanged by any later poll (a different createdAt in the final result means the deployment was replaced).
    PUT is create-or-update, so an identity older than the PUT is a deployment that already existed: no proof.
    Receipts written before create_identity existed (the two R0 deployments) prove it by a creation time
    strictly after their intent.

    The stamps are local and createdAt is the service's, so a local clock running ahead can put the PUT stamp
    after the creation (F952: 3 seconds on 15 December). Then the only other proof is a reconciliation against
    the service's own record (``reconcile``): the saved identity, unchanged, inside the window's single
    deployment write, which created the deployment."""
    create, saved = latest.get("create") or {}, latest.get("create_identity")
    if saved is not None:
        if not saved.get("put_sent") or not saved.get("created_at"):
            return None
        final = create.get("created_at")
        if final not in (None, saved["created_at"]):
            return None
        made = _utc(saved["created_at"])
        if made <= _utc(latest["intent_at"]) or (saved.get("put_at") and made < _utc(saved["put_at"])):
            check = latest.get("ownership_reconciliation") or {}
            proven = check.get("result") == "proven" and check.get("created_at") == saved["created_at"]
            return saved["created_at"] if proven else None
        return saved["created_at"]
    final = create.get("created_at")
    return final if final and _utc(final) > _utc(latest["intent_at"]) else None


def _instant(text: str) -> datetime:
    """An ARM or local ISO time to the microsecond, as UTC."""
    head, _, rest = text.replace("+00:00", "").rstrip("Z").partition(".")
    return datetime.fromisoformat(head[:19]).replace(tzinfo=UTC, microsecond=int((rest + "000000")[:6]))


def signed_in() -> str:
    """The account az is signed in with, compared with the write's caller and never written down."""
    out = RUN([shutil.which("az") or "az", "account", "show", "--query", "user.name", "-o", "tsv"], capture_output=True, text=True,
              timeout=120, check=True)
    return out.stdout.strip().lower()


def write_events(name: str, start: datetime, end: datetime) -> list[dict]:
    """The ARM activity log's deployment writes for this deployment between start and end, in service time.

    The query and the filter use the deployment's full resource ID under this account, so a deployment of the
    same name under another account in the resource group never counts as a write on ours."""
    conf = settings()
    resource_id = f"{conf.account_resource_id}/deployments/{name}"
    out = RUN([shutil.which("az") or "az", "monitor", "activity-log", "list", "--subscription", conf.subscription_id,
               "--resource-id", resource_id, "--start-time", start.strftime("%Y-%m-%dT%H:%M:%SZ"),
               "--end-time", end.strftime("%Y-%m-%dT%H:%M:%SZ"), "--query",
               "[?operationName.value=='Microsoft.CognitiveServices/accounts/deployments/write']", "-o", "json"],
              capture_output=True, text=True, timeout=300, check=True)
    events = []
    for item in json.loads(out.stdout or "[]"):
        if (item.get("resourceId") or "").lower() == resource_id.lower():
            events.append({"t": item["eventTimestamp"], "status": (item.get("status") or {}).get("value"),
                           "substatus": (item.get("subStatus") or {}).get("value"),
                           "caller": (item.get("caller") or "").lower(), "operation": item.get("correlationId")})
    return events


def reconcile(latest: dict) -> dict | None:
    """Check a PUT this lifecycle sent against the activity log when the local stamps cannot prove it (F952).

    Proven only when the window from 15 minutes before the intent to 15 minutes after the create outcome
    holds exactly one write operation on this name, by the signed-in account, that succeeded with status
    Created (the service made a new deployment, so nothing of that name existed before it), and the saved
    creation time lies between that write's start and its success. A second write in the window (another
    create, or an update), an update status, or a creation time outside the write leaves it unproven. The
    original identity and stamps are kept; the check is added beside them."""
    saved = latest.get("create_identity") or {}
    if not saved.get("put_sent") or not saved.get("created_at"):
        return None
    start = _utc(latest["intent_at"]) - timedelta(minutes=15)
    end = _utc((latest.get("create") or {}).get("at") or latest["intent_at"]) + timedelta(minutes=15)
    events = write_events(latest["name"], start, end)
    operations = {e["operation"] for e in events}
    check = {"at": stamp(), "source": "ARM activity log", "window": [start.isoformat(), end.isoformat()],
             "writes": len(operations), "created_at": saved["created_at"], "result": "not_proven"}
    if len(operations) == 1 and None not in operations:
        began = [e for e in events if e["status"] == "Started"]
        done = [e for e in events if e["status"] == "Succeeded"]
        if len(began) == 1 and len(done) == 1:
            made = _instant(saved["created_at"])
            check.update({"write_started": began[0]["t"], "write_succeeded": done[0]["t"],
                          "substatus": done[0]["substatus"],
                          "caller_is_signed_in_account": {e["caller"] for e in events} == {signed_in()}})
            if (check["substatus"] == "Created" and check["caller_is_signed_in_account"]
                    and _instant(began[0]["t"]) <= made <= _instant(done[0]["t"])):
                check["result"] = "proven"
    latest["ownership_reconciliation"] = check
    return check


def absent_or_unknown(name: str) -> dict:
    """Read-only reconciliation when ownership was never established: absent, or left alone for a person."""
    from fsi_ft import deploy as d
    try:
        d.get_deployment(settings(), name)
    except d.ArmError as error:
        if error.not_found:
            return {"name": name, "status": "already_absent"}
        raise
    return {"name": name, "status": "ownership_unknown",
            "reason": "a deployment with this name exists but this lifecycle has no proof it created it; not deleted"}


def deploy(role: str, hours: float) -> dict:
    """Create one deployment: the intent first, then the PUT, then the registry row and the outcome."""
    from fsi_ft import deploy as d
    from fsi_ft.cleanup import record_resource
    if pending(role):
        raise SystemExit(f"{ROLES[role]['name']} has a lifecycle that is not released yet: run release first")
    spec = dict(ROLES[role])
    intent = {"intent_at": stamp(), "delete_by": (datetime.now(UTC) + timedelta(hours=hours)).isoformat(
        timespec="seconds"), **spec}
    items = lifecycles(role) + [intent]
    save(role, items)
    accepted, sent = [], []

    def runner(command, **kwargs):
        # Sees every ARM call the helper makes, so a PUT sent by this lifecycle is proven, not inferred: the
        # helper's same-spec path reports an existing deployment through on_created without any PUT.
        if command[command.index("--method") + 1] == "PUT":
            sent.append(stamp())
        return RUN(command, **kwargs)

    def on_created(value):
        # The identity is saved as soon as the service returns it, so a later timeout cannot lose it.
        accepted.append(stamp())
        intent["create_identity"] = {**identity(value), "put_sent": bool(sent), "put_at": sent[0] if sent else None}
        save(role, items)
        record_resource(spec["name"], "deployment", owner_task=OWNER, delete_by=intent["delete_by"],
                        created=intent["intent_at"], registry=REGISTRY)
    try:
        result = d.create_deployment(settings(), spec["name"], model=spec["model"],
                                     model_version=spec["model_version"], model_format=spec["model_format"],
                                     sku=spec["sku"], capacity=spec["capacity"], runner=runner,
                                     on_created=on_created)
    except BaseException as error:
        intent["create"] = {"at": stamp(), "outcome": "created" if accepted else
                            "refused" if isinstance(error, d.DeploymentExists) else "unknown",
                            "error": failure(error)}
        save(role, items)
        raise
    props = result.get("properties", {})
    intent["create"] = {"at": stamp(), "outcome": "created", "state": props.get("provisioningState"),
                        "created_at": (result.get("systemData") or {}).get("createdAt"),
                        "model": props.get("model"), "rate_limits": props.get("rateLimits"),
                        "rai_policy": props.get("raiPolicyName"), "tags": result.get("tags")}
    save(role, items)
    return intent


def release(role: str) -> dict | None:
    """Delete the deployment if this lifecycle created it, and close its registry row."""
    from fsi_ft import cleanup, deploy as d
    items = lifecycles(role)
    latest = items[-1] if items and "deleted" not in items[-1] else None  # the object saved below
    if latest is None:
        return None
    create = latest.get("create") or {}
    known = proof(latest)
    if (not known and create.get("outcome") != "refused" and "ownership_reconciliation" not in latest
            and reconcile(latest) is not None):
        save(role, items)  # the check is kept whatever it finds
        known = proof(latest)
    if create.get("outcome") == "refused":
        value = {"status": "not_owned", "reason": "the create was refused, so nothing of ours exists"}
    elif not known:
        # No proof that this lifecycle created what is live: look, never delete.
        value = absent_or_unknown(latest["name"])
    else:
        model = (latest.get("create_identity") or {}).get("model") or latest["model"]

        def owned(live):
            return (identity(live)["created_at"] == known and identity(live)["model"] == model)
        value = d.delete_deployment(settings(), latest["name"], owned=owned)
    if value["status"] in ("deleted", "already_absent", "not_owned"):
        row = next((r for r in cleanup.read_registry(REGISTRY) if r.name == latest["name"] and r.owner_task == OWNER
                    and r.created == latest["intent_at"] and r.status not in cleanup.DONE), None)
        if row:
            cleanup._mark(REGISTRY, row, value["status"])
    if value["status"] == "ownership_unknown":
        # The lifecycle stays pending, so the registry row stays open for a person; nothing was deleted.
        latest.setdefault("release_checks", []).append({"at": stamp(), **value})
        save(role, items)
        return value
    latest["deleted"] = {"at": stamp(), **value}
    save(role, items)
    return latest["deleted"]


def sweep(*, clock=lambda: datetime.now(UTC), note=print) -> list[dict]:
    """Release every pending lifecycle whose delete-by time has passed. Nothing pending: no sign-in, no write."""
    done = []
    for role in ROLES:
        latest = pending(role)
        if latest is None:
            continue
        if clock() < datetime.fromisoformat(latest["delete_by"]):
            note(f"{latest['name']} kept until {latest['delete_by']}")
            continue
        value = release(role)
        note(f"released {latest['name']} (past delete-by): {json.dumps(value)}")
        done.append(value)
    if not done and not any(pending(role) for role in ROLES):
        note("nothing pending")
    return done


def live_callers(conf):
    """The orchestrator's Responses call and the specialists' Chat Completions call, on the live deployments."""
    from fsi_ft.clients import make_client
    api = make_client(conf, timeout=600, max_retries=3)
    orchestrator, specialist = ROLES["orchestrator"]["name"], ROLES["specialist"]["name"]

    def respond(instructions, items, tool_list):
        response = api.responses.create(model=orchestrator, instructions=instructions, input=items,
                                        tools=tool_list, store=False, include=["reasoning.encrypted_content"])
        dumped = response.model_dump(exclude_none=True)
        return {"output": dumped.get("output", []), "usage": dumped.get("usage") or {}}

    def call(messages, options):
        reply = api.chat.completions.create(model=specialist, messages=messages, **options)
        usage = reply.usage.model_dump(exclude_none=True) if reply.usage else {}
        return {"content": reply.choices[0].message.content or "", "usage": usage, "deployment": specialist}
    return respond, call


def smoke(lab: str) -> dict:
    """One optimizer case per family through the agent code on the live deployments."""
    from labs.lab03_agents import agent, gold, tools
    for role in ("specialist", "orchestrator"):
        if pending(role) is None or (pending(role).get("create") or {}).get("outcome") != "created":
            raise SystemExit(f"deploy the {role} first")
    folder = ROOT / "labs" / "lab03_agents" / "hosted" / "configs" / lab / "baseline"
    instructions = (folder / "instructions.md").read_text(encoding="utf-8")
    definitions = json.loads((folder / "tools.json").read_text(encoding="utf-8"))
    respond, call = live_callers(settings())
    results = []
    for case in gold.cases(lab, "optimizer", limit=1):
        started = time.monotonic()
        try:
            result = agent.run_case(case, instructions=instructions, tool_definitions=definitions, respond=respond,
                                    call=call, extract_options=EXTRACT_OPTIONS, code_options=CODE_OPTIONS)
        except Exception as error:  # the smoke records the failure and goes on to the next family
            results.append({"case_id": case["case_id"], "subtask": case["subtask"],
                            "error": type(error).__name__ + ": " + str(error)[:400]})
            continue
        scored = gold.score_row(case, result, 0)
        results.append({"case_id": case["case_id"], "subtask": case["subtask"],
                        "seconds": round(time.monotonic() - started, 1), "turns": result["turns"],
                        "stopped": result["stopped"], "tool_calls": [t["tool"] for t in result["tool_calls"]],
                        "tool_errors": [t["tool"] for t in result["tool_calls"] if not t["ok"]],
                        "specialist_calls": [{k: c.get(k) for k in ("tool", "deployment", "usage")}
                                             for c in result["specialist_calls"]],
                        "orchestrator_usage": result["orchestrator_usage"],
                        "extraction_valid": result["extraction"] is not None,
                        "coding_valid": result["coding"] is not None,
                        "eligible": scored["eligible"], "correct": scored["correct"],
                        "abstentions": result.get("abstentions"),
                        "gold_flags": scored["gold_flags"], "predicted_flags": scored["predicted_flags"]})
    value = {"at": stamp(), "lab": lab, "split": "optimizer", "route": "agent code in this process (not the hosted "
             "container), Responses on the orchestrator, Chat Completions on the specialist",
             "deployments": {role: ROLES[role]["name"] for role in ("orchestrator", "specialist")},
             "extract_options": EXTRACT_OPTIONS, "code_options": CODE_OPTIONS,
             "families": sorted(tools.FAMILIES[lab]), "cases": results}
    SERVING.mkdir(parents=True, exist_ok=True)
    (SERVING / f"smoke-{lab}.json").write_bytes((json.dumps(value, indent=1, sort_keys=True) + "\n").encode("utf-8"))
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("deploy")
    p.add_argument("--role", choices=sorted(ROLES), required=True)
    p.add_argument("--hours", type=float, required=True)
    p = sub.add_parser("release")
    p.add_argument("--role", choices=sorted(ROLES), required=True)
    p = sub.add_parser("reconcile")
    p.add_argument("--role", choices=sorted(ROLES), required=True)
    sub.add_parser("sweep")
    p = sub.add_parser("smoke")
    p.add_argument("--lab", choices=["3A", "3B", "3C", "3D"], required=True)
    args = parser.parse_args(argv)
    if args.command == "deploy":
        print(json.dumps(deploy(args.role, args.hours), indent=1))
    elif args.command == "release":
        print(json.dumps(release(args.role), indent=1))
    elif args.command == "reconcile":
        items = lifecycles(args.role)
        latest = items[-1] if items and "deleted" not in items[-1] else None
        check = reconcile(latest) if latest else None
        if check is not None:
            save(args.role, items)
        print(json.dumps(check, indent=1))
    elif args.command == "sweep":
        sweep()
    else:
        print(json.dumps(smoke(args.lab), indent=1))


if __name__ == "__main__":
    main()
