"""Managed Compute serving (V2 HC-2): one LoRA target, its adapters, receipts and ordered teardown.

Calling the target's name gives the untuned base; calling an adapter deployment's
name gives that tuned model. The target is pinned to the adapters' base model
version with ``NoAutoUpgrade``. Teardown always deletes adapters first, then the
target, and confirms each is absent.

Guards kept from the earlier managed helpers (labs/lab00/managed_base.py):
- budget: the plan's GPU-hour estimate must fit its ``max_usd``;
- owner: an AgentBus task ID, recorded in evidence/RESOURCES.md. A target or
  adapter is reused or deleted only when this receipt's create call was
  accepted and the live model, template or weights and systemData.createdAt
  match the receipt (createdAt must fall inside the create call, so a later
  same-name resource is never adopted). A refused, failed or merely planned create owns nothing,
  and adapters the receipt does not own keep the target from being deleted;
- one create per name: a receipt (or adapter entry) that has sent a create never
  sends another, even if the deployment is now absent; recreating needs a new name;
- registered first: each deployment's evidence/RESOURCES.md row is written
  (``create_requested``) before its create is sent, then set to ``active``,
  ``create_rejected`` or ``create_outcome_unknown``, so even a killed process
  leaves a row for the cleanup sweep;
- unknown outcome: a create sent without a success or a definite refusal (a
  timeout, a dropped connection, 408, 429 or 5xx, Ctrl-C, or a process stopped
  mid-call) may still have made the deployment. It is never adopted or deleted,
  and teardown and the guard name it under ``possible_orphans`` with the manual
  step instead of failing silently. A refused or never-sent create has nothing
  to clean, so teardown reports ``nothing_owned`` instead;
- expiry: a fixed delete-by from the creation request, never extended on resume;
- cleanup: a ``finally`` teardown, so an ordinary failure cannot strand a target;
- G7: anything billable needs ``--execute --approve-billable``.

Routes: azure-mgmt-cognitiveservices 15.1.0b1 (pins api-version 2026-11-15-preview),
with ARM REST as the fallback (api-version 2026-09-15-preview by default).

Sources checked 2026-12-14:
https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute
https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview
https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed
docs/PLAN.md V2.6 (HC-1 verified facts)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
import time
import uuid
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from .gates import require_billable

ROOT = Path(__file__).resolve().parents[2]
SDK_VERSION = "15.1.0b1"
SDK_API_VERSION = "2026-11-15-preview"  # what 15.1.0b1 pins (V2.6)
REST_API_VERSION = "2026-09-15-preview"  # fallback; list calls returned 200 on 14 Dec 2026
MAX_ADAPTERS = 8
MAX_LIFETIME_MINUTES = 240
TARGET_TIMEOUT_SECONDS = 45 * 60
ADAPTER_TIMEOUT_SECONDS = 20 * 60
DELETE_TIMEOUT_SECONDS = 30 * 60
NAME_RE = re.compile(r"fsi-[a-z0-9]+-[a-z0-9-]{1,40}")
TASK_RE = re.compile(r"T[1-9][0-9]*")
FAILED = {"Failed", "Canceled", "Cancelled"}
INFERENCE_SCOPE = "https://ai.azure.com/.default"
CLOCK_SKEW = timedelta(seconds=30)  # local clock against ARM's systemData.createdAt


def utcnow() -> datetime:
    return datetime.now(UTC)


def stamp(value: datetime | None = None) -> str:
    return (value or utcnow()).isoformat(timespec="seconds")


# ---------------------------------------------------------------- plan


@dataclass(frozen=True)
class AdapterSpec:
    name: str
    model: str
    version: str = "1"


@dataclass(frozen=True)
class ServingPlan:
    """Everything billable about one target, fixed before the first request."""

    target: str
    template: str
    base_model: str
    adapters: tuple[AdapterSpec, ...]
    owner_task: str
    lifetime_minutes: int
    max_usd: float
    usd_per_gpu_hour: float
    gpus: int = 2
    accelerator: str = "H100_80GB"
    sku: str = "GlobalManagedCompute"
    capacity: int = 1
    reasoning: Mapping[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "ServingPlan":
        data = dict(value)
        data["adapters"] = tuple(AdapterSpec(**a) for a in data.get("adapters", ()))
        data["reasoning"] = dict(data.get("reasoning") or {})
        plan = cls(**data)
        plan.validate()
        return plan

    @classmethod
    def load(cls, path: str | Path) -> "ServingPlan":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

    def validate(self) -> None:
        names = [self.target, *(a.name for a in self.adapters)]
        if any(not NAME_RE.fullmatch(n) for n in names):
            raise ValueError("Target and adapter names must look like fsi-<lab>-<purpose>-<id>")
        if len(set(names)) != len(names):
            raise ValueError("Target and adapter names must be unique")
        # R0 measures the pinned untuned target before any adapter is trained.
        if len(self.adapters) > MAX_ADAPTERS:
            raise ValueError(f"A LoRA target serves 0 to {MAX_ADAPTERS} adapters")
        if not TASK_RE.fullmatch(self.owner_task):
            raise ValueError("owner_task must be an AgentBus task ID")
        if type(self.lifetime_minutes) is not int or not 1 <= self.lifetime_minutes <= MAX_LIFETIME_MINUTES:
            raise ValueError(f"lifetime_minutes must be 1 to {MAX_LIFETIME_MINUTES}")
        if "/deploymenttemplates/" not in self.template or "lora" not in self.template:
            raise ValueError("template must be a LoRA deployment template URI")
        if not re.fullmatch(r"azureml://registries/[^/]+/models/[^/]+/versions/[0-9]+", self.base_model):
            raise ValueError("base_model must be a pinned registry model URI with a numeric version")
        for number, label in ((self.max_usd, "max_usd"), (self.usd_per_gpu_hour, "usd_per_gpu_hour")):
            if isinstance(number, bool) or not isinstance(number, (int, float)) or not math.isfinite(number) or number <= 0:
                raise ValueError(f"{label} must be a finite positive number")
        for number, label in ((self.gpus, "gpus"), (self.capacity, "capacity")):
            if type(number) is not int or number < 1:
                raise ValueError(f"{label} must be a positive integer")
        template_gpus = re.search(r"-(\d+)x[a-z0-9]+/(?:labels|versions)/[^/]+$", self.template)
        if template_gpus is None or int(template_gpus.group(1)) != self.gpus:
            raise ValueError("gpus must equal the GPU count in the template name (for example 2xh100)")
        if self.estimate_usd() > self.max_usd:
            raise ValueError(f"Estimated USD {self.estimate_usd():.2f} exceeds the plan budget USD {self.max_usd:.2f}")

    def estimate_usd(self) -> float:
        return round(self.gpus * self.capacity * self.usd_per_gpu_hour * self.lifetime_minutes / 60, 2)

    def target_body(self) -> dict:
        # Tags are sent but not kept by the service (V2.6); RESOURCES.md holds owner and delete-by.
        return {"sku": {"name": self.sku, "capacity": self.capacity},
                "tags": {"workshop": "fsi-ft", "owner-task": self.owner_task},
                "properties": {"model": self.base_model, "deploymentTemplate": self.template,
                               "acceleratorType": self.accelerator, "versionUpgradeOption": "NoAutoUpgrade"}}

    def to_dict(self) -> dict:
        value = asdict(self)
        value["adapters"] = [asdict(a) for a in self.adapters]
        value["reasoning"] = dict(self.reasoning)
        return value


def source_model_id(account: str, project: str, adapter: AdapterSpec) -> str:
    return f"azureai://accounts/{account}/projects/{project}/models/{adapter.model}/versions/{adapter.version}"


def adapter_body(account: str, project: str, adapter: AdapterSpec, target: str) -> dict:
    return {"properties": {"sourceModelId": source_model_id(account, project, adapter),
                           "targetDeploymentName": target}}


def resolve_base_model(models: list[Mapping], adapters: tuple[AdapterSpec, ...]) -> str:
    """The one base model URI every adapter was trained on, from the project models API."""
    if not adapters:
        raise ValueError("No adapters to resolve; a base-only plan must supply its pinned base model")
    by_key = {(m.get("name"), str(m.get("version"))): m for m in models if isinstance(m, Mapping)}
    bases = set()
    for adapter in adapters:
        model = by_key.get((adapter.model, adapter.version))
        if model is None:
            raise ValueError(f"Adapter model {adapter.model} version {adapter.version} is not registered")
        if model.get("weightType") != "LoRA":
            raise ValueError(f"{adapter.model} is not a LoRA model")
        base = (model.get("derivedModelInformation") or {}).get("baseModel") or model.get("baseModel")
        if not base:
            raise ValueError(f"No base model recorded for {adapter.model}")
        bases.add(base)
    if len(bases) != 1:
        raise ValueError(f"Adapters disagree on their base model: {sorted(bases)}")
    return bases.pop()


# ---------------------------------------------------------------- receipts


def sanitized(value: Any, settings: Any) -> Any:
    """Replace account, project, subscription and tenant identifiers before a receipt is written."""
    text = json.dumps(value, default=str)
    names = [getattr(settings, k, "") for k in ("subscription_id", "tenant_id", "resource_group", "account_name",
                                                 "project_name", "project_endpoint", "openai_endpoint")]
    names += [urlsplit(getattr(settings, k, "") or "").hostname for k in ("project_endpoint", "openai_endpoint")]
    for part in sorted({str(v) for v in names if v}, key=len, reverse=True):
        text = text.replace(part, "<redacted>")
    text = re.sub(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", "<redacted-email>", text, flags=re.I)
    text = re.sub(r"[a-z0-9.-]+\.onmicrosoft\.com", "<redacted-tenant-domain>", text, flags=re.I)
    return json.loads(text)


def write_json(path: Path, value: Any) -> None:
    """Atomic write; retries brief Windows sharing failures."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    for attempt in range(8):
        try:
            temporary.replace(path)
            return
        except PermissionError:
            if attempt == 7:
                raise
            time.sleep(.25 * (attempt + 1))


# ---------------------------------------------------------------- backends


def _as_dict(resource: Any) -> dict | None:
    if resource is None:
        return None
    # 15.1.0b1 models return ARM (camelCase) keys, the same shape as the REST route.
    return resource.as_dict() if hasattr(resource, "as_dict") else dict(resource)


def definite_rejection(exc: BaseException) -> bool:
    """A 4xx answer (not 408 or 429) means the service refused the request, so nothing was created."""
    status = getattr(exc, "status_code", None) or getattr(exc, "status", None)
    if status is None:
        found = re.search(r"HTTP (\d{3})", str(exc))
        status = int(found.group(1)) if found else None
    return isinstance(status, int) and 400 <= status < 500 and status not in (408, 429)


class OwnershipError(ValueError):
    """This receipt cannot show it created the resource, so it never reuses or deletes it."""


def accepted(record: Mapping) -> bool:
    """Ownership evidence starts with a create call that returned success; an intent or a refusal is not enough."""
    return bool(record.get("create_accepted_at")) and not record.get("create_rejected")


def unanswered(record: Mapping) -> bool:
    """A create was sent but got neither a success nor a definite refusal, so it may have made the deployment.

    This includes a process stopped mid-call (Ctrl-C, or killed before it could record the failure):
    create_requested_at is saved before the call, so the record still shows the attempt.
    """
    return bool(record.get("create_requested_at")) and not record.get("create_accepted_at") \
        and not record.get("create_rejected")


def manual_step(name: str) -> str:
    return (f"Check {name} with `python -m fsi_ft.managed status` (model, target and createdAt). It can be this run's "
            "only if it serves the plan's model (an adapter: the plan's source model, on this target) and its createdAt "
            "falls inside this receipt's create call, from create_requested_at to create_accepted_at or, for an "
            "unknown outcome, create_failed_at (30 s either side). If the receipt has neither (the process stopped "
            "mid-call), the call ended when the process stopped, from its console or job log. A later createdAt means "
            "someone else made it: leave it and tell the lead; if you cannot tell, do the same. If it is this run's, delete it by hand "
            "(adapters before their target), run `python -m fsi_ft.managed teardown` again, and set its "
            "evidence/RESOURCES.md row to deleted (or already_absent if it never appeared).")


def refusal(receipt: Mapping, exc: BaseException) -> dict:
    """What a person must check after teardown refused: the target bills until they act."""
    return {"manual_cleanup_required": str(exc)[:600], "possible_orphans": receipt.get("possible_orphans") or {},
            "teardown_refused": receipt.get("teardown_refused")}


def created_at(resource: Mapping | None) -> str | None:
    return ((resource or {}).get("systemData") or {}).get("createdAt")


def state_of(resource: Mapping | None) -> str | None:
    props = (resource or {}).get("properties") or {}
    return props.get("provisioningState") or props.get("provisioning_state")


def target_of(resource: Mapping | None) -> str | None:
    props = (resource or {}).get("properties") or {}
    return props.get("targetDeploymentName") or props.get("target_deployment_name")


class SdkBackend:
    """azure-mgmt-cognitiveservices 15.1.0b1: managed_compute_deployments and adapter_deployments."""

    route = "sdk"

    def __init__(self, settings: Any, credential: Any, client: Any = None):
        if client is None:
            from azure.mgmt.cognitiveservices import CognitiveServicesManagementClient
            client = CognitiveServicesManagementClient(credential, settings.subscription_id)
        if not (hasattr(client, "managed_compute_deployments") and hasattr(client, "adapter_deployments")):
            raise RuntimeError("This SDK build has no managed_compute_deployments/adapter_deployments")
        self.client, self.rg, self.account = client, settings.resource_group, settings.account_name
        self.api_version = getattr(getattr(client, "_config", None), "api_version", SDK_API_VERSION)

    def _get(self, operations: Any, name: str) -> dict | None:
        from azure.core.exceptions import ResourceNotFoundError
        try:
            return _as_dict(operations.get(self.rg, self.account, name))
        except ResourceNotFoundError:
            return None

    def get_target(self, name: str) -> dict | None:
        return self._get(self.client.managed_compute_deployments, name)

    def create_target(self, name: str, body: dict) -> None:
        self.client.managed_compute_deployments.begin_create_or_update(self.rg, self.account, name, body)

    def delete_target(self, name: str) -> None:
        self.client.managed_compute_deployments.begin_delete(self.rg, self.account, name)

    def get_adapter(self, name: str) -> dict | None:
        return self._get(self.client.adapter_deployments, name)

    def create_adapter(self, name: str, body: dict) -> None:
        self.client.adapter_deployments.begin_create_or_update(self.rg, self.account, name, body)

    def delete_adapter(self, name: str) -> None:
        self.client.adapter_deployments.begin_delete(self.rg, self.account, name)

    def list_adapters(self) -> list[dict]:
        return [_as_dict(a) for a in self.client.adapter_deployments.list(self.rg, self.account)]


class RestBackend:
    """ARM REST fallback with the same operations."""

    route = "rest"

    def __init__(self, settings: Any, token: Callable[[], str], *, api_version: str = REST_API_VERSION,
                 transport: Any = None):
        import httpx
        self.api_version = api_version
        self.base = f"https://management.azure.com{settings.account_resource_id}"
        self.token = token
        self.http = httpx.Client(timeout=60, transport=transport, follow_redirects=False)

    def _request(self, method: str, path: str, body: dict | None = None) -> dict | None:
        if path.startswith("https://"):
            # A nextLink keeps its own query (api-version and skip token); it must stay in this account.
            if urlsplit(path).netloc != "management.azure.com" or not urlsplit(path).path.startswith(urlsplit(self.base).path):
                raise ValueError("nextLink left the configured account")
            url, params = path, None
        else:
            url, params = self.base + path, {"api-version": self.api_version}
        response = self.http.request(method, url, params=params, json=body,
                                     headers={"Authorization": "Bearer " + self.token()})
        if method == "GET" and response.status_code == 404:
            return None
        if not response.is_success:
            kind = next((k for k in ("managedComputeDeployments", "adapterDeployments") if k in url), "resource")
            raise RuntimeError(f"ARM {method} {kind} HTTP {response.status_code}: {response.text[:300]}")
        return response.json() if response.content else {}

    def get_target(self, name: str) -> dict | None:
        return self._request("GET", f"/managedComputeDeployments/{name}")

    def create_target(self, name: str, body: dict) -> None:
        self._request("PUT", f"/managedComputeDeployments/{name}", body)

    def delete_target(self, name: str) -> None:
        self._request("DELETE", f"/managedComputeDeployments/{name}")

    def get_adapter(self, name: str) -> dict | None:
        return self._request("GET", f"/adapterDeployments/{name}")

    def create_adapter(self, name: str, body: dict) -> None:
        self._request("PUT", f"/adapterDeployments/{name}", body)

    def delete_adapter(self, name: str) -> None:
        self._request("DELETE", f"/adapterDeployments/{name}")

    def list_adapters(self) -> list[dict]:
        items, seen = [], set()
        body = self._request("GET", "/adapterDeployments") or {}
        items += body.get("value") or []
        while body.get("nextLink"):
            if body["nextLink"] in seen or len(seen) >= 50:
                raise RuntimeError("Adapter inventory repeated a page or exceeded 50 pages")
            seen.add(body["nextLink"])
            body = self._request("GET", body["nextLink"]) or {}
            items += body.get("value") or []
        return items


def make_backend(settings: Any, credential: Any, route: str = "sdk") -> SdkBackend | RestBackend:
    if route == "sdk":
        try:
            return SdkBackend(settings, credential)
        except (ImportError, RuntimeError) as exc:
            print(f"SDK route unavailable ({exc}); using the REST fallback", file=sys.stderr)
    from azure.identity import get_bearer_token_provider
    return RestBackend(settings, get_bearer_token_provider(credential, "https://management.azure.com/.default"))


# ---------------------------------------------------------------- lifecycle


class ManagedServing:
    """Lifecycle of one plan's target and adapters, recorded in one receipt."""

    def __init__(self, backend: Any, plan: ServingPlan, settings: Any, receipt_path: Path, *,
                 registry: Path | None = None, sleep: Callable[[float], None] = time.sleep,
                 clock: Callable[[], datetime] = utcnow, poll_seconds: float = 30,
                 execute: bool = False, approve_billable: bool = False):
        self.backend, self.plan, self.settings = backend, plan, settings
        self.path, self.registry = Path(receipt_path), registry
        self.billable = {"execute": execute, "approve_billable": approve_billable}
        self.sleep, self.clock, self.poll = sleep, clock, poll_seconds
        self.receipt = self._load()

    # receipts
    def _load(self) -> dict:
        if self.path.exists():
            receipt = json.loads(self.path.read_text(encoding="utf-8"))
            if (receipt.get("target") != self.plan.target or receipt.get("account_sha256") != self._account()
                    or receipt.get("request") != sanitized(self.plan.target_body(), self.settings)):
                raise ValueError("Existing receipt belongs to another account, target or request")
            return receipt  # never extend delete_by on resume
        return {"target": self.plan.target, "owner_task": self.plan.owner_task, "status": "planned",
                "account_sha256": self._account(),
                "request": sanitized(self.plan.target_body(), self.settings), "route": self.backend.route,
                "api_version": self.backend.api_version, "estimate_usd": self.plan.estimate_usd(),
                "max_usd": self.plan.max_usd, "lifetime_minutes": self.plan.lifetime_minutes,
                "adapters": {}, "events": []}

    def _account(self) -> str:
        return hashlib.sha256(str(self.settings.account_resource_id).encode()).hexdigest()

    def save(self) -> None:
        write_json(self.path, sanitized(self.receipt, self.settings))

    def event(self, what: str, **details: Any) -> None:
        self.receipt["events"].append({"at": stamp(self.clock()), "event": what, **details})
        self.save()

    def deadline(self) -> datetime | None:
        value = self.receipt.get("delete_by")
        return datetime.fromisoformat(value) if value else None

    def check_deadline(self) -> None:
        deadline = self.deadline()
        if deadline is not None and self.clock() >= deadline:
            raise TimeoutError(f"Delete-by {stamp(deadline)} reached; tearing down")

    # waiting
    def _wait(self, get: Callable[[str], dict | None], name: str, timeout: float) -> dict:
        started = time.monotonic()
        while True:
            self.check_deadline()
            resource = get(name)
            state = state_of(resource)
            if state == "Succeeded":
                return resource
            if state in FAILED:
                raise RuntimeError(f"{name} provisioning ended {state}")
            if time.monotonic() - started > timeout:
                raise TimeoutError(f"{name} not ready after {int(timeout)} s (last state {state})")
            self.sleep(self.poll)

    def _wait_absent(self, get: Callable[[str], dict | None], name: str) -> str:
        started = time.monotonic()
        while get(name) is not None:
            if time.monotonic() - started > DELETE_TIMEOUT_SECONDS:
                raise TimeoutError(f"Deletion of {name} not confirmed in time")
            self.sleep(15)
        return stamp(self.clock())

    # target
    def create_target(self) -> dict:
        existing = self.backend.get_target(self.plan.target)
        if existing is not None:
            if not self.receipt.get("create_requested_at"):
                raise OwnershipError("A target with this name exists without this plan's receipt; refusing to reuse it")
            self.verify_target(existing)  # a create that was refused or never confirmed owns nothing
            self.event("target_resumed", state=state_of(existing))
            return existing
        if self.receipt.get("create_requested_at"):
            raise RuntimeError("This receipt already sent a create; absence now is not permission to repeat it")
        require_billable(**self.billable)  # G7: a target bills GPU-hours from creation
        now = self.clock()
        delete_by = stamp(now + timedelta(minutes=self.plan.lifetime_minutes))
        # Registered before the PUT, so a process killed mid-call still leaves a row for the cleanup sweep.
        self._claim_row(self.receipt, self.plan.target, "managed_compute_deployment", delete_by)
        self.receipt.update(status="create_requested", create_requested_at=stamp(now), delete_by=delete_by)
        self.save()
        try:
            self.backend.create_target(self.plan.target, self.plan.target_body())
        except BaseException as exc:  # Ctrl-C or SystemExit after the PUT left is an unknown outcome too
            self._create_failed(self.receipt, self.plan.target, "managed_compute_deployment", exc)
            raise
        self.receipt["create_accepted_at"] = stamp(self.clock())
        self._register(self.receipt, self.plan.target, "managed_compute_deployment", "active")
        self.event("target_create_sent")
        created = self.backend.get_target(self.plan.target)
        if created is not None:
            self.verify_target(created)
        return created or {}

    def wait_target(self) -> dict:
        target = self._wait(self.backend.get_target, self.plan.target, TARGET_TIMEOUT_SECONDS)
        self.verify_target(target)
        props = target.get("properties") or {}
        self.receipt.update(status="ready", target_ready_at=stamp(self.clock()),
                            target_state={k: props.get(k) for k in ("model", "deploymentTemplate", "acceleratorType",
                                                                     "versionUpgradeOption", "provisioningState",
                                                                     "acceleratorsPerInstance")},
                            target_created_at=created_at(target))
        self.event("target_ready")
        return target

    def verify_target(self, target: Mapping) -> None:
        """The live target is the one this receipt created: accepted create, same model, template and creation time."""
        if not accepted(self.receipt):
            raise OwnershipError("This receipt never had a create accepted, so it owns no target")
        props = target.get("properties") or {}
        if props.get("model") != self.plan.base_model:
            raise OwnershipError(f"Target serves {props.get('model')}, not the pinned base {self.plan.base_model}")
        template = props.get("deploymentTemplate")
        prefix = self.plan.template.rsplit("/labels/", 1)[0]
        # A label may resolve to a version; a pinned version must match exactly.
        resolves = "/labels/" in self.plan.template and str(template).startswith(prefix + "/versions/")
        if template is None or (template != self.plan.template and not resolves):
            raise OwnershipError("Target template is missing or differs from the plan's template")
        self._check_created(self.receipt, "target_created_at", target, "Target")

    def _check_created(self, record: dict, key: str, resource: Mapping, label: str) -> None:
        """The live createdAt must equal the one recorded after the accepted create.

        It is recorded once, at the first GET that finds the resource, and only if it falls
        inside this receipt's create call: from create_requested_at to create_accepted_at,
        allowing CLOCK_SKEW either side. ARM stamps createdAt while it handles the PUT (live
        target: request 15:10:10Z, createdAt 15:10:10.397Z, call returned 15:10:20Z), so a
        same-name resource made later by anyone else is refused, however long the gap.
        """
        created, recorded = created_at(resource), record.get(key)
        if recorded:
            if created != recorded:
                raise OwnershipError(f"{label} creation time differs from this receipt; refusing to treat it as owned")
            return
        requested = datetime.fromisoformat(record["create_requested_at"])
        returned = datetime.fromisoformat(record["create_accepted_at"])
        when = datetime.fromisoformat(str(created).replace("Z", "+00:00")) if created else None
        if when is None or when < requested - CLOCK_SKEW:
            raise OwnershipError(f"{label} was created before this receipt's create request; refusing to treat it as owned")
        if when > returned + CLOCK_SKEW:
            raise OwnershipError(f"{label} was created at {created}, after this receipt's create call returned "
                                 f"({record['create_accepted_at']}); refusing to treat it as owned")
        record[key] = created
        self.save()

    def _create_failed(self, record: dict, name: str, kind: str, exc: BaseException) -> None:
        """A refusal owns nothing. Any other failure may have created the deployment, so it is registered, not owned."""
        rejected = definite_rejection(exc)
        record.update(create_error=f"{type(exc).__name__}: {str(exc)[:300]}", create_rejected=rejected,
                      create_failed_at=stamp(self.clock()))
        if rejected:
            self.save()
            self._register(record, name, kind, "create_rejected")
            return
        record["create_outcome_unknown"] = True
        self.event("create_outcome_unknown", deployment=name)
        self._register(record, name, kind, "create_outcome_unknown")

    def possible_orphans(self) -> dict:
        """Deployments whose create got no definite answer, as seen now. Never adopted or deleted here."""
        records = [(self.plan.target, self.receipt, self.backend.get_target)]
        records += [(name, entry, self.backend.get_adapter) for name, entry in self.receipt["adapters"].items()]
        found = {}
        for name, record, get in records:
            if unanswered(record):
                live = get(name)
                found[name] = {"checked_at": stamp(self.clock()), "manual_step": manual_step(name),
                               "observed": "absent" if live is None else
                               f"present ({state_of(live)}, created {created_at(live)})"}
        return found

    # adapters
    def create_adapter(self, adapter: AdapterSpec) -> dict:
        self.check_deadline()
        body = adapter_body(self.settings.account_name, self.settings.project_name, adapter, self.plan.target)
        entry = self.receipt["adapters"].setdefault(adapter.name, {"model": adapter.model, "version": adapter.version})
        if self.backend.get_adapter(adapter.name) is None:
            if entry.get("create_requested_at"):
                # As for the target: the first attempt stays the ownership evidence (and, if unanswered, a
                # possible orphan). A replacement would carry another createdAt and strand the target.
                raise RuntimeError(f"This receipt already sent a create for {adapter.name}; absence now is not "
                                   "permission to repeat it (recreating needs a new adapter name in the plan)")
            require_billable(**self.billable)
            self._claim_row(entry, adapter.name, "adapter_deployment", self.receipt["delete_by"])
            entry["create_requested_at"] = stamp(self.clock())
            self.save()
            try:
                self.backend.create_adapter(adapter.name, body)
            except BaseException as exc:
                self._create_failed(entry, adapter.name, "adapter_deployment", exc)
                raise
            entry["create_accepted_at"] = stamp(self.clock())
            self._register(entry, adapter.name, "adapter_deployment", "active")
        elif not entry.get("create_requested_at"):
            raise OwnershipError(f"{adapter.name} exists without this receipt's create request; refusing to reuse it")
        elif not accepted(entry):  # refused or unanswered: never waited on or adopted
            raise OwnershipError(f"{adapter.name} exists without this receipt's create request being accepted; "
                                 "refusing to reuse it")
        resource = self._wait(self.backend.get_adapter, adapter.name, ADAPTER_TIMEOUT_SECONDS)
        self.verify_adapter(adapter.name, resource)
        # Observed values, sanitized when the receipt is written.
        entry.update(ready_at=stamp(self.clock()), state=state_of(resource),
                     source_model_id=(resource.get("properties") or {})["sourceModelId"],
                     target_deployment_name=target_of(resource))
        self.event("adapter_ready", adapter=adapter.name)
        return resource

    def verify_adapter(self, name: str, resource: Mapping) -> None:
        """The live adapter is one this receipt created: accepted create, the plan's target and weights, same creation time."""
        entry = self.receipt["adapters"].get(name) or {}
        if not accepted(entry):
            raise OwnershipError(f"{name} exists without this receipt's create request being accepted; "
                                 "refusing to reuse or delete it")
        if target_of(resource) != self.plan.target:
            raise OwnershipError(f"{name} is not attached to {self.plan.target}")
        planned = next((a for a in self.plan.adapters if a.name == name), None)
        expected = planned and source_model_id(self.settings.account_name, self.settings.project_name, planned)
        if not expected or (resource.get("properties") or {}).get("sourceModelId") != expected:
            raise OwnershipError(f"{name} serves a different source model than the plan requests")
        self._check_created(entry, "created_at", resource, name)

    def adapters_on_target(self) -> list[str]:
        return sorted(a.get("name") for a in self.backend.list_adapters() if target_of(a) == self.plan.target)

    # teardown
    def teardown(self) -> dict:
        """Owned adapters first, then the owned target. Nothing this receipt cannot show it created is deleted.

        A refusal is deterministic, so it is written to the receipt (``possible_orphans``,
        ``teardown_refused``, status ``manual_cleanup_required``) before OwnershipError is raised.
        """
        self._close_unsent()
        orphans = self.possible_orphans()
        if orphans:
            self.receipt["possible_orphans"] = orphans
            self.event("possible_orphan", observed={name: o["observed"] for name, o in orphans.items()})
        if not accepted(self.receipt):
            if orphans:
                name = self.plan.target if self.plan.target in orphans else sorted(orphans)[0]
                self.receipt["status"] = "manual_cleanup_required"
                self.save()
                raise OwnershipError(f"This receipt never had a create accepted, so it owns nothing to delete. "
                                     f"{name} is a possible orphan ({orphans[name]['observed']}): " + manual_step(name))
            return self._nothing_owned()
        result: dict[str, Any] = {"started_at": stamp(self.clock()), "adapters": {}}
        try:
            self._teardown_owned(result)
        except OwnershipError as exc:
            self.receipt.update(status="manual_cleanup_required",
                                teardown_refused={**result, "reason": str(exc)[:300], "manual_step": manual_step(
                                    ", ".join(result.get("remaining_on_target") or [self.plan.target]))})
            self.event("teardown_refused", reason=str(exc)[:300], remaining=result.get("remaining_on_target"))
            raise
        return result

    def _nothing_owned(self) -> dict:
        """A refused or never-sent create: nothing exists to clean, so this is not a manual-cleanup case.

        A same-name target, if one is seen, is someone else's; it is reported and left alone.
        """
        live = self.backend.get_target(self.plan.target)
        refused = bool(self.receipt.get("create_rejected"))
        result = {"nothing_owned": "The create was refused, so nothing was created" if refused else "No create was sent",
                  "checked_at": stamp(self.clock()),
                  "target_observed": "absent" if live is None else f"present, not this receipt's (created {created_at(live)})"}
        if refused:  # final: this receipt never sends another create
            self.receipt.update(status="nothing_owned", teardown=result)
            self.event("teardown_nothing_owned")
        return result

    def _teardown_owned(self, result: dict) -> None:
        target = self.backend.get_target(self.plan.target)
        if target is not None:
            self.verify_target(target)  # refuses a target this receipt did not create
        # Each adapter on the target or in the plan is deleted only if verify_adapter shows this receipt created it.
        names = set(self.adapters_on_target()) | {a.name for a in self.plan.adapters}
        for name in sorted(names):
            live = self.backend.get_adapter(name)
            entry = self.receipt["adapters"].get(name) or {}
            if live is None:
                result["adapters"][name] = {"already_absent_at": stamp(self.clock())}
                if accepted(entry):  # an unanswered one stays for a person
                    self._register(entry, name, "adapter_deployment", "already_absent")
                continue
            try:
                if target is None:
                    raise OwnershipError(f"{name} names a target that is absent")
                self.verify_adapter(name, live)
            except OwnershipError as exc:
                result["adapters"][name] = {"skipped": str(exc)[:300]}
                continue
            self.backend.delete_adapter(name)
            result["adapters"][name] = {"delete_requested_at": stamp(self.clock()),
                                        "confirmed_absent_at": self._wait_absent(self.backend.get_adapter, name)}
            self._register(entry, name, "adapter_deployment", "deleted")
        remaining = self.adapters_on_target()
        if remaining:
            # Unowned adapters keep the target alive: deleting it would take their serving away too.
            result["remaining_on_target"] = remaining
            raise OwnershipError(f"Adapters remain on the target that this receipt did not delete: {remaining}; "
                                 "refusing to delete the target")
        fresh = None if target is None else self.backend.get_target(self.plan.target)
        if fresh is None:
            result["target"] = {"already_absent_at": stamp(self.clock())}
        else:
            self.verify_target(fresh)  # the resource deleted is the one verified, not a replacement
            self.backend.delete_target(self.plan.target)
            result["target"] = {"delete_requested_at": stamp(self.clock()),
                                "confirmed_absent_at": self._wait_absent(self.backend.get_target, self.plan.target)}
        self._register(self.receipt, self.plan.target, "managed_compute_deployment", "deleted")
        result["finished_at"] = stamp(self.clock())
        self.receipt.update(status="deleted", teardown=result)
        self.event("teardown_confirmed")

    # registry
    def _open_rows(self, name: str, kind: str) -> list:
        from .cleanup import DONE, read_registry
        return [r for r in read_registry(self.registry) if r.name == name and r.type == kind and r.status not in DONE]

    @staticmethod
    def _bound(record: Mapping, row: Any) -> bool:
        """The row is the one this record wrote: same created stamp, owner task and delete-by."""
        mine = record.get("registry_row")
        return bool(mine) and (row.created, row.owner_task, row.delete_by) == \
            (mine["created"], mine["owner_task"], mine["delete_by"])

    def _claim_row(self, record: dict, name: str, kind: str, delete_by: str) -> None:
        """Write this create's own evidence/RESOURCES.md row before the PUT, or refuse the create.

        An open row for the same name and type that this record did not write belongs to another
        operation (a fresh receipt, or another account sharing the registry), and its deployment
        may be live. Relabelling that row would hide it from the cleanup sweep, so the create is
        refused and the row is left alone. The binding is saved before the row is written, so a
        process stopped in between still lets teardown find and close its own row.
        """
        if self.registry is None:
            return
        rows = self._open_rows(name, kind)
        others = [r for r in rows if not self._bound(record, r)]
        if others:
            raise OwnershipError(f"{Path(self.registry).name} line {others[0].line_number} has an open row for {name} that "
                                 f"this receipt did not write (owner {others[0].owner_task}, status {others[0].status}). "
                                 "No create was sent. Resolve that row first, or give the deployment a new name.")
        if rows:
            return  # this record's own row, left by a stop before the create was sent
        from .cleanup import record_resource
        record["registry_row"] = {"created": stamp(self.clock()), "owner_task": self.plan.owner_task,
                                  "delete_by": delete_by}
        self.save()
        record_resource(name, kind, owner_task=self.plan.owner_task, registry=self.registry, status="create_requested",
                        delete_by=delete_by, created=record["registry_row"]["created"])

    def _register(self, record: dict, name: str, kind: str, status: str) -> None:
        """Set the status of this record's own open row. Rows that other operations wrote are never touched."""
        if self.registry is None:
            return
        from .cleanup import DONE, _mark, record_resource
        rows = [r for r in self._open_rows(name, kind) if self._bound(record, r)]
        for row in rows:
            if row.status != status:
                _mark(self.registry, row, status)
        if not rows and status not in DONE and record.get("registry_row"):
            # The row was closed or removed by hand while the deployment may exist: write it again.
            record_resource(name, kind, owner_task=self.plan.owner_task, registry=self.registry, status=status,
                            delete_by=record["registry_row"]["delete_by"], created=record["registry_row"]["created"])

    def _close_unsent(self) -> None:
        """Close the rows of creates that were never sent (a stop after the row was written, before
        create_requested_at was saved), so the sweep does not send a person to a deployment that never existed."""
        records = [(self.plan.target, "managed_compute_deployment", self.receipt)]
        records += [(name, "adapter_deployment", entry) for name, entry in self.receipt["adapters"].items()]
        for name, kind, record in records:
            if record.get("registry_row") and not record.get("create_requested_at"):
                self._register(record, name, kind, "not_sent")


def smoke(call: Callable[..., Any], plan: ServingPlan) -> list[dict]:
    """One short call to the base (target name) and to each adapter. The echoed model is not checked."""
    prompt = [{"role": "user", "content": "Name the card dispute category for a duplicate restaurant charge, "
                                          "in five words or fewer."}]
    rows = []
    for model in (plan.target, *(a.name for a in plan.adapters)):
        settings = {"max_tokens": 300, **({"reasoning_effort": plan.reasoning[model]} if model in plan.reasoning else {})}
        started = time.perf_counter()
        try:
            result = call(model, prompt, **settings)
            rows.append({"model": model, "ok": True, "latency_seconds": round(result.latency_seconds, 3),
                         "completion_tokens": result.completion_tokens, "chars": len(result.output)})
        except Exception as exc:  # recorded; the caller decides
            rows.append({"model": model, "ok": False, "error": f"{type(exc).__name__}: {str(exc)[:200]}",
                         "latency_seconds": round(time.perf_counter() - started, 3)})
    return rows


# ---------------------------------------------------------------- serving.md


def write_serving_md(path: Path, plan: ServingPlan, receipt: Mapping, *, sdk: str = SDK_VERSION,
                     extra: str = "") -> None:
    """The serving record V2.5 asks for: target, template, pinned base, adapter IDs and API versions."""
    state = receipt.get("target_state") or {}
    teardown = receipt.get("teardown") or {}
    lines = [
        f"# Serving record: {plan.target}", "",
        f"Owner task: {plan.owner_task}. Written {stamp()} by `harness/fsi_ft/managed.py`.", "",
        "| Field | Value |", "|---|---|",
        f"| Target deployment | `{plan.target}` (call this name for the untuned base) |",
        f"| Deployment template | `{plan.template}` |",
        f"| Template served | `{state.get('deploymentTemplate') or 'not observed'}` |",
        f"| Pinned base model | `{plan.base_model}` |",
        f"| Version upgrade option | `{state.get('versionUpgradeOption') or plan.target_body()['properties']['versionUpgradeOption']}` |",
        f"| Accelerator and SKU | {plan.accelerator}, {plan.sku}, capacity {plan.capacity} ({plan.gpus} GPUs) |",
        f"| Management route | {receipt.get('route')} (api-version `{receipt.get('api_version')}`) |",
        f"| SDK | `azure-mgmt-cognitiveservices {sdk}`, which pins `{SDK_API_VERSION}`; REST fallback `{REST_API_VERSION}` |",
        "| Inference route | `POST {account-endpoint}/openai/v1/chat/completions`, `model` = deployment name, Entra token |",
        f"| Created, ready, delete-by | {receipt.get('create_requested_at')}, {receipt.get('target_ready_at')}, {receipt.get('delete_by')} |",
        f"| Target deleted (confirmed) | {(teardown.get('target') or {}).get('confirmed_absent_at') or (teardown.get('target') or {}).get('already_absent_at') or 'not yet'} |",
        "", "## Adapters", "", "| Adapter deployment | Source model | Source model ID | Ready | Deleted (confirmed) |",
        "|---|---|---|---|---|",
    ]
    for adapter in plan.adapters:
        entry = (receipt.get("adapters") or {}).get(adapter.name, {})
        gone = (teardown.get("adapters") or {}).get(adapter.name, {})
        lines.append(f"| `{adapter.name}` | `{adapter.model}` v{adapter.version} | "
                     f"`azureai://accounts/<account>/projects/<project>/models/{adapter.model}/versions/{adapter.version}` | "
                     f"{entry.get('ready_at') or 'no'} | {gone.get('confirmed_absent_at') or gone.get('already_absent_at') or 'not yet'} |")
    orphans, refused = receipt.get("possible_orphans") or {}, receipt.get("teardown_refused") or {}
    if orphans or refused:
        lines += ["", "## Manual cleanup", "", f"Receipt status: `{receipt.get('status')}`.", "",
                  *(f"- `{name}`: create outcome unknown, {o.get('observed')} at {o.get('checked_at')}."
                    for name, o in orphans.items()),
                  *([f"- Teardown refused: {refused.get('reason')}"] if refused else []),
                  "", "Follow the manual check in evidence/v2/hc2/README.md."]
    lines += ["", extra.rstrip(), ""] if extra else [""]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


# ---------------------------------------------------------------- CLI


def _settings():
    from .config import Settings
    return Settings.load(ROOT / ".env")


def _credential(settings: Any):
    from azure.identity import AzureCliCredential
    return AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120)


def list_project_models(settings: Any, credential: Any) -> list[dict]:
    """GET {project}/models?api-version=v1, all pages. Only the ai.azure.com scope works here (V2.6)."""
    import httpx
    token = credential.get_token(INFERENCE_SCOPE).token
    url, items = f"{settings.project_endpoint.rstrip('/')}/models?api-version=v1", []
    with httpx.Client(timeout=60) as http:
        for _ in range(20):
            response = http.get(url, headers={"Authorization": f"Bearer {token}"})
            response.raise_for_status()
            body = response.json()
            items += body.get("data") or body.get("value") or []
            url = body.get("nextLink") or body.get("next_link")
            if not url:
                break
    return items


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["plan", "status", "teardown", "guard"])
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--route", choices=["sdk", "rest"], default="sdk")
    args = parser.parse_args(argv)
    plan = ServingPlan.load(args.plan)
    if args.action == "plan":
        print(json.dumps({"target_body": plan.target_body(), "estimate_usd": plan.estimate_usd(),
                          "max_usd": plan.max_usd, "adapters": [asdict(a) for a in plan.adapters]}, indent=2))
        return 0
    settings = _settings()
    serving = ManagedServing(make_backend(settings, _credential(settings), args.route), plan, settings, args.receipt,
                             registry=ROOT / "evidence/RESOURCES.md")
    if args.action == "status":
        print(json.dumps(sanitized(status(serving), settings), indent=2))
    elif args.action == "guard":
        result = guard(serving, args.receipt)
        print(json.dumps(result, indent=2))
        return 1 if "manual_cleanup_required" in result else 0
    else:  # deleting is never billable, so it needs no approval
        try:
            print(json.dumps(serving.teardown(), indent=2))
        except OwnershipError as exc:
            print(json.dumps(refusal(serving.receipt, exc), indent=2))
            return 1
    return 0


def status(serving: ManagedServing) -> dict:
    """Read-only view for the manual check: each deployment's state, model, target and createdAt, beside the receipt's window."""
    def describe(resource: Mapping | None) -> dict | None:
        props = (resource or {}).get("properties") or {}
        return None if resource is None else {"state": state_of(resource), "created_at": created_at(resource),
                                              "model": props.get("model") or props.get("sourceModelId"),
                                              "target": target_of(resource)}
    plan, receipt = serving.plan, serving.receipt
    names = set(serving.adapters_on_target()) | {a.name for a in plan.adapters}
    window = {k: receipt.get(k) for k in ("create_requested_at", "create_accepted_at", "create_failed_at")}
    return {"target": {"name": plan.target, "live": describe(serving.backend.get_target(plan.target)), **window},
            "adapters": {name: {"live": describe(serving.backend.get_adapter(name)),
                                **{k: (receipt["adapters"].get(name) or {}).get(k) for k in window}}
                         for name in sorted(names)}}


def guard(serving: ManagedServing, receipt_path: Path, *, sleep: Callable[[float], None] = time.sleep,
          check_seconds: float = 60) -> dict:
    """Independent delete-by enforcement: tear down after delete_by unless the run already did.

    The run stops itself at delete_by; the guard waits a 10-minute grace so the two never delete at once.
    A refusal (a possible orphan or an unowned adapter) is returned for a person, not raised.
    A refused create owns nothing, so it returns "nothing owned" with no manual-cleanup signal.
    """
    while True:
        current = json.loads(receipt_path.read_text(encoding="utf-8")) if receipt_path.exists() else {}
        if current.get("status") == "deleted":
            return {"guard": "run already tore down", "at": stamp(serving.clock())}
        if current.get("status") == "nothing_owned":
            return {"guard": "nothing owned: the create was refused", "at": stamp(serving.clock())}
        deadline = current.get("delete_by")
        if deadline and serving.clock() >= datetime.fromisoformat(deadline) + timedelta(minutes=10):
            serving.receipt = current
            try:
                result = serving.teardown()
            except OwnershipError as exc:
                return {"guard": "manual cleanup required at delete_by", **refusal(serving.receipt, exc)}
            return {"guard": "nothing owned at delete_by" if "nothing_owned" in result else "deleted at delete_by",
                    "teardown": result}
        sleep(check_seconds)


if __name__ == "__main__":
    sys.exit(main())
