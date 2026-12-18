"""First-answer pattern capture and offline reports for a committed held-out plan.

Run capture through an AgentBus durable job. This command creates no host,
extends no deadline, and never selects a model. A durable owner and exact
live incarnation are required for validation hosts, fresh measurement hosts
and the Managed Compute baseline. A closed host cannot be recreated here.

The report command reads saved evidence only. Missing, partial, historical
and unavailable cells stay explicit; pattern results make no workflow claim.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import time

from fsi_ft.clients import TOKEN_SCOPE, make_client
from fsi_ft.config import Settings
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled, stamp
from labs.lab01.evaluate import SerialTokenCredential
from labs.lab04.run_cloud import resource_lock
from labs.round2 import infer
from labs.round2.scoped_eval import public_safe
from labs.round2.scoped_host import ScopedCliCredential
from labs.round3 import capture as validation_capture
from labs.round3 import evaluate, heldout, host, train

ROOT = Path(__file__).resolve().parents[2]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def archive_reference(root, reference, expected_path):
    """Read only an exact cell artifact, including its declared split folder."""
    if reference.get("path") != expected_path:
        raise ValueError("Saved reference is outside its exact capture cell")
    path = heldout._path(root, expected_path)
    raw = path.read_bytes()
    if heldout._digest(raw) != reference.get("sha256"):
        raise ValueError("Saved archive bytes changed")
    return json.loads(raw)


def locations(plan, pack, split, role, *, root=ROOT):
    if pack not in plan["packs"] or split not in plan["splits"] or role not in heldout.ROLES:
        raise ValueError("Capture cell is outside the committed plan")
    suffix = Path(plan["id"]) / pack / split / role
    return root / "outputs/round3/heldout" / suffix, root / "evidence/round3/heldout" / suffix


def admitted(reference, pack, split, role, *, root=ROOT):
    """Static metadata gates only; this function opens no dataset item."""
    plan, commit = heldout.validate_plan_reference(reference, root=root)
    if plan["phase"] != "pattern" or plan["samples_per_item"] != 1 or plan["workflow_claim"]:
        raise ValueError("This driver supports first-sample pattern measurement only")
    locations(plan, pack, split, role, root=root)
    if plan["packs"][pack]["models"][role]["status"] != "ready":
        raise ValueError("Historical or unavailable roles have no live capture cell")
    path = root / f"outputs/round3/heldout/{plan['id']}/freeze.json"
    expected = {"task": "T83", "plan_reference": reference, "plan_sha256": plan["plan_sha256"],
                "plan_commit": commit, "phase": plan["phase"]}
    if not path.is_file() or read(path) != expected:
        raise ValueError("Freeze the exact committed plan before capture")
    return plan


def lifecycle_identity(settings, model, pack, role, *, root=ROOT):
    """Require the declared owner's liveness, lineage and exact ARM identity."""
    descriptor = model.get("lifecycle", {})
    if descriptor.get("kind") == "round3.managed":
        from . import managed_transport
        return managed_transport.lifecycle_identity(settings, model, pack, role, root=root)
    if descriptor.get("kind") == "round3.measurement_host":
        from . import measurement_host
        operation_id = descriptor.get("operation_id")
        _, public = measurement_host.paths(operation_id, root=root)
        reference = descriptor.get("intent_reference", {})
        if reference.get("path") != (public / "intent.json").relative_to(root).as_posix():
            raise ValueError("Measurement lifecycle needs its exact immutable intent")
        intent = heldout._reference(root, reference)
        if (model.get("serving") != "serverless" or intent.get("task") != "T83"
                or intent.get("operation_id") != operation_id or intent.get("pack") != pack
                or intent.get("role") != role or intent.get("name") != model["identity"]["deployment"]
                or intent.get("model", {}).get("name") != model["identity"]["model"]["name"]
                or intent.get("delete_by") != model.get("delete_by")):
            raise ValueError("Measurement lifecycle differs from its declared model role")
        return measurement_host.identity(settings, operation_id, root=root)
    cid = descriptor.get("candidate_id")
    if descriptor.get("kind") != "round3.host" or role != "round3":
        raise ValueError("No supported durable lifecycle adapter for this capture role")
    if host.candidate(cid)[0] != pack or model.get("serving") != "serverless":
        raise ValueError("Round-3 lifecycle candidate or serving route differs")
    if root.resolve() != host.ROOT.resolve():
        raise ValueError("The durable host owner belongs to another repository")
    expected_path = f"evidence/round3/hosting/{cid}/intent.json"
    reference = descriptor.get("intent_reference", {})
    if reference.get("path") != expected_path:
        raise ValueError("Lifecycle needs its exact immutable hosting intent reference")
    intent = heldout._reference(root, reference)
    if (intent.get("task") != "T83" or intent.get("candidate_id") != cid
            or intent.get("name") != model["identity"]["deployment"]
            or intent.get("model") != model["identity"]["model"]["name"]
            or intent.get("delete_by") != model["delete_by"]):
        raise ValueError("Lifecycle ownership, model or original deadline changed")
    # host.identity checks the OS owner lock, heartbeat age, stop marker,
    # original deadline less cleanup margin, training lineage and live ARM.
    return host.identity(settings, cid)


def metadata_snapshot(plan, *, root=ROOT):
    """Hash large candidate receipts once, retaining file-change fingerprints."""
    result = {}
    for relative, sha in plan["validation_candidate_files"].items():
        path = heldout._path(root, relative)
        before = path.stat()
        if hash_file(path) != sha:
            raise ValueError("Frozen validation candidate bytes changed")
        after = path.stat()
        fingerprint = lambda stat: (stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)
        if fingerprint(before) != fingerprint(after):
            raise ValueError("Validation candidate changed during admission")
        result[relative] = fingerprint(after)
    return result


def dispatch_plan_check(reference, plan, snapshot, *, root=ROOT):
    """Check small frozen inputs and reject candidate-file changes without reparsing them."""
    bindings = {reference["path"]: reference["sha256"],
        "evidence/round3/preregistration.json": plan["preregistration_sha256"],
        plan["selection_reference"]["path"]: plan["selection_reference"]["sha256"],
        **plan["source_hashes"]}
    if plan.get("scope_decision"):
        bindings[plan["scope_decision"]["path"]] = plan["scope_decision"]["sha256"]
    if any(hash_file(heldout._path(root, relative)) != sha for relative, sha in bindings.items()):
        raise ValueError("Frozen plan, source changed, or registration/selection bytes changed")
    if set(snapshot) != set(plan["validation_candidate_files"]):
        raise ValueError("Candidate snapshot scope differs")
    for relative, fingerprint in snapshot.items():
        stat = heldout._path(root, relative).stat()
        if (stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns) != fingerprint:
            raise ValueError("Frozen candidate file changed during capture")


def runtime_check(reference, plan, pack, split, role, settings, *, root=ROOT,
                  identity_reader=lifecycle_identity, enable_check=enabled, snapshot=None):
    enable_check(root)
    if snapshot is None and admitted(reference, pack, split, role, root=root) != plan:
        raise ValueError("Committed plan changed during capture")
    if snapshot is not None:
        dispatch_plan_check(reference, plan, snapshot, root=root)
    model = plan["packs"][pack]["models"][role]
    if (model.get("lifecycle", {}).get("kind") == "round3.host"
            and model["lifecycle"].get("candidate_id") != plan["packs"][pack]["selected_candidate_id"]):
        raise ValueError("Host lifecycle differs from the validation-selected candidate")
    deadline = datetime.fromisoformat(model["delete_by"]).timestamp()
    if deadline - host.CLEANUP_MARGIN - time.time() <= 150:
        raise ValueError("Insufficient original hosting window for one more request")
    identity = identity_reader(settings, model, pack, role, root=root)
    if identity != model["identity"]:
        raise ValueError("Live deployment incarnation differs from the committed plan")
    return identity


def cell_plan(plan, reference, pack, split, role, records):
    cell = plan["packs"][pack]
    if (len(records) != heldout.SPLITS[split] or len({r["id"] for r in records}) != len(records)
            or any(r["pack"] != pack or r["split"] != split
                   or r["source_sha256"] != cell["datasets"][split]["source_sha256"]
                   or r["request_options"] != cell["options"] for r in records)):
        raise ValueError("Capture requires the complete frozen pack/split/settings")
    for record in records:
        evaluate.check_record(record)
    return {"task": "T83", "evaluation_plan_reference": deepcopy(reference),
            "evaluation_plan_sha256": plan["plan_sha256"], "pack": pack, "split": split,
            "role": role, "sample_index": 0, "workflow_claim": False,
            "identity": deepcopy(cell["models"][role]["identity"]),
            "options": deepcopy(cell["options"]),
            "record_bindings": [{"id": r["id"], "binding_sha256": r["binding_sha256"]} for r in records]}


def expected_contract(record, capture_plan):
    """The exact sample-zero format used by validation_capture.sample_once."""
    return {"plan_sha256": canonical_hash(capture_plan), "record_id": record["id"],
            "source_sha256": record["source_sha256"], "binding_sha256": record["binding_sha256"],
            "sample_index": 0, "messages": record["messages"], "options": record["request_options"],
            "deployment": capture_plan["identity"]["deployment"],
            "identity_sha256": canonical_hash(capture_plan["identity"])}


def record_spend(plan, pack, split, role, records, *, root=ROOT):
    """One planning estimate per paid cell, separate from its owner's hosting."""
    model = plan["packs"][pack]["models"][role]
    if model["serving"] == "managed":
        if model.get("lifecycle", {}).get("kind") != "round3.managed":
            raise ValueError("Managed Compute requires its dedicated hosting lifecycle receipt")
        from . import managed_transport
        return managed_transport.record_hosting_estimate(model, root=root)
    if model["serving"] != "serverless":
        raise ValueError("Unknown hosting accounting route")
    key, rate = infer.price_for(model["identity"], price_file=root / "evidence/lab00/prices.json")
    input_estimate = sum(len(json.dumps(r["messages"], ensure_ascii=False).encode()) / 2 for r in records)
    output_estimate = len(records) * plan["packs"][pack]["options"]["max_completion_tokens"]
    estimate = (input_estimate * rate["input_per_million"] + output_estimate * rate["output_per_million"]) / 1e6
    owner_task = plan.get("execution_owner", "T83")
    marker = f"<!-- {owner_task} heldout {plan['id']} {pack} {split} {role} -->"
    with resource_lock("spend.lock"):
        path = root / "evidence/SPEND.md"
        raw = path.read_bytes()
        if marker.encode() not in raw:
            addition = (f"\n{marker}\n- {stamp()}: {owner_task} `{plan['id']}/{pack}/{split}/{role}`, "
                        f"{len(records)} first requests, USD {estimate:.6f} planning estimate. "
                        "Input bytes/2 and maximum output budget; hosting logged by its owner. "
                        "[Dated rate](lab00/prices.json). Saved token telemetry supplies the capture receipt estimate.\n")
            path.write_bytes(raw + addition.encode())
    return {"price_key": key, "rate": rate, "planning_estimate_usd": estimate,
            "price_file_reference": {"path": "evidence/lab00/prices.json",
                                     "sha256": hash_file(root / "evidence/lab00/prices.json")}}


def usage_cost(responses, rate):
    if rate is None:
        return None
    if any(type(response.get(k)) is not int or response[k] < 0
           for response in responses for k in ("prompt_tokens", "completion_tokens")):
        return None
    return sum((r["prompt_tokens"] * rate["input_per_million"]
                + r["completion_tokens"] * rate["output_per_million"]) / 1e6 for r in responses)


def capture(reference, pack, split, role, *, root=ROOT, settings=None, client=None,
            identity_reader=lifecycle_identity, enable_check=enabled):
    """Capture one entire cell; a dispatch with no saved answer is never replayed."""
    enable_check(root)
    plan = admitted(reference, pack, split, role, root=root)
    local, public = locations(plan, pack, split, role, root=root)
    with infer.file_lock(local / "capture.lock"), ExitStack() as stack:
        validation_capture.assert_resolved(local)
        if (public / "result.json").is_file():
            # Completed saved evidence remains usable after the bounded host
            # is deleted. This path makes no live call and loads no dataset.
            return verify_saved(reference, read(public / "result.json"), root=root)
        settings = settings or Settings.load(root / ".env")
        model = plan["packs"][pack]["models"][role]
        managed_route = model.get("lifecycle", {}).get("kind") == "round3.managed"
        snapshot = metadata_snapshot(plan, root=root)
        offline_complete = False
        saved_pending_count = None
        record_path = local / "records.json"
        if record_path.is_file() and (local / "plan.json").is_file():
            records = read(record_path)
            cp = cell_plan(plan, reference, pack, split, role, records)
            if read(local / "plan.json") != cp or read(public / "capture-plan.json") != cp:
                raise ValueError("Saved evaluation records differ from their frozen bindings")
            saved_pending_count = sum(not (local / "responses" / (canonical_hash(expected_contract(r, cp)) + ".json")).is_file()
                                      for r in records)
            offline_complete = saved_pending_count == 0
        if offline_complete:
            # A crash after the last answer must not require a new live host.
            # Every subsequent sample_once call can only reuse a saved answer.
            identity = plan["packs"][pack]["models"][role]["identity"]
        else:
            identity = runtime_check(reference, plan, pack, split, role, settings, root=root,
                identity_reader=identity_reader, enable_check=enable_check, snapshot=snapshot)
            if managed_route:
                from . import managed_owner
                managed_owner.capture_preflight(model, saved_pending_count if saved_pending_count is not None else heldout.SPLITS[split], root=root,
                                                dispatcher_concurrency=1)
            # Static, freeze and live-owner checks precede the first item byte.
            records = heldout.load_records(reference, pack, split, role=role, root=root)
            cp = cell_plan(plan, reference, pack, split, role, records)
        public_safe(cp, settings)
        evaluate.write_candidate(local / "plan.json", cp)
        evaluate.write_candidate(public / "capture-plan.json", cp)
        evaluate.write_candidate(record_path, records)
        remaining = datetime.fromisoformat(plan["packs"][pack]["models"][role]["delete_by"]).timestamp()
        pending = [r for r in records if not (local / "responses" / (canonical_hash(expected_contract(r, cp)) + ".json")).exists()]
        if pending:
            if managed_route:
                from . import managed_owner
                forecast = managed_owner.capture_preflight(model, len(pending), root=root,
                                                           dispatcher_concurrency=1)
            else:
                forecast = host.pacing_preflight(pending, identity["rate_limits"], samples=1,
                    options=cp["options"], available_seconds=max(0., remaining - host.CLEANUP_MARGIN - time.time()))
                if not forecast["fits_remaining_window"]:
                    raise ValueError("Remaining first answers do not fit the immutable hosting window")
            # Mutable operational preflights stay ignored; they never renew a host.
            train.save(local / "preflight.json", forecast)
        cost = (read(local / "price.json") if (local / "price.json").is_file()
                else record_spend(plan, pack, split, role, records, root=root))
        evaluate.write_candidate(local / "price.json", cost)
        evaluate.write_candidate(public / "price.json", cost)
        if pending and client is None:
            credential = SerialTokenCredential(ScopedCliCredential(settings), settings.tenant_id, TOKEN_SCOPE)
            credential.get_token(TOKEN_SCOPE, tenant_id=settings.tenant_id)
            client = stack.enter_context(make_client(settings, timeout=120, max_retries=0, credential=credential))
        pacer = infer.QuotaPacer(identity["rate_limits"], local / "pacing.json") if pending and not managed_route else None

        def before():
            # Each pending dispatch is paced and then checks liveness again.
            runtime_check(reference, plan, pack, split, role, settings, root=root,
                          identity_reader=identity_reader, enable_check=enable_check, snapshot=snapshot)

        def dispatch(contract):
            if managed_route:
                from . import managed_transport
                return managed_transport.capture_once(client, contract)
            return infer._capture(client, contract)

        rows = []
        for record in records:
            def paced_before():
                if pacer is not None:
                    pacer.acquire({"messages": record["messages"], "options": cp["options"]})
                before()
            raw, path = validation_capture.sample_once(record, 0, cp, local,
                before_call=paced_before, call=dispatch)
            public_safe(raw, settings)
            target = public / "responses" / path.name
            evaluate.write_candidate(target, raw)
            raw_ref = {"path": target.relative_to(root).as_posix(), "sha256": hash_file(target),
                       "response_sha256": raw["response_sha256"]}
            rows.append(evaluate.score_response(record, raw["response"], raw_ref))
            print(json.dumps({"plan_id": plan["id"], "pack": pack, "split": split,
                              "role": role, "captured": len(rows), "n": len(records)}), flush=True)
        result = {"schema_version": 1, "task": "T83", "plan_sha256": plan["plan_sha256"],
            "pack": pack, "split": split, "role": role, "complete": True, "sample_index": 0,
            "workflow_claim": False, "identity_sha256": canonical_hash(identity),
            "capture_plan_reference": {"path": (public / "capture-plan.json").relative_to(root).as_posix(),
                                       "sha256": hash_file(public / "capture-plan.json")},
            "rows": rows, "rows_sha256": canonical_hash(rows), "summary": evaluate.summarize(rows),
            "price_reference": {"path": (public / "price.json").relative_to(root).as_posix(),
                                "sha256": hash_file(public / "price.json")},
            "price_key": cost["price_key"], "planning_estimate_usd": cost["planning_estimate_usd"],
            "cost_estimate_usd": usage_cost([r["response"] for r in rows], cost["rate"]),
            "cost_basis": ("Shared dedicated GPU hosting snapshot; no per-cell token cost or allocation; not an invoice"
                if managed_route else "Saved service tokens and dated rates, not an invoice; null when any usage is missing")}
        result["result_sha256"] = canonical_hash(result)
        public_safe(result, settings)
        evaluate.write_candidate(public / "result.json", result)
        return verify_saved(reference, result, root=root)


def verify_saved(reference, result, *, root=ROOT):
    """Verify a complete response archive without reopening a held-out dataset."""
    plan, _ = heldout.validate_plan_reference(reference, root=root)
    pack, split, role = (result.get(k) for k in ("pack", "split", "role"))
    _, public = locations(plan, pack, split, role, root=root)
    model = plan["packs"][pack]["models"][role]
    if (plan["phase"] != "pattern" or model["status"] != "ready"
            or result.get("schema_version") != 1 or result.get("task") != "T83"
            or result.get("plan_sha256") != plan["plan_sha256"] or result.get("complete") is not True
            or result.get("sample_index") != 0 or result.get("workflow_claim") is not False
            or result.get("identity_sha256") != canonical_hash(model["identity"])
            or result.get("rows_sha256") != canonical_hash(result.get("rows"))
            or result.get("result_sha256") != canonical_hash({k: v for k, v in result.items() if k != "result_sha256"})):
        raise ValueError("Saved result differs from its frozen first-answer cell")
    rows = result["rows"]
    cp = cell_plan(plan, reference, pack, split, role, rows)
    cp_ref = result.get("capture_plan_reference", {})
    if cp_ref.get("path") != (public / "capture-plan.json").relative_to(root).as_posix():
        raise ValueError("Saved capture plan is outside this cell")
    if archive_reference(root, cp_ref, cp_ref["path"]) != cp:
        raise ValueError("Saved capture plan bindings changed")
    expected_names = set()
    for row in rows:
        contract = expected_contract(row, cp)
        key = canonical_hash(contract)
        raw_ref = row.get("raw_reference") or {}
        expected_path = (public / "responses" / (key + ".json")).relative_to(root).as_posix()
        if raw_ref.get("path") != expected_path:
            raise ValueError("Raw answer is outside its exact plan/case/model contract")
        raw = archive_reference(root, raw_ref, expected_path)
        response = raw.get("response", {})
        if (raw.get("contract") != contract or response != row["response"]
                or raw.get("response_sha256") != canonical_hash(response)
                or raw_ref.get("response_sha256") != canonical_hash(response)
                or response.get("sample_index") != 0 or response.get("sample_id") != key
                or response.get("attempts") != 1 or response.get("sdk_max_retries") != 0):
            raise ValueError("Raw first answer or dispatch identity changed")
        expected_names.add(key + ".json")
    if {p.name for p in (public / "responses").glob("*.json")} != expected_names:
        raise ValueError("Unreported response exists in the capture cell")
    if result["summary"] != evaluate.summarize(rows):
        raise ValueError("Saved summary differs from its exact first answers")
    cost = archive_reference(root, result.get("price_reference", {}), (public / "price.json").relative_to(root).as_posix())
    if model.get("lifecycle", {}).get("kind") == "round3.managed":
        from . import managed_transport
        if cost != managed_transport.cost_snapshot(model, root=root):
            raise ValueError("Managed hosting snapshot differs from its immutable incarnation receipt")
    if (result.get("price_key") != cost["price_key"]
            or result.get("planning_estimate_usd") != cost["planning_estimate_usd"]
            or result.get("cost_estimate_usd") != usage_cost([r["response"] for r in rows], cost["rate"])):
        raise ValueError("Saved cost differs from the dated rate snapshot and raw token telemetry")
    return result


def report(reference, *, root=ROOT):
    """Produce side-by-side status and paired intervals from saved evidence only."""
    plan, _ = heldout.validate_plan_reference(reference, root=root)
    if plan["phase"] != "pattern":
        raise ValueError("This report supports pattern-only evidence")
    report = {"task": "T83", "plan_sha256": plan["plan_sha256"], "phase": "pattern",
        "workflow_claim": False, "statistics": plan["statistics"], "packs": {},
        "limitations": ["Pattern metrics only; no end-to-end workflow or workflow straight-through claim.",
            "Untuned gpt-oss-20b uses Managed Compute; tuned models use serverless. Serving routes differ and weight identity is not established.",
            "Historical round-1 references are unpaired; unavailable round-2 cells were not trained."]}
    for pack, cell in plan["packs"].items():
        report["packs"][pack] = {"controls": cell["controls"], "splits": {}}
        for split in plan["splits"]:
            cells, complete = {}, {}
            for role, model in cell["models"].items():
                local, public = locations(plan, pack, split, role, root=root)
                if model["status"] in {"historical", "unavailable", "not_run"}:
                    cells[role] = deepcopy(model)
                    continue
                if (public / "result.json").is_file():
                    value = verify_saved(reference, read(public / "result.json"), root=root)
                    complete[role] = value
                    cells[role] = {"status": "complete", "n": len(value["rows"]), "summary": value["summary"],
                        "result_reference": {"path": (public / "result.json").relative_to(root).as_posix(),
                                             "sha256": hash_file(public / "result.json")},
                        "cost_estimate_usd": value["cost_estimate_usd"]}
                else:
                    captured = {p.name for p in (local / "responses").glob("*.json")}
                    archived = {p.name for p in (public / "responses").glob("*.json")}
                    intents = {p.name for p in (local / "intents").glob("*.json")}
                    cells[role] = {"status": "partial" if captured or archived or intents else "missing",
                        "expected_n": heldout.SPLITS[split], "captured_n": len(captured | archived),
                        "archived_n": len(archived), "unresolved_dispatch_n": len(intents - captured - archived),
                        "note": "No complete paired claim until every predeclared first answer is preserved"}
            paired = {}
            if "base-managed" in complete:
                for role, value in complete.items():
                    if role != "base-managed":
                        paired[role] = heldout.compare_saved(reference, complete["base-managed"], value, root=root)
            report["packs"][pack]["splits"][split] = {"roles": cells, "paired_against_base": paired}
    report["report_sha256"] = canonical_hash(report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("capture", "report"))
    parser.add_argument("--plan", required=True)
    parser.add_argument("--plan-sha256", required=True)
    parser.add_argument("--pack", choices=evaluate.PACKS)
    parser.add_argument("--split", choices=heldout.SPLITS)
    parser.add_argument("--role", choices=heldout.ROLES)
    parser.add_argument("--env-file", default=".env")
    parser.add_argument("--output", help="Repository-relative JSON report destination, written once")
    args = parser.parse_args()
    reference = {"path": args.plan, "sha256": args.plan_sha256}
    try:
        if args.action == "capture":
            if not all((args.pack, args.split, args.role)):
                raise ValueError("Capture needs pack, split and role")
            settings = Settings.load(validation_capture.env_file_path(args.env_file, root=ROOT))
            value = capture(reference, args.pack, args.split, args.role, settings=settings)
            print(json.dumps({k: v for k, v in value.items() if k not in {"rows", "summary"}}), flush=True)
        else:
            if not args.output or not args.output.startswith("evidence/round3/heldout/") or not args.output.endswith(".json"):
                raise ValueError("Use a report JSON destination inside evidence/round3/heldout")
            value = report(reference)
            evaluate.write_candidate(heldout._path(ROOT, args.output), value)
            print(json.dumps({"report": args.output, "report_sha256": value["report_sha256"]}), flush=True)
    except Exception as error:
        # Never echo arbitrary service/environment strings into public job logs.
        print(json.dumps({"status": "failed", "operation": "heldout-" + args.action,
                          "error_type": type(error).__name__}), flush=True)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
