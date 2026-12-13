"""Offline Q38 planning and durable item guards for bounded Managed Compute.

No cloud calls, deployment creation or inference occur here. The separate
audited-loader entry point can load held-out records only after checking a
complete version2 freeze. It must not be invoked before review. The owner must
wire authoritative live lease, cleanup,
allowance and ledger receipts into these checks before enabling such work.
Metadata reads are limited to pack manifests and the sealed SHA-256 index.
Validation-only records supply pacing, prompt identities and abort-only probes.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
from time import monotonic

from jsonschema import Draft202012Validator
from fsi_ft.evaluate import canonical_hash, parse_json_object, percentile
from labs.round2 import evaluate, infer
from labs.round2.evaluation_budget import file_lock, _replace

SPLITS = ("test", "realistic", "sealed-v2")
MAX_LIFETIME = 7200
REQUEST_TIMEOUT = 120
MARGIN = 180
ASSET_PREFIX = "azureml://registries/azure-huggingface/models/openai--gpt-oss-20b/versions/"
TEMPLATE_PREFIX = "azureml://registries/azure-huggingface/deploymenttemplates/openai--gpt-oss-20b--128k-nvidia-a100/versions/"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value), "Expected a SHA-256 digest")
    return value


def finite(value, *, positive=False):
    require(type(value) in (int, float) and math.isfinite(value) and (value > 0 if positive else value >= 0),
            "Expected a finite nonnegative amount")
    return value


def instant(value):
    require(isinstance(value, str), "Expected a timezone-aware timestamp")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(parsed.tzinfo is not None, "Timestamp must include a timezone")
    return parsed.timestamp()


def seal(value, key):
    return {**value, key: canonical_hash(value)}


def check_seal(value, key):
    require(isinstance(value, dict) and value.get(key) == canonical_hash({k: v for k, v in value.items() if k != key}),
            "Immutable " + key + " binding changed")


def model_binding(receipt, identity):
    """Exact weights and runtime template, independent of deployment lifetime."""
    request = receipt.get("request", {})
    props = request.get("properties", {})
    asset, template = props.get("model"), props.get("deploymentTemplate")
    require(isinstance(asset, str) and re.fullmatch(re.escape(ASSET_PREFIX) + r"[A-Za-z0-9_.-]+", asset),
            "Managed plan requires the pinned untuned20B asset version")
    require(isinstance(template, str) and re.fullmatch(re.escape(TEMPLATE_PREFIX) + r"[A-Za-z0-9_.-]+", template),
            "Managed plan requires an exact versioned128k A100 template, never latest")
    require(identity.get("model") == {"name": "gpt-oss-20b", "version": asset.rsplit("/", 1)[1], "asset_id": asset}
            and identity.get("sku") == request.get("sku") == {"name": "GlobalManagedCompute", "capacity": 1}
            and type(identity.get("sku", {}).get("capacity")) is int
            and type(request.get("sku", {}).get("capacity")) is int
            and props.get("acceleratorType") == "A100_80GB" and props.get("versionUpgradeOption") == "NoAutoUpgrade",
            "Managed asset/version, accelerator, SKU or upgrade policy changed")
    arm_count = receipt.get("deployment", {}).get("properties", {}).get("acceleratorsPerInstance")
    count = receipt.get("accelerators_per_instance")
    require(type(arm_count) is int and type(count) is int and arm_count == count == 1,
            "Exact one-A100 cost scope requires one verified accelerator in ARM and the lifecycle receipt")
    return {"model": deepcopy(identity["model"]), "sku": deepcopy(identity["sku"]),
        "deployment_template": template, "template_sha256": canonical_hash(template),
        "accelerators_per_instance": 1,
        "accelerator_type": props["acceleratorType"], "version_upgrade_option": props["versionUpgradeOption"],
        **{k: digest(identity.get(k)) for k in ("account_sha256", "endpoint_sha256", "tenant_sha256")}}


def _metadata(pack, root):
    """Read manifests only, freezing the known dataset order without its items."""
    folder = root / "data/packs" / pack
    manifest_path = folder / "manifest.json"
    manifest = infer.read(manifest_path)
    require(manifest.get("pack") == pack, "Held-out manifest belongs to another pack")
    sources = {manifest_path.relative_to(root).as_posix(): hashlib.sha256(manifest_path.read_bytes()).hexdigest()}
    common = {}
    for relative, sha in manifest["sha256"].items():
        if relative.startswith(("../../schemas/", "../../prompts/")):
            path = (folder / relative).resolve()
            require(path.is_relative_to(root / "data"), "Prompt/schema metadata path escapes data directory")
            common[path.relative_to(root).as_posix()] = digest(sha)
    for tax in manifest.get("taxonomies", {}).values():
        path = (root / tax["file"]).resolve()
        require(path.is_relative_to(root / "data"), "Taxonomy metadata escapes data directory")
        common[path.relative_to(root).as_posix()] = digest(tax["sha256"])
    index_path = root / "data/packs/SEALED-V2.sha256"
    index_bytes = index_path.read_bytes()
    sources[index_path.relative_to(root).as_posix()] = hashlib.sha256(index_bytes).hexdigest()
    entries = {}
    for line in index_bytes.decode("utf-8").splitlines():
        sha, relative = line.split(maxsplit=1)
        require(relative not in entries, "Sealed hash index repeats a path")
        entries[relative] = digest(sha)
    sets = {}
    for split in SPLITS:
        hashes = dict(common)
        if split == "sealed-v2":
            names = [f"data/packs/{pack}/sealed-v2/{name}" for name in ("src.jsonl", "sealed.jsonl", "sealed.meta.jsonl")]
            hashes.update({name: entries[name] for name in names})
        else:
            require(manifest["counts"][split]["total"] == evaluate.SIZES[split], "Frozen held-out size changed")
            hashes.update({f"data/packs/{pack}/{name}": digest(manifest["sha256"][name])
                           for name in (split + ".jsonl", split + ".meta.jsonl")})
        sets[split] = {"n": evaluate.SIZES[split], "file_hashes": dict(sorted(hashes.items())),
                       "source_sha256": canonical_hash(hashes), "order": "original JSONL row order"}
    return sets, sources


def costing(spec, recipe_sha256):
    """Complete worst-case windows; calibration windows never disappear."""
    require(set(spec) == {"schema_version", "task", "owner_task", "lifetime_seconds", "capture_slots_per_pack",
                         "probe_ordinals", "price", "allowance", "prior_hosting", "calibration_controls"}
            and type(spec.get("schema_version")) is int and spec["schema_version"] == 1
            and spec.get("task") == spec.get("owner_task") == "T78"
            and set(spec.get("capture_slots_per_pack", {})) == evaluate.PACKS, "Invalid complete Managed slot specification")
    lifetime = spec.get("lifetime_seconds")
    require(type(lifetime) is int and 0 < lifetime <= MAX_LIFETIME, "Original slot lifetime must not exceed7200 seconds")
    require(all(type(n) is int and 1 <= n <= 8 for n in spec["capture_slots_per_pack"].values()),
            "Declare one to eight bounded continuation slots per pack")
    rate = finite(spec["price"].get("hosting_per_hour"), positive=True)
    require(isinstance(spec["price"].get("source"), str) and spec["price"]["source"]
            and isinstance(spec["price"].get("as_of"), str) and spec["price"]["as_of"], "Window price needs a dated source")
    windows = 4 + sum(spec["capture_slots_per_pack"].values())
    # O19 removes operation approval thresholds; retain finite cost arithmetic.
    per_window = finite(lifetime / 3600 * rate, positive=True)
    maximum = finite(windows * per_window, positive=True)
    return {"recipe_sha256": digest(recipe_sha256), "calibration_windows": 4,
        "capture_windows": windows - 4, "total_windows": windows, "lifetime_seconds": lifetime,
        "instances_per_window": 1, "accelerators_per_instance": 1,
        "rate": deepcopy(spec["price"]), "per_window_max_usd": per_window, "maximum_usd": maximum}


def funding_context(allowance, *, sources, recipe_sha256):
    """Reconcile the amendment against the predecessor's pinned forecast.

    Managed Compute is a component of hosting, not another category to add.
    Prior commitments cover the rest of this project outside the T78 reserve.
    A lower or unrelated forecast cannot silently replace that baseline.
    """
    previous_ref, forecast_ref = allowance.get("previous_allowance"), allowance.get("forecast")
    previous, forecast = sources.read(previous_ref), sources.read(forecast_ref)
    require(previous.get("task") == forecast.get("task") == "T78"
            and previous.get("recipe_sha256") == recipe_sha256
            and forecast.get("sources_sha256", {}).get("evidence/round2/recipe.json") == recipe_sha256,
            "Prior allowance and forecast must bind the same frozen T78 recipe")
    require(forecast_ref == {"path": previous.get("forecast_path"), "sha256": previous.get("forecast_sha256")},
            "Prior allowance must name this exact forecast source")
    categories = ("training_usd", "inference_usd", "hosting_usd")
    old = {key: finite(previous.get(key)) for key in categories}
    new = {key: finite(allowance.get(key)) for key in categories}
    old_total, new_total = sum(old.values()), sum(new.values())
    require(math.isclose(finite(previous.get("total_reserve_usd")), old_total, rel_tol=0, abs_tol=1e-8)
            and math.isclose(finite(allowance.get("total_reserve_usd")), new_total, rel_tol=0, abs_tol=1e-8),
            "Allowance category amounts must sum to their complete task reserves")
    commitments = allowance.get("prior_project_commitments_usd")
    require(isinstance(commitments, dict) and commitments
            and all(isinstance(name, str) and name.strip() for name in commitments),
            "Name every conservative prior project commitment outside the T78 reserve")
    prior_total = sum(finite(value) for value in commitments.values())
    recommendation = forecast.get("recommendation", {})
    baseline = finite(recommendation.get("admission_project_envelope_usd"), positive=True)
    require(math.isclose(finite(recommendation.get("proposed_total_task_reserve_usd")), old_total,
                         rel_tol=0, abs_tol=1e-8)
            and math.isclose(prior_total + old_total, baseline, rel_tol=0, abs_tol=1e-8),
            "Named prior commitments must preserve the predecessor's conservative project envelope")
    envelope = finite(allowance.get("project_envelope_usd"), positive=True)
    require(math.isclose(envelope, prior_total + new_total, rel_tol=0, abs_tol=1e-8),
            "Project envelope must equal prior commitments plus every amended task category")
    # O18's USD 3,000 soft cap remains the recorded project accounting envelope.
    # This envelope check is separate from the operation approval limits removed by O19.
    require(envelope <= 3000, "Reconciled project envelope exceeds the current O18 limit")
    return {"previous_allowance": deepcopy(previous_ref), "forecast": deepcopy(forecast_ref),
        "prior_project_commitments_usd": deepcopy(commitments), "prior_project_total_usd": prior_total,
        "previous_task_reserve_usd": old_total, "previous_project_envelope_usd": baseline,
        "categories_usd": new, "total_reserve_usd": new_total, "project_envelope_usd": envelope}


def build_plan(spec, calibrations, *, sources, recipe_sha256, selection_sha256):
    """Called by freeze_eval v2 after every calibration is independently scored."""
    require(set(calibrations) == evaluate.PACKS, "One complete calibration per pack is required")
    price = costing(spec, recipe_sha256)
    require(set(spec.get("calibration_controls", {})) == evaluate.PACKS,
            "Every calibration incarnation needs its immutable ownership and accounting controls")
    allowance, prior = sources.read(spec["allowance"]), sources.read(spec["prior_hosting"])
    require(allowance.get("task") == "T78" and allowance.get("recipe_sha256") == recipe_sha256
            and allowance.get("managed_compute_costing_sha256") == canonical_hash(price),
            "A recorded allowance amendment must bind the exact Managed window costing")
    require(prior.get("recipe_sha256") == recipe_sha256 and isinstance(prior.get("candidates"), dict),
            "Prior hosting commitment snapshot is missing or belongs to another recipe")
    prior_usd = sum(finite(v) for v in prior["candidates"].values())
    managed_usd = finite(allowance.get("managed_compute_usd"))
    require(managed_usd >= price["maximum_usd"]
            and finite(allowance.get("hosting_usd")) >= prior_usd + managed_usd,
            "Declared windows and existing hosting do not fit the recorded allowance")
    funding = funding_context(allowance, sources=sources, recipe_sha256=recipe_sha256)
    probe = spec.get("probe_ordinals")
    require(isinstance(probe, list) and len(probe) == len(set(probe)) == 20
            and all(type(i) is int and 0 <= i < 200 for i in probe), "Declare exactly20 unique validation probe ordinals")
    result = {"schema_version": 1, "task": "T78", "owner_task": "T78", "status": "slots_declared_not_admitted",
        "recipe_sha256": recipe_sha256, "selection_sha256": digest(selection_sha256),
        "costing": price, "costing_sha256": canonical_hash(price), "allowance": deepcopy(spec["allowance"]),
        "funding": funding,
        "prior_hosting": deepcopy(spec["prior_hosting"]), "prior_hosting_max_usd": prior_usd,
        "packs": {}, "metadata_files_sha256": {}, "heldout_items_read": 0, "cloud_calls": 0,
        "continuation": "Original item order only; any response, intent or uncertain reservation forbids migration",
        "probe_policy": "20 fixed validation rows; one first attempt each; abort-only validity checks; no gold scoring or recalibration",
        "sensitivity_min_n": 30, "dispatch_timeout_seconds": REQUEST_TIMEOUT, "dispatch_margin_seconds": MARGIN}
    common = None
    for pack in sorted(evaluate.PACKS):
        c = calibrations[pack]
        binding = model_binding(c["receipt"], c["identity"])
        controls = sources.read(spec["calibration_controls"][pack])
        expires = instant(c["receipt"]["delete_by"])
        accepted = instant(c["receipt"]["accepted_at"])
        require(finite(c["receipt"].get("lifetime_seconds"), positive=True) == spec["lifetime_seconds"]
                and expires - instant(c["receipt"]["created_at"]) == spec["lifetime_seconds"],
                "Calibration's original lifetime must exactly match its costed window")
        require(c["receipt"].get("owner_task") == "T78" and controls.get("owner_task") == "T78"
                and controls.get("pack") == pack and controls.get("incarnation_sha256") == canonical_hash(c["identity"])
                and controls.get("delete_by") == c["receipt"]["delete_by"]
                and finite(controls.get("reserved_hosting_usd")) >= price["per_window_max_usd"],
                "Calibration lacks exact T78 ownership, original deadline or its window reservation")
        for name in ("lease", "cleanup"):
            proof = controls.get(name, {})
            require(proof.get("owner_task") == "T78" and proof.get("status") == "active"
                    and proof.get("incarnation_sha256") == canonical_hash(c["identity"])
                    and 0 <= accepted - instant(proof["checked_at"]) <= 180
                    and instant(proof["expires_at"]) >= expires, "Calibration lacks recorded " + name + " coverage")
        require(isinstance(controls["lease"].get("resource"), str) and controls["lease"]["resource"],
                "Calibration needs a named GPU lease")
        digest(controls.get("resource_entry_sha256")); digest(controls.get("spend_entry_sha256"))
        if common is None:
            common = binding
        require(common == binding, "Managed calibration changed asset, template, accelerator, SKU or mapped environment across packs")
        records = c["records"]
        require(len(records) == 200 and all(r["split"] == "val" and r["pack"] == pack for r in records),
                "Calibration and health-probe planning are validation only")
        prompts = {}
        for record in records:
            sha = canonical_hash(record["messages"][0])
            require(prompts.setdefault(record["subtask"], sha) == sha, "A subtask changed its frozen system prompt")
        archive = sources.read(c["response_archive"])
        latency = [e["response"].get("latency_seconds") for e in archive["envelopes"]]
        require(len(latency) == 400 and all(type(x) in (int, float) and math.isfinite(x) and x > 0 for x in latency),
                "All400 measured calibration latencies are required for pacing")
        spacing = max(1., percentile(latency, 95))
        sets, metadata = _metadata(pack, sources.root)
        result["metadata_files_sha256"].update(metadata)
        order = [{"split": split, "row_ordinal": i} for split in SPLITS for i in range(evaluate.SIZES[split])]
        slots = [{"slot_id": f"{pack}-{i:02}", "pack": pack, "ordinal": i, "sets": list(SPLITS),
            "item_order_sha256": canonical_hash(order), "template_sha256": binding["template_sha256"],
            "lifetime_seconds": spec["lifetime_seconds"], "maximum_hosting_usd": price["per_window_max_usd"]}
            for i in range(1, spec["capture_slots_per_pack"][pack] + 1)]
        result["packs"][pack] = {"calibration": {"identity": deepcopy(c["identity"]),
            "identity_sha256": canonical_hash(c["identity"]), "deployment_receipt": deepcopy(c["deployment_receipt"]),
            "controls": deepcopy(spec["calibration_controls"][pack]),
            "capture": deepcopy(c["capture"]), "response_archive": deepcopy(c["response_archive"]),
            "records_sha256": canonical_hash(records), "validation_source_sha256": records[0]["source_sha256"]},
            "request_options": deepcopy(c["request_options"]), "prompt_sha256": prompts,
            "gate": deepcopy(c["gate"]), "heldout": sets, "item_order": order, "slots": slots,
            "probe_ordinals": list(probe), "probe_record_ids": [records[i]["id"] for i in probe],
            "probe_records_sha256": canonical_hash([records[i] for i in probe]),
            "pacing": {"minimum_dispatch_interval_seconds": spacing, "max_parallel_requests": 1,
                "basis": "Measured calibration request p95 latency, with a one-second minimum; fixed before held-out capture",
                "calibration_request_n": 400}}
    result["model_binding"] = common
    return seal(result, "plan_sha256")


def load_probe_records(plan, pack, *, root):
    check_seal(plan, "plan_sha256")
    records = evaluate.load_records(pack, "val", "round2", root=Path(root))
    p = plan["packs"][pack]
    require(canonical_hash(records) == p["calibration"]["records_sha256"], "Validation probe records changed after calibration")
    selected = [records[i] for i in p["probe_ordinals"]]
    require(canonical_hash(selected) == p["probe_records_sha256"], "Fixed validation probe changed")
    return selected


def slot_spec(plan, pack, ordinal):
    check_seal(plan, "plan_sha256")
    require(pack in plan["packs"] and type(ordinal) is int and 1 <= ordinal <= len(plan["packs"][pack]["slots"]),
            "Slot was not declared before held-out evaluation")
    return plan["packs"][pack]["slots"][ordinal - 1]


def validate_slot(plan, pack, ordinal, receipt, identity, *, lease, cleanup, reservation, ledgers, now=None):
    """Validate owner-supplied live proofs. This neither creates nor admits work alone."""
    now = datetime.now(timezone.utc).timestamp() if now is None else now
    finite(now, positive=True)
    slot = slot_spec(plan, pack, ordinal)
    require(model_binding(receipt, identity) == plan["model_binding"], "Capture slot changed its frozen model or serving template")
    require(receipt.get("owner_task") == "T78" and receipt.get("status") == "ready"
            and receipt.get("name") == identity["deployment"] and receipt.get("account_sha256") == identity["account_sha256"],
            "Capture slot lacks exact ready T78 ownership")
    created, requested, accepted, expires = [instant(receipt[k]) for k in ("created_at", "create_requested_at", "accepted_at", "delete_by")]
    require(receipt.get("lifetime_seconds") == slot["lifetime_seconds"] and expires - created == slot["lifetime_seconds"]
            and created <= requested <= accepted <= now < expires and expires - now > REQUEST_TIMEOUT + MARGIN,
            "Original slot lifetime is expired, renewed or too short for a request")
    arm = receipt.get("deployment", {})
    props = receipt["request"]["properties"]
    actual_created = arm.get("systemData", {}).get("createdAt")
    require(arm.get("name") == identity["deployment"] and arm.get("sku") == identity["sku"]
            and arm.get("properties", {}).get("provisioningState") == "Succeeded"
            and all(arm["properties"].get(k) == v for k, v in props.items())
            and requested <= instant(actual_created) < expires and identity.get("created_at") == receipt["created_at"],
            "Live ARM resource differs from the exact requested incarnation")
    lifecycle = {k: receipt[k] for k in ("create_requested_at", "accepted_at", "delete_by")}
    lifecycle.update(request_sha256=canonical_hash(receipt["request"]), deployment_created_at=actual_created)
    require(identity.get("managed_compute") == lifecycle, "Capture incarnation differs from its original lifecycle")
    incarnation = canonical_hash(identity)
    for proof, name in ((lease, "lease"), (cleanup, "cleanup guard")):
        require(proof.get("owner_task") == "T78" and proof.get("slot_id") == slot["slot_id"]
                and proof.get("plan_sha256") == plan["plan_sha256"] and proof.get("incarnation_sha256") == incarnation
                and proof.get("status") == "active" and 0 <= now - instant(proof["checked_at"]) <= 180
                and instant(proof["expires_at"]) >= expires, "Missing, stale or insufficient " + name + " coverage")
    require(isinstance(lease.get("resource"), str) and lease["resource"], "A named exclusive GPU lease is required")
    require(reservation.get("owner_task") == "T78" and reservation.get("slot_id") == slot["slot_id"]
            and reservation.get("plan_sha256") == plan["plan_sha256"] and reservation.get("status") == "reserved"
            and finite(reservation.get("maximum_usd")) >= slot["maximum_hosting_usd"]
            and reservation.get("costing_sha256") == plan["costing_sha256"], "Slot has no matching per-incarnation hosting reservation")
    require(ledgers.get("slot_id") == slot["slot_id"] and ledgers.get("owner_task") == "T78",
            "Resource and spend ledger receipts must name the exact slot owner")
    digest(ledgers.get("resource_entry_sha256")); digest(ledgers.get("spend_entry_sha256"))
    return seal({"plan_sha256": plan["plan_sha256"], "pack": pack, "slot": slot,
        "identity": deepcopy(identity), "incarnation_sha256": incarnation, "created_at": receipt["created_at"],
        "delete_by": receipt["delete_by"], "checked_at_epoch": now, "lease": deepcopy(lease), "cleanup": deepcopy(cleanup),
        "reservation": deepcopy(reservation), "ledgers": deepcopy(ledgers), "status": "ready_for_probe"}, "admission_sha256")


def verify_probe(plan, admission, archive, records):
    """Validate saved probe envelopes; output validity can only abort a slot."""
    check_seal(plan, "plan_sha256"); check_seal(admission, "admission_sha256")
    pack = admission["pack"]
    p, identity = plan["packs"][pack], admission["identity"]
    require(admission["plan_sha256"] == plan["plan_sha256"] and canonical_hash(records) == p["probe_records_sha256"],
            "Probe is not the exact predeclared validation-only set")
    require(archive.get("plan_sha256") == plan["plan_sha256"] and archive.get("slot_id") == admission["slot"]["slot_id"]
            and archive.get("split") == "val" and archive.get("gate_sha256") == p["gate"]["sha256"]
            and archive.get("request_options") == p["request_options"], "Probe cannot change the frozen gate or request settings")
    envelopes = archive.get("envelopes", [])
    require(len(envelopes) == 20 and len({e.get("request_sha256") for e in envelopes}) == 20, "Probe must retain all20 first attempts")
    indexed = {e["request_sha256"]: e for e in envelopes}
    invalid = 0
    for record in records:
        require(record["split"] == "val", "Health probe must never open held-out data")
        request = infer.request_contract(record, identity, p["request_options"], 0)
        sha = canonical_hash(request)
        require(sha in indexed, "Probe request differs from the predeclared validation item or slot")
        e = indexed[sha]
        response = e.get("response", {})
        require(e.get("contract") == request and e.get("response_sha256") == canonical_hash(response)
                and type(response.get("attempts")) is int and response["attempts"] == 1
                and type(response.get("sdk_max_retries")) is int and response["sdk_max_retries"] == 0
                and isinstance(response.get("output"), str)
                and instant(identity["managed_compute"]["accepted_at"]) <= instant(e["captured_at"]) < instant(admission["delete_by"]),
                "Probe response or original-incarnation lifetime changed")
        parsed = parse_json_object(response["output"])
        invalid += int(response.get("error") is not None or parsed is None
                       or bool(list(Draft202012Validator(record["schema"]).iter_errors(parsed))))
    return seal({"plan_sha256": plan["plan_sha256"], "slot_id": admission["slot"]["slot_id"],
        "incarnation_sha256": admission["incarnation_sha256"], "archive_sha256": canonical_hash(archive),
        "n": 20, "invalid_n": invalid, "status": "passed" if invalid == 0 else "aborted",
        "gate_sha256": p["gate"]["sha256"], "settings_changed": False, "gold_labels_used": False,
        "cost_disposition": "All probe attempts, including failures, remain charged to this incarnation"}, "probe_sha256")


def bind_ordered_records(root, freeze_path, pack):
    """Runtime evaluation-code entry point; never accepts caller-supplied rows.

    This is the sole writer of the ordered record binding. It verifies the
    complete version2 freeze and metadata before invoking the authoritative
    loader in original split/row order. Only hashes and identifiers are saved.
    Tests replace the loader with invented records; no workshop held-out calls
    have been made by implementing this function.
    """
    from labs.round2 import freeze_eval
    root = Path(root).resolve()
    frozen = freeze_eval.check(str(freeze_path), root=root)
    require(frozen.get("schema_version") == 2 and "managed_slots" in frozen,
            "Ordered binding requires a complete reviewed version2 freeze")
    plan = frozen["managed_slots"]["plan"]
    check_seal(plan, "plan_sha256")
    require(pack in plan["packs"], "Pack is absent from the frozen slot plan")
    p = plan["packs"][pack]
    sets, metadata = _metadata(pack, root)
    require(sets == p["heldout"] and all(plan["metadata_files_sha256"].get(k) == v for k, v in metadata.items()),
            "Dataset metadata changed after the slot plan was frozen")
    freeze_file = freeze_eval.Sources(root).path(str(freeze_path))
    freeze_bytes = freeze_file.read_bytes()
    require(infer.read(freeze_file) == frozen, "Freeze changed before held-out loading")
    order, ids = [], set()
    for split in SPLITS:
        records = evaluate.load_records(pack, split, root=root)
        require(len(records) == evaluate.SIZES[split], "Audited loader returned incomplete held-out coverage")
        for row_ordinal, record in enumerate(records):
            require(record.get("pack") == pack and record.get("split") == split and record.get("variant") is None
                    and record.get("source_sha256") == p["heldout"][split]["source_sha256"]
                    and record.get("id") not in ids
                    and canonical_hash(record["messages"][0]) == p["prompt_sha256"].get(record.get("subtask")),
                    "Audited held-out record changed source, prompt, split or unique identity")
            ids.add(record["id"])
            order.append({"item_ordinal": len(order), "split": split, "row_ordinal": row_ordinal,
                "record_id": record["id"], "record_sha256": canonical_hash(record)})
    require([{k: row[k] for k in ("split", "row_ordinal")} for row in order] == p["item_order"],
            "Audited loader changed the predeclared item order")
    require(freeze_file.read_bytes() == freeze_bytes, "Freeze changed during held-out loading")
    binding = seal({"schema_version": 1, "plan_sha256": plan["plan_sha256"], "pack": pack,
        "freeze_sha256": frozen["freeze_sha256"], "freeze_file": {"path": str(freeze_path),
            "sha256": hashlib.sha256(freeze_bytes).hexdigest()},
        "loader_sha256": infer.source_hash(Path(evaluate.__file__)), "records": order}, "binding_sha256")
    directory = root / "outputs/round2/managed-items" / plan["plan_sha256"] / pack
    path, seal_path = directory / "order-binding.json", directory / "order-binding-seal.json"
    receipt = {"plan_sha256": plan["plan_sha256"], "pack": pack, "binding_sha256": binding["binding_sha256"]}
    with file_lock(directory / "journal.lock"):
        if seal_path.exists():
            require(infer.read(seal_path) == receipt, "Original ordered binding cannot be replaced")
        else:
            require(not path.exists(), "Ordered binding lost its original seal")
            infer.write_once(seal_path, receipt)
        if path.exists():
            require(infer.read(path) == binding, "Ordered record binding changed")
        else:
            infer.write_once(path, binding)
    return binding


class ItemJournal:
    """One journal across every slot: reserve both samples before either call.

    A process loss leaves durable intents. A captured error or empty answer is
    still a response. A half-pair can only finish in its original incarnation;
    it cannot migrate. This helper makes no inference call or dataset read.
    """
    def __init__(self, root, plan, pack):
        check_seal(plan, "plan_sha256")
        require(pack in plan["packs"], "Unknown planned pack")
        self.plan, self.pack = plan, pack
        self.directory = Path(root).resolve() / "outputs/round2/managed-items" / plan["plan_sha256"] / pack
        self.path = self.directory / "journal.json"
        self.lock = self.directory / "journal.lock"
        self.initialized = self.directory / "initialized.json"
        self.root = Path(root).resolve()

    def _initialization(self):
        return {"plan_sha256": self.plan["plan_sha256"], "pack": self.pack, "purpose": "global pair journal initialized before dispatch"}

    def _read(self):
        if self.path.exists():
            require(self.initialized.exists() and infer.read(self.initialized) == self._initialization(),
                    "Global item journal lost its original initialization receipt")
            value = infer.read(self.path)
        else:
            require(not self.initialized.exists() and not any((self.directory / "responses").glob("*.json")),
                    "Missing global item history requires reconciliation; never reset it")
            value = {"plan_sha256": self.plan["plan_sha256"], "pack": self.pack, "slots": [], "items": {}}
        require(value.get("plan_sha256") == self.plan["plan_sha256"] and value.get("pack") == self.pack
                and isinstance(value.get("items"), dict) and isinstance(value.get("slots"), list), "Global item journal changed")
        return value

    def _write(self, state):
        if not self.initialized.exists():
            require(not self.path.exists(), "Cannot manufacture a replacement initialization receipt")
            infer.write_once(self.initialized, self._initialization())
        _replace(self.path, state)

    def _ordered(self):
        from labs.round2 import freeze_eval
        path, seal_path = self.directory / "order-binding.json", self.directory / "order-binding-seal.json"
        require(path.is_file() and seal_path.is_file(), "Missing audited ordered-record binding; dispatch is disabled")
        value, receipt = infer.read(path), infer.read(seal_path)
        check_seal(value, "binding_sha256")
        require(receipt == {"plan_sha256": self.plan["plan_sha256"], "pack": self.pack,
                           "binding_sha256": value["binding_sha256"]}
                and value.get("plan_sha256") == self.plan["plan_sha256"] and value.get("pack") == self.pack
                and value.get("loader_sha256") == infer.source_hash(Path(evaluate.__file__)),
                "Ordered binding identity, loader or original seal changed")
        freeze_file = freeze_eval.Sources(self.root).path(value["freeze_file"]["path"])
        require(hashlib.sha256(freeze_file.read_bytes()).hexdigest() == value["freeze_file"]["sha256"],
                "Ordered binding's freeze evidence changed")
        order = self.plan["packs"][self.pack]["item_order"]
        require(len(value["records"]) == len(order)
                and len({r["record_id"] for r in value["records"]}) == len(order)
                and all(r.get("item_ordinal") == i and {k: r.get(k) for k in ("split", "row_ordinal")} == item
                        for i, (r, item) in enumerate(zip(value["records"], order, strict=True))),
                "Ordered binding is incomplete or reordered")
        return value

    def activate(self, admission, probe):
        check_seal(admission, "admission_sha256"); check_seal(probe, "probe_sha256")
        slot = admission["slot"]
        require(admission["plan_sha256"] == self.plan["plan_sha256"] and admission["pack"] == self.pack
                and slot == slot_spec(self.plan, self.pack, slot["ordinal"])
                and probe.get("plan_sha256") == self.plan["plan_sha256"] and probe.get("slot_id") == slot["slot_id"]
                and probe.get("incarnation_sha256") == admission["incarnation_sha256"]
                and probe.get("status") == "passed" and probe.get("gate_sha256") == self.plan["packs"][self.pack]["gate"]["sha256"],
                "Only the exact slot with a passing abort-only probe can activate")
        with file_lock(self.lock):
            state = self._read()
            old = next((s for s in state["slots"] if s["slot_id"] == slot["slot_id"]), None)
            binding = {"slot_id": slot["slot_id"], "ordinal": slot["ordinal"],
                "incarnation_sha256": admission["incarnation_sha256"], "delete_by": admission["delete_by"],
                "created_at": admission["created_at"], "probe_sha256": probe["probe_sha256"]}
            if old:
                require(old == binding, "An existing slot incarnation or original deadline cannot be replaced")
                return
            require(slot["ordinal"] == len(state["slots"]) + 1, "Continuation slots must activate in their original ordinal order")
            require(all(v.get("status") == "answered" for v in state["items"].values()),
                    "An item with a response, pending intent or uncertain reservation cannot migrate")
            state["slots"].append(binding)
            self._write(state)

    def next_ordinal(self):
        with file_lock(self.lock):
            state = self._read()
            binding = self._ordered()
            require(state.get("order_binding_sha256", binding["binding_sha256"]) == binding["binding_sha256"],
                    "Global journal's original ordered binding changed")
            for i in range(len(self.plan["packs"][self.pack]["item_order"])):
                item = state["items"].get(str(i))
                if item is None:
                    return i
                require(item.get("status") == "answered", "Pending global item must be reconciled in its original incarnation")
            return None

    def reserve_pair(self, admission, item_ordinal, record, *, now=None):
        check_seal(admission, "admission_sha256")
        started, live_clock = monotonic(), now is None
        now = datetime.now(timezone.utc).timestamp() if now is None else now
        finite(now, positive=True)
        p = self.plan["packs"][self.pack]
        require(admission["plan_sha256"] == self.plan["plan_sha256"] and admission["pack"] == self.pack,
                "Dispatch admission belongs to another plan or pack")
        def check_headroom(at):
            require(0 <= at - admission["checked_at_epoch"] <= 180
                    and instant(admission["delete_by"]) - at > 2 * (REQUEST_TIMEOUT + p["pacing"]["minimum_dispatch_interval_seconds"]) + MARGIN,
                    "Slot admission is stale, expired or lacks time for the complete pair")
        check_headroom(now)
        require(type(item_ordinal) is int and 0 <= item_ordinal < len(p["item_order"]), "Invalid frozen item ordinal")
        item = p["item_order"][item_ordinal]
        require(record.get("pack") == self.pack and record.get("split") == item["split"]
                and record.get("source_sha256") == p["heldout"][item["split"]]["source_sha256"]
                and canonical_hash(record["messages"][0]) == p["prompt_sha256"].get(record.get("subtask")),
                "Dispatch changed pack, frozen source or prompt identity")
        requests = [infer.request_contract(record, admission["identity"], p["request_options"], i) for i in (0, 1)]
        with file_lock(self.lock):
            state = self._read()
            binding = self._ordered()
            wanted = binding["records"][item_ordinal]
            require(wanted["record_id"] == record.get("id") and wanted["record_sha256"] == canonical_hash(record),
                    "Record does not match its audited original row ordinal")
            require(state.get("order_binding_sha256", binding["binding_sha256"]) == binding["binding_sha256"],
                    "Global journal's original ordered binding changed")
            require(state["slots"] and state["slots"][-1]["slot_id"] == admission["slot"]["slot_id"]
                    and state["slots"][-1]["incarnation_sha256"] == admission["incarnation_sha256"], "Dispatch requires the exact active probed slot")
            require(str(item_ordinal) not in state["items"], "An answered or intended item can never be dispatched again")
            require(all(state["items"].get(str(i), {}).get("status") == "answered" for i in range(item_ordinal)),
                    "Cannot reorder or skip the original item sequence")
            require(not any(v.get("record_id") == record["id"] for v in state["items"].values()), "An item identity cannot appear twice")
            value = {"record_id": record["id"], "item_ordinal": item_ordinal, "split": item["split"],
                "row_ordinal": item["row_ordinal"], "slot_id": admission["slot"]["slot_id"],
                "incarnation_sha256": admission["incarnation_sha256"], "status": "pair_pending",
                "samples": [{"request": req, "request_sha256": canonical_hash(req), "status": "intent_before_dispatch"} for req in requests]}
            state["items"][str(item_ordinal)] = value
            state["order_binding_sha256"] = binding["binding_sha256"]
            # Lock acquisition and binding reads may consume the remaining
            # response/cleanup window. Recheck immediately before durable
            # intent; monotonic elapsed time also covers a backward wall jump.
            refreshed = now + max(0., monotonic() - started)
            if live_clock:
                refreshed = max(refreshed, datetime.now(timezone.utc).timestamp())
            check_headroom(refreshed)
            self._write(state)
            return deepcopy(value)

    def record_response(self, item_ordinal, sample_index, envelope):
        require(type(sample_index) is int and sample_index in (0, 1), "Only the two independent samples are allowed")
        with file_lock(self.lock):
            state = self._read()
            item = state["items"].get(str(item_ordinal))
            require(item is not None, "Response has no original global dispatch intent")
            sample = item["samples"][sample_index]
            response = envelope.get("response", {})
            require(envelope.get("contract") == sample["request"] and envelope.get("request_sha256") == sample["request_sha256"]
                    and envelope.get("response_sha256") == canonical_hash(response)
                    and isinstance(response.get("output"), str)
                    and type(response.get("attempts")) is int and response["attempts"] == 1
                    and type(response.get("sdk_max_retries")) is int and response["sdk_max_retries"] == 0,
                    "Response does not belong to its original first-attempt dispatch")
            slot = next(s for s in state["slots"] if s["slot_id"] == item["slot_id"])
            require(instant(slot["created_at"]) <= instant(envelope["captured_at"]) < instant(slot["delete_by"]),
                    "Response falls outside the original incarnation lifetime")
            path = self.directory / "responses" / (sample["request_sha256"] + ".json")
            if path.exists():
                require(infer.read(path) == envelope, "A saved response cannot be replaced")
            else:
                infer.write_once(path, envelope)
            sample.update(status="response_saved", envelope_sha256=canonical_hash(envelope))
            item["status"] = "answered" if all(s["status"] == "response_saved" for s in item["samples"]) else "partial_pair"
            self._write(state)
            return deepcopy(item)
