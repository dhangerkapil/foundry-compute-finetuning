"""Read-only Managed Compute transport and separate GPU lifetime accounting.

This adapter creates no deployment and opens no dataset. A separate durable
owner must create the exact host, hold its OS lock, refresh its lifecycle receipt
and delete it. Held-out capture must journal intent before calling capture_once.
The resource OpenAI v1 route and A100 rate are reused from the corrected baseline:
https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed
See evidence/lab00/research.md for the measured route and lineage limitations.
"""
from __future__ import annotations

from contextlib import contextmanager
from copy import deepcopy
from datetime import UTC, datetime
import errno
import hashlib
import json
import math
from pathlib import Path
import re

from fsi_ft.clients import TOKEN_SCOPE, make_client
from fsi_ft.evaluate import canonical_hash
from labs.lab00 import managed_base as managed
from labs.lab00.evaluate_managed import RATE_SOURCE
from labs.lab01.evaluate import SerialTokenCredential
from labs.lab04.run_cloud import resource_lock
from labs.round2 import infer
from labs.round2.scoped_host import ScopedCliCredential, ScopedManagedArm
from labs.round3.recovery_guard import locking

ROOT = Path(__file__).resolve().parents[2]
KIND = "round3.managed"
FRESHNESS_SECONDS = 180
REQUEST_HEADROOM_SECONDS = 180
RATE_DATE = "2026-12-10"
INCARNATION_FIELDS = ("name", "api_version", "account_sha256", "created_at",
    "create_requested_at", "accepted_at", "delete_by", "request", "model_asset_version",
    "max_accelerators", "accelerators_per_instance")


def execution_owner(value):
    """Keep the T83 experiment identity while binding its hosting owner."""
    owner = value.get("execution_owner", "T83")
    if owner not in {"T83", "T107"}:
        raise ValueError("Managed execution owner must be T83 or T107")
    return owner


def instant(value):
    if not isinstance(value, str):
        raise ValueError("Managed timestamps require timezone-aware strings")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.utcoffset() is None:
        raise ValueError("Managed timestamps require explicit timezones")
    return parsed


def path_in(root, relative, prefix):
    if not isinstance(relative, str) or not relative.startswith(prefix) or "\\" in relative:
        raise ValueError("Managed lifecycle path is outside its declared owner namespace")
    path = (Path(root) / relative).resolve()
    if not path.is_relative_to(Path(root).resolve()) or path.relative_to(Path(root).resolve()).as_posix() != relative:
        raise ValueError("Managed lifecycle path leaves the repository")
    return path


def load_reference(root, reference):
    if not isinstance(reference, dict) or set(reference) != {"path", "sha256"}:
        raise ValueError("Managed lifecycle needs an exact immutable receipt reference")
    raw = path_in(root, reference["path"], "evidence/round3/managed/").read_bytes()
    if hashlib.sha256(raw).hexdigest() != reference["sha256"]:
        raise ValueError("Managed lifecycle receipt bytes changed")
    return json.loads(raw)


def receipt_binding(receipt):
    execution_owner(receipt)
    if any(key not in receipt for key in INCARNATION_FIELDS):
        raise ValueError("Managed lifecycle receipt omitted an incarnation field")
    created = receipt.get("deployment", {}).get("systemData", {}).get("createdAt")
    if not created:
        raise ValueError("Managed receipt omitted service creation identity")
    return {**{key: deepcopy(receipt[key]) for key in INCARNATION_FIELDS},
        **({"execution_owner": receipt["execution_owner"]} if "execution_owner" in receipt else {}),
        **({"t83_intent_reference": deepcopy(receipt["t83_intent_reference"])} if "t83_intent_reference" in receipt else {}),
        "service_created_at": created,
        "deployment_template": receipt["deployment"].get("properties", {}).get("deploymentTemplate")}


def validate_receipt(receipt, settings, *, name, delete_by, now=None, require_fresh=True):
    """Validate the exact untuned asset and original bounded host incarnation."""
    now = now or datetime.now(UTC)
    owner = execution_owner(receipt)
    if (not isinstance(name, str) or not re.fullmatch(r"fsi-[a-z0-9-]+", name)
            or receipt.get("name") != name or receipt.get("status") != "ready"
            or receipt.get("api_version") != managed.API_VERSION
            or receipt.get("account_sha256") != managed.account_fingerprint(settings)
            or receipt.get("delete_by") != delete_by
            or receipt.get("model_asset_version") != "10"
            or not str(receipt.get("ownership", "")).startswith(owner + " ")):
        raise ValueError("Managed baseline ownership, account, asset or deadline differs")
    request = receipt.get("request", {})
    template = request.get("properties", {}).get("deploymentTemplate")
    if (not isinstance(template, str)
            or not re.fullmatch(re.escape(managed.TEMPLATE_PREFIX) + r"(?:labels/latest|versions/[A-Za-z0-9_.-]+)", template)
            or request != managed.deployment_body(template)):
        raise ValueError("Managed request differs from the corrected untuned A100 route")
    deployment = receipt.get("deployment", {})
    managed.verify_owned(deployment, request)
    props = deployment.get("properties", {})
    live_template = str(props.get("deploymentTemplate", ""))
    # The service now requires labels/latest at create and echoes the label back
    # (evidence/CHECKS.md, T109); the exact requested label is accepted, with the
    # applied numeric template version recorded as UNVERIFIED in the receipt.
    if (deployment.get("name") != name or props.get("provisioningState") != "Succeeded"
            or props.get("versionUpgradeOption") != "NoAutoUpgrade"
            or not (live_template == template or re.fullmatch(
                re.escape(managed.TEMPLATE_PREFIX) + r"versions/[A-Za-z0-9_.-]+", live_template))):
        raise ValueError("Managed live metadata needs a ready requested or versioned template with NoAutoUpgrade")
    count, maximum = receipt.get("accelerators_per_instance"), receipt.get("max_accelerators")
    if (type(count) is not int or type(maximum) is not int or not 1 <= count <= maximum <= 8
            or props.get("acceleratorsPerInstance") != count or props.get("totalAccelerators") != count):
        raise ValueError("Managed GPU count is absent or inconsistent with its admitted bound")
    created, requested, accepted, updated, deadline = [instant(receipt.get(key)) for key in
        ("created_at", "create_requested_at", "accepted_at", "updated_at", "delete_by")]
    instant(receipt_binding(receipt)["service_created_at"])
    if (not created <= requested <= accepted <= updated
            or not 0 < (deadline - created).total_seconds() <= managed.MAX_LIFETIME_SECONDS):
        raise ValueError("Managed receipt chronology or original two-hour bound differs")
    if require_fresh and (not 0 <= (now - updated).total_seconds() <= FRESHNESS_SECONDS
            or (deadline - now).total_seconds() <= REQUEST_HEADROOM_SECONDS):
        raise ValueError("Managed owner is stale or too close to its original deadline")
    return receipt_binding(receipt)


def deployment_identity(settings, receipt):
    """Public model identity suitable for the held-out plan; no endpoint strings."""
    binding = validate_receipt(receipt, settings, name=receipt.get("name"),
        delete_by=receipt.get("delete_by"), require_fresh=False)
    result = {"deployment": receipt["name"], "model": {"name": "gpt-oss-20b", "version": "10",
        "format": "OpenAI-OSS", "asset_uri": managed.MODEL},
        "created_at": binding["service_created_at"], "sku": {"name": "GlobalManagedCompute", "capacity": 1},
        "account_sha256": managed.account_fingerprint(settings),
        "endpoint_sha256": canonical_hash(settings.openai_endpoint),
        "tenant_sha256": canonical_hash(settings.tenant_id), "rate_limits": [],
        "managed_compute": binding,
        "weight_lineage_equivalence": "UNVERIFIED against the serverless fine-tuning base"}
    if "execution_owner" in receipt:
        result["execution_owner"] = execution_owner(receipt)
    return result


def owner_alive(path):
    try:
        handle = path.open("r+b")
    except FileNotFoundError:
        return False
    with handle:
        try:
            locking(handle)
        except OSError as error:
            if error.errno in {errno.EACCES, errno.EAGAIN, errno.EDEADLK}:
                return True
            raise
        locking(handle, release=True)
    return False


def get_live(settings, name):
    """Read only the exact ARM child; never alter the inherited CLI profile."""
    arm = ScopedManagedArm(settings)
    try:
        arm.url = arm.collection + "/" + name
        # request(GET) deliberately avoids the legacy get() missing-name branch,
        # which reads a module-global name. A missing host is an admission error.
        return arm.request("GET")
    finally:
        arm.close()


def lifecycle_identity(settings, model, pack, role, *, root=ROOT, now=None, arm_reader=get_live):
    """Check immutable receipt, held owner lock, fresh heartbeat and exact ARM.

    Descriptor fields: kind=round3.managed, receipt_reference pointing to
    evidence/round3/managed/<deployment>/ready.json. The runtime receipt and
    owner.lock must be under outputs/round3/managed/<deployment>/.
    """
    descriptor = model.get("lifecycle", {})
    if role != "base-managed" or model.get("serving") != "managed" or descriptor.get("kind") != KIND:
        raise ValueError("Managed adapter applies only to the untuned base-managed role")
    name = model.get("identity", {}).get("deployment")
    expected = f"evidence/round3/managed/{name}/ready.json"
    reference = descriptor.get("receipt_reference", {})
    if reference.get("path") != expected:
        raise ValueError("Managed snapshot is outside its exact deployment namespace")
    frozen = load_reference(root, reference)
    frozen_binding = validate_receipt(frozen, settings, name=name, delete_by=model.get("delete_by"), require_fresh=False)
    local = path_in(root, f"outputs/round3/managed/{name}/managed.json", "outputs/round3/managed/")
    if local.with_name("stop.json").exists() or not owner_alive(local.with_name("owner.lock")):
        raise ValueError("Managed durable owner is stopped or absent")
    current = managed.read_receipt(local)
    if validate_receipt(current, settings, name=name, delete_by=model["delete_by"], now=now) != frozen_binding:
        raise ValueError("Managed runtime incarnation differs from its frozen ready receipt")
    value = arm_reader(settings, name)
    expected_id = settings.account_resource_id + "/managedComputeDeployments/" + name
    if (value.get("name") != name or str(value.get("id", "")).casefold() != expected_id.casefold()
            or value.get("systemData", {}).get("createdAt") != frozen_binding["service_created_at"]):
        raise ValueError("Managed ARM child differs from its configured account and incarnation")
    current = {**current, "deployment": value}
    if validate_receipt(current, settings, name=name, delete_by=model["delete_by"], now=now) != frozen_binding:
        raise ValueError("Managed ARM deployment changed from its fixed template and GPU bound")
    identity = deployment_identity(settings, current)
    if identity != model["identity"]:
        raise ValueError("Managed identity differs from the frozen held-out model")
    # ARM/token acquisition may outlive the owner's last ready observation.
    # Re-read local ownership after the remote call before permitting dispatch.
    if local.with_name("stop.json").exists() or not owner_alive(local.with_name("owner.lock")):
        raise ValueError("Managed durable owner stopped during live identity admission")
    latest = managed.read_receipt(local)
    if validate_receipt(latest, settings, name=name, delete_by=model["delete_by"], now=now) != frozen_binding:
        raise ValueError("Managed runtime incarnation changed during live identity admission")
    return identity


@contextmanager
def client_context(settings):
    credential = SerialTokenCredential(ScopedCliCredential(settings), settings.tenant_id, TOKEN_SCOPE)
    credential.get_token(TOKEN_SCOPE, tenant_id=settings.tenant_id)
    with make_client(settings, timeout=120, max_retries=0, credential=credential) as client:
        yield client


def capture_once(client, contract):
    """One journal-owned request; preserve failed/empty first-answer telemetry."""
    if not isinstance(contract.get("deployment"), str) or not contract["deployment"].startswith("fsi-"):
        raise ValueError("Managed request needs its exact admitted deployment name")
    return infer._capture(client.with_options(timeout=120, max_retries=0), contract)


def dedicated_cost(receipt, *, at):
    """Snapshot shared hosting cost; this is never an incremental token charge."""
    start, end, created = (instant(receipt[key]) for key in ("create_requested_at", "delete_by", "created_at"))
    count = receipt.get("accelerators_per_instance")
    if (at.utcoffset() is None or not start <= at <= end or not created <= start < end
            or not 0 < (end - created).total_seconds() <= managed.MAX_LIFETIME_SECONDS
            or type(count) is not int or not 1 <= count <= 8):
        raise ValueError("Managed cost snapshot is outside its exact admitted lifetime")
    rate = managed.RATE_PER_GPU_HOUR
    if type(rate) not in (int, float) or not math.isfinite(rate) or rate <= 0:
        raise ValueError("Managed GPU rate is absent")
    hourly = count * rate
    return {"price_key": "managed-dedicated", "rate": None, "token_usd": None,
        "cost_estimate_usd": None, "planning_estimate_usd": None,
        "cost_owner_key": canonical_hash(receipt_binding(receipt)),
        "billing_basis": "Shared dedicated GPU lifetime, not token usage or per-cell allocation",
        "gpu_count": count, "gpu_family": "A100_80GB", "usd_per_gpu_hour": rate,
        "estimated_hourly_usd": hourly, "window_start": receipt["create_requested_at"],
        "window_end": at.isoformat(), "fixed_delete_by": receipt["delete_by"],
        "estimated_lifetime_usd_through_snapshot": (at - start).total_seconds() / 3600 * hourly,
        "maximum_host_window_usd": (end - start).total_seconds() / 3600 * hourly,
        "actual_billed_usd": None, "source": RATE_SOURCE, "rate_as_of": RATE_DATE,
        "limitation": "Includes provisioning and idle wall time; billing granularity is unverified. "
                      "Reconcile after confirmed deletion. Never sum this shared snapshot across cells."}


def cost_snapshot(model, *, root=ROOT):
    """Reproduce the frozen shared-host estimate after deletion, with no writes."""
    reference = model.get("lifecycle", {}).get("receipt_reference", {})
    receipt = load_reference(root, reference)
    name = model.get("identity", {}).get("deployment")
    if (model.get("serving") != "managed" or model.get("lifecycle", {}).get("kind") != KIND
            or reference.get("path") != f"evidence/round3/managed/{name}/ready.json"
            or receipt.get("name") != name or receipt.get("delete_by") != model.get("delete_by")
            or receipt_binding(receipt) != model.get("identity", {}).get("managed_compute")):
        raise ValueError("Managed cost receipt differs from the frozen model incarnation")
    snapshot = dedicated_cost(receipt, at=instant(receipt["accepted_at"]))
    return {**snapshot, "receipt_reference": deepcopy(reference)}


def record_hosting_estimate(model, *, root=ROOT):
    """Record one shared host estimate, once, without assigning a token price."""
    snapshot = cost_snapshot(model, root=root)
    reference = snapshot["receipt_reference"]
    receipt = load_reference(root, reference)
    owner = execution_owner(receipt)
    marker = "<!-- " + owner + " managed-host " + receipt["name"] + " -->"
    with resource_lock("spend.lock"):
        path = Path(root) / "evidence/SPEND.md"
        raw = path.read_bytes()
        if marker.encode() not in raw:
            newline = b"\r\n" if b"\r\n" in raw else b"\n"
            amount = snapshot["maximum_host_window_usd"]
            line = (f"{marker}\n- {owner} `{receipt['name']}` dedicated hosting, USD {amount:.6f} fixed-window estimate; "
                "shared by its captures, with no token charge allocated. "
                f"[Ready receipt]({reference['path'].removeprefix('evidence/')}); "
                f"[dated rate source]({RATE_SOURCE}). Reconcile after confirmed deletion.\n")
            path.write_bytes(raw + newline + line.encode().replace(b"\n", newline))
    return snapshot
