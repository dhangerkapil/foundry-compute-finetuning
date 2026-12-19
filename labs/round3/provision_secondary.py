"""Provision Q80's additional test-subscription training account without admitting training.

Run as a mapped-environment BuildCoordinator durable job. Private resource names,
IDs and endpoints stay in the ignored environment file. Public receipts use
one resource alias and SHA-256 identities. No Azure profile is modified.
"""
from __future__ import annotations

import argparse
from dataclasses import replace
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import uuid
from urllib.parse import urlsplit

from dotenv import dotenv_values
from fsi_ft.config import Settings
from labs.lab00.run_cloud import enabled, save, stamp

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "evidence/round3/secondary-capacity"
API = "2025-06-01"
ALIAS = "round3-training-secondary"
TAGS = {"workshop": "fsi-ft", "ownerTask": "T83", "purpose": "round3-bs1-q80"}
ROLE_ALLOWLIST = {"Cognitive Services OpenAI Contributor", "Cognitive Services OpenAI User",
                  "Azure AI User", "Azure AI Developer", "Azure AI Owner", "Azure AI Account Owner",
                  "Foundry User", "Foundry Owner", "Foundry Account Owner"}
PRIVATE_REQUESTS = ROOT / "outputs/round3-secondary-requests"


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def redact(value, contexts):
    text = str(value)
    values = set()
    for context in contexts:
        values.update(str(v) for v in vars(context).values() if isinstance(v, str) and v)
        values.add(context.account_resource_id)
    for value in sorted(values, key=len, reverse=True):
        # Do not redact common region/API strings, which carry useful evidence.
        if len(value) > 10:
            text = text.replace(value, "[REDACTED]")
    text = re.sub(r"[A-Fa-f0-9]{8}(?:-[A-Fa-f0-9]{4}){3}-[A-Fa-f0-9]{12}", "[REDACTED ID]", text)
    text = re.sub(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", "[REDACTED EMAIL]", text, flags=re.I)
    text = re.sub(r"https?://[^\s\"'<>]+", "[REDACTED URL]", text)
    return text


class OperationError(RuntimeError):
    def __init__(self, operation, code, message):
        super().__init__(operation)
        self.operation, self.code, self.message = operation, code, message


def context(env_path):
    if env_path.resolve() != (ROOT / ".env.round3-secondary").resolve():
        raise ValueError("Only the designated private secondary environment file is supported")
    if subprocess.run(["git", "check-ignore", "--quiet", str(env_path)], cwd=ROOT).returncode:
        raise ValueError("Private secondary environment file must be git-ignored")
    primary = Settings.load(ROOT / ".env")
    if not os.environ.get("AZURE_CONFIG_DIR"):
        raise ValueError("Provisioning requires the project's inherited Azure CLI profile")
    values = dict(dotenv_values(env_path))
    if (values.get("AZURE_SUBSCRIPTION_ID") != primary.subscription_id
            or values.get("AZURE_TENANT_ID") != primary.tenant_id
            or values.get("AZURE_RESOURCE_GROUP") != primary.resource_group
            or values.get("AZURE_LOCATION") != "eastus2" or primary.location != "eastus2"
            or values.get("CAPACITY_ALIAS") != ALIAS
            or values.get("FOUNDRY_ACCOUNT_NAME") == primary.account_name):
        raise ValueError("Secondary capacity must stay in this project's primary test-subscription context")
    for key in ("FOUNDRY_ACCOUNT_NAME", "FOUNDRY_PROJECT_NAME"):
        if not re.fullmatch(r"fsi-[a-z0-9-]{5,50}", str(values.get(key, ""))):
            raise ValueError("Secondary resource names require the workshop namespace")
    target = replace(primary, account_name=values["FOUNDRY_ACCOUNT_NAME"], project_name=values["FOUNDRY_PROJECT_NAME"],
                     project_endpoint=values.get("FOUNDRY_PROJECT_ENDPOINT") or "",
                     openai_endpoint=values.get("AZURE_OPENAI_ENDPOINT") or "", frontier_deployment="")
    return primary, target, values


class Runner:
    def __init__(self, primary, target, receipt):
        self.primary, self.target, self.receipt = primary, target, receipt
        self.az = shutil.which("az")
        if not self.az:
            raise ValueError("Azure CLI is unavailable")
        self.launcher = [self.az]

    def command(self, operation, arguments, *, missing=False, mutation=False, input_text=None):
        enabled(ROOT)
        note = {"operation": operation, "started_at": stamp(), "mutation": mutation, "status": "dispatching"}
        self.receipt["operations"].append(note)
        persist(self.receipt)
        try:
            result = subprocess.run([*self.launcher, *arguments, "--only-show-errors"], capture_output=True, text=True,
                                    encoding="utf-8", errors="replace", timeout=240, cwd=ROOT, input=input_text)
        except subprocess.TimeoutExpired:
            note.update(status="unknown_outcome" if mutation else "timeout", finished_at=stamp())
            persist(self.receipt)
            raise OperationError(operation, "TimeoutExpired", "The CLI exceeded its 240-second bound; reconcile exact resource before any write retry") from None
        if result.returncode:
            if missing and ("ResourceNotFound" in result.stderr or "(404)" in result.stderr or "(NotFound)" in result.stderr):
                note.update(status="not_found", finished_at=stamp())
                persist(self.receipt)
                return None
            match = re.search(r"(?:Code:\s*|ERROR:\s*\()([A-Za-z0-9_.-]+)", result.stderr)
            code = match[1] if match else "AzureCliError"
            note.update(status="failed", finished_at=stamp(), error_code=code,
                        error=redact(result.stderr, (self.primary, self.target)))
            persist(self.receipt)
            raise OperationError(operation, code, note["error"])
        note.update(status="completed", finished_at=stamp())
        persist(self.receipt)
        if not result.stdout.strip():
            return None
        return json.loads(result.stdout)

    def arm(self, operation, method, resource_id, *, body=None, missing=False, mutation=False, api=API):
        url = "https://management.azure.com" + resource_id + "?api-version=" + api
        args = ["rest", "--method", method, "--url", url, "--subscription", self.primary.subscription_id]
        temporary = None
        try:
            if body is not None:
                if method.lower() == "get":
                    raise ValueError("ARM GET requests cannot carry a request body")
                PRIVATE_REQUESTS.mkdir(parents=True, exist_ok=True)
                if subprocess.run(["git", "check-ignore", "--quiet", str(PRIVATE_REQUESTS / "request.json")], cwd=ROOT).returncode:
                    raise ValueError("Transient request directory must be git-ignored")
                # Use the harness's Windows-safe @file transport. The private
                # request is not retained and its name contains no identity.
                with tempfile.NamedTemporaryFile(mode="w", suffix=".json", encoding="utf-8",
                                                 dir=PRIVATE_REQUESTS, delete=False) as handle:
                    temporary = Path(handle.name)
                    json.dump(body, handle)
                args += ["--body", "@" + str(temporary), "--headers", "Content-Type=application/json"]
            return self.command(operation, args, missing=missing, mutation=mutation)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)


def persist(receipt):
    save(PUBLIC / "provisioning.json", receipt)


def properties(account):
    value = account.get("properties", {})
    network = value.get("networkAcls") or {}
    return {"kind": account.get("kind"), "sku": account.get("sku", {}).get("name"),
        "location": account.get("location"), "provisioning_state": value.get("provisioningState"),
        "disable_local_auth": value.get("disableLocalAuth"), "allow_project_management": value.get("allowProjectManagement"),
        "public_network_access": value.get("publicNetworkAccess"), "identity_type": (account.get("identity") or {}).get("type"),
        "network_default_action": network.get("defaultAction"),
        "virtual_network_rule_count": len(network.get("virtualNetworkRules") or []),
        "ip_rule_count": len(network.get("ipRules") or [])}


def openai_v1_endpoint(endpoint):
    parts = urlsplit(endpoint)
    if (parts.scheme != "https" or not parts.hostname or parts.username or parts.password
            or parts.query or parts.fragment):
        raise ValueError("The service-supplied OpenAI endpoint is not a plain HTTPS URL")
    path = parts.path.rstrip("/")
    if path == "/openai/v1":
        return endpoint.rstrip("/")
    if path == "/openai":
        return endpoint.rstrip("/") + "/v1"
    if not path:
        return endpoint.rstrip("/") + "/openai/v1"
    raise ValueError("Service-supplied OpenAI endpoint has an unrecognized API path")


def verify_owned(account, target, *, project=False):
    expected = target.account_resource_id + ("/projects/" + target.project_name if project else "")
    if (str(account.get("id", "")).casefold() != expected.casefold()
            or any(account.get("tags", {}).get(key) != value for key, value in TAGS.items())):
        raise ValueError("Existing resource is not this exact Q80-owned resource; no write permitted")
    return account


def inspect(primary, target, runner):
    sub = runner.command("verify-primary-context", ["account", "show", "--subscription", primary.subscription_id])
    if sub.get("tenantId") != primary.tenant_id or sub.get("id") != primary.subscription_id or sub.get("state") != "Enabled":
        raise ValueError("CLI identity differs from the mapped primary environment")
    source = runner.arm("inspect-primary-account", "get", primary.account_resource_id)
    project = runner.arm("inspect-primary-project", "get", primary.account_resource_id + "/projects/" + primary.project_name)
    runner.receipt["primary_setup"] = properties(source)
    runner.receipt["primary_project_setup"] = {"type": project.get("type"), "identity_type": (project.get("identity") or {}).get("type"),
        "provisioning_state": project.get("properties", {}).get("provisioningState")}
    persist(runner.receipt)
    principal = runner.command("inspect-signed-in-principal", ["rest", "--method", "get",
        "--url", "https://graph.microsoft.com/v1.0/me?$select=id", "--resource", "https://graph.microsoft.com/",
        "--subscription", primary.subscription_id])
    principal_id = principal.get("id")
    if not re.fullmatch(r"[A-Fa-f0-9-]{36}", str(principal_id)):
        raise ValueError("The mapped admin principal could not be identified")
    roles = runner.command("inspect-primary-admin-roles", ["role", "assignment", "list", "--assignee", principal_id,
        "--scope", primary.account_resource_id, "--include-inherited", "--subscription", primary.subscription_id])
    copy_roles = sorted({row["roleDefinitionName"] for row in roles
                         if row.get("principalId", "").casefold() == principal_id.casefold()
                         and row.get("roleDefinitionName") in ROLE_ALLOWLIST})
    live = runner.arm("check-secondary-account", "get", target.account_resource_id, missing=True)
    if live is not None:
        verify_owned(live, target)
    runner.receipt["primary_setup"] = properties(source)
    runner.receipt["primary_project_setup"] = {"type": project.get("type"), "identity_type": project.get("identity", {}).get("type"),
        "provisioning_state": project.get("properties", {}).get("provisioningState")}
    runner.receipt["admin_data_roles_to_reuse"] = copy_roles
    runner.receipt["primary_admin_role_names"] = sorted({row.get("roleDefinitionName", "") for row in roles})
    runner.receipt["primary_endpoint_keys"] = {
        "account": sorted(set(source.get("properties", {}).get("endpoints", {})) &
                          {"AI Foundry API", "OpenAI Language Model Instance API", "OpenAI API", "Azure OpenAI API"}),
        "project": sorted(set(project.get("properties", {}).get("endpoints", {})) & {"AI Foundry API"})}
    runner.receipt["secondary_exists"] = live is not None
    persist(runner.receipt)
    return source, project, principal_id, copy_roles, live


def poll(runner, operation, resource_id, target, *, project=False):
    until = time.monotonic() + 900
    while time.monotonic() < until:
        observed = runner.arm(operation, "get", resource_id)
        verify_owned(observed, target, project=project)
        state = observed.get("properties", {}).get("provisioningState")
        if state == "Succeeded":
            return observed
        if state in {"Failed", "Canceled", "Cancelled"}:
            raise ValueError("Provisioning reached a terminal failure; resource retained for exact reconciliation")
        time.sleep(10)
    raise TimeoutError("Provisioning did not become ready in its fixed fifteen-minute observation window")


def provision(primary, target, values, env_path, runner, inspected):
    source, source_project, principal, roles, live = inspected
    setup = properties(source)
    if (setup["kind"] != "AIServices" or setup["sku"] != "S0" or setup["disable_local_auth"] is not True
            or setup["allow_project_management"] is not True or setup["public_network_access"] != "Enabled"
            or setup["identity_type"] != "SystemAssigned" or setup["virtual_network_rule_count"] or setup["ip_rule_count"]):
        raise ValueError("Primary setup needs an explicit reviewed mapping; network or identity references will not be copied blindly")
    if source_project.get("type", "").lower() != "microsoft.cognitiveservices/accounts/projects":
        raise ValueError("Primary project is not the supported child-project resource type")
    if not roles:
        raise ValueError("No allowlisted primary admin data role found to reproduce")
    tags = {**TAGS, "deleteBy": values["CAPACITY_DELETE_BY"]}
    if live is None:
        body = {"kind": "AIServices", "sku": {"name": "S0"}, "location": "eastus2", "identity": {"type": "SystemAssigned"},
            "tags": tags, "properties": {"customSubDomainName": target.account_name, "disableLocalAuth": True,
                "allowProjectManagement": True, "publicNetworkAccess": "Enabled"}}
        runner.arm("create-secondary-account", "put", target.account_resource_id, body=body, mutation=True)
    account = poll(runner, "observe-secondary-account", target.account_resource_id, target)
    observed = properties(account)
    if (observed["disable_local_auth"] is not True or observed["allow_project_management"] is not True
            or observed["location"] != "eastus2" or observed["kind"] != "AIServices" or observed["sku"] != "S0"):
        raise ValueError("Created secondary account does not have the requested Entra-only training setup")
    project_id = target.account_resource_id + "/projects/" + target.project_name
    project = runner.arm("check-secondary-project", "get", project_id, missing=True)
    if project is None:
        project_body = {"location": "eastus2", "identity": {"type": "SystemAssigned"}, "tags": tags,
            "properties": {"displayName": "Round 3 training capacity", "description": "Additional workshop training capacity, owner T83."}}
        runner.arm("create-secondary-project", "put", project_id, body=project_body, mutation=True)
    else:
        verify_owned(project, target, project=True)
    project = poll(runner, "observe-secondary-project", project_id, target, project=True)
    existing_roles = runner.command("check-secondary-admin-roles", ["role", "assignment", "list", "--assignee", principal,
        "--scope", target.account_resource_id, "--include-inherited", "--subscription", primary.subscription_id])
    assigned = {row.get("roleDefinitionName") for row in existing_roles
                if row.get("principalId", "").casefold() == principal.casefold()}
    for role in roles:
        if role not in assigned:
            assignment_name = str(uuid.uuid5(uuid.NAMESPACE_URL, target.account_resource_id + ":" + principal + ":" + role))
            runner.command("assign-secondary-admin-role", ["role", "assignment", "create", "--assignee-object-id", principal,
                "--assignee-principal-type", "User", "--role", role, "--scope", target.account_resource_id,
                "--name", assignment_name, "--subscription", primary.subscription_id], mutation=True)
    catalog = runner.arm("inspect-secondary-model-catalog", "get", target.account_resource_id + "/models")
    selected = [{"name": item.get("name"), "version": item.get("version"), "format": item.get("format"),
                 "capabilities": item.get("capabilities"), "skus": item.get("skus")}
                for item in catalog.get("value", []) if item.get("name") == "gpt-oss-20b"]
    deployments = runner.arm("verify-no-secondary-deployments", "get", target.account_resource_id + "/deployments")
    if deployments.get("value"):
        raise ValueError("Unexpected serving deployment exists on the new training resource")
    project_endpoints = project.get("properties", {}).get("endpoints", {})
    project_endpoint = project_endpoints.get("AI Foundry API") or project_endpoints.get("aiFoundryApi")
    endpoints = account.get("properties", {}).get("endpoints", {})
    openai_endpoint = (endpoints.get("OpenAI Language Model Instance API") or endpoints.get("OpenAI API")
                       or endpoints.get("Azure OpenAI API"))
    if not project_endpoint or not openai_endpoint:
        # Endpoints are service-supplied only. No guessed URL is persisted.
        runner.receipt["endpoint_keys"] = {"project": sorted(project_endpoints), "account": sorted(endpoints)}
        persist(runner.receipt)
        raise ValueError("Service response uses an unrecognized endpoint key; inspect sanitized keys before mapping")
    values.update(FOUNDRY_PROJECT_ENDPOINT=project_endpoint.rstrip("/"), AZURE_OPENAI_ENDPOINT=openai_v1_endpoint(openai_endpoint),
        SECONDARY_ACCOUNT_RESOURCE_ID=target.account_resource_id, SECONDARY_PROJECT_RESOURCE_ID=project_id)
    env_path.write_bytes(("# Q80 additional training capacity. Private values, never commit.\n" +
                          "".join(key + "=" + str(value) + "\n" for key, value in values.items())).encode("utf-8"))
    runner.receipt.update(status="provisioned", secondary_setup=observed, inherited_or_assigned_admin_roles=roles,
        project_provisioning_state=project.get("properties", {}).get("provisioningState"),
        model_catalog=selected, serving_deployment_count=0,
        readiness="Control-plane resource/project/Entra-role setup verified; training data-plane admission not attempted",
        private_environment_file=env_path.name)
    persist(runner.receipt)
    readiness = runner.command("verify-secondary-training-list", ["rest", "--method", "get",
        "--url", values["AZURE_OPENAI_ENDPOINT"] + "/fine_tuning/jobs?limit=1",
        "--resource", "https://cognitiveservices.azure.com/", "--subscription", primary.subscription_id])
    if not isinstance(readiness, dict) or not isinstance(readiness.get("data"), list):
        raise ValueError("Training list did not return the expected data collection")
    runner.receipt.update(training_list_get_verified=True, observed_training_job_count=len(readiness["data"]),
        readiness="Control-plane resource/project/Entra-role setup and GET-only training list verified; no training admission attempted")
    persist(runner.receipt)


def reconcile(primary, target, runner):
    """GET-only exact-target recovery after an interrupted provisioning attempt."""
    account = runner.arm("reconcile-secondary-account", "get", target.account_resource_id, missing=True)
    if account is not None:
        verify_owned(account, target)
    project = runner.arm("reconcile-secondary-project", "get",
                         target.account_resource_id + "/projects/" + target.project_name, missing=True)
    if project is not None:
        verify_owned(project, target, project=True)
    runner.receipt.update(status="reconciled_incomplete", secondary_exists=account is not None,
        secondary_setup=properties(account) if account is not None else None,
        secondary_project_exists=project is not None,
        project_provisioning_state=project.get("properties", {}).get("provisioningState") if project else None,
        reconciled_at=stamp(), readiness="GET-only exact-resource ownership reconciled; project/role/endpoint/readiness completion remains required")
    for kind, allowed in (("account", {"AI Foundry API", "OpenAI Language Model Instance API", "OpenAI API", "Azure OpenAI API"}),
                          ("project", {"AI Foundry API"})):
        if "primary_endpoint_keys" in runner.receipt:
            runner.receipt["primary_endpoint_keys"][kind] = sorted(set(runner.receipt["primary_endpoint_keys"].get(kind, [])) & allowed)
    persist(runner.receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("inspect", "provision", "reconcile"))
    args = parser.parse_args()
    enabled(ROOT)
    env_path = ROOT / ".env.round3-secondary"
    primary, target, values = context(env_path)
    receipt_path = PUBLIC / "provisioning.json"
    receipt = json.loads(receipt_path.read_bytes()) if receipt_path.exists() else {
        "task": "T83", "decision": "Q80", "resource_alias": ALIAS,
        "account_sha256": digest(target.account_resource_id), "created_at": stamp(), "operations": [],
        "delete_by": values["CAPACITY_DELETE_BY"], "tags": {**TAGS, "deleteBy": values["CAPACITY_DELETE_BY"]},
        "training_jobs_admitted": 0, "serving_deployments_created": 0,
        "cost": {"paid_inference_or_training_operations": 0, "operation_estimate_usd": 0,
                 "minimum_resource_fees": "UNVERIFIED; reconcile provider billing; no model hosting created"},
        "undo": "After T83 releases its jobs/models/files, delete the exact child project and account identified only in the private environment file.",
        "sources": ["https://learn.microsoft.com/azure/ai-services/multi-service-resource?pivots=azcli",
                    "https://learn.microsoft.com/azure/foundry/concepts/rbac-foundry",
                    "https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management"]}
    if receipt.get("account_sha256") != digest(target.account_resource_id) or receipt.get("decision") != "Q80":
        raise ValueError("Existing capacity receipt belongs to another target")
    runner = Runner(primary, target, receipt)
    receipt.update(status="inspecting", current_action=args.action)
    for key in ("error_type", "error_code", "error"):
        receipt.pop(key, None)
    persist(receipt)
    try:
        if args.action == "reconcile":
            reconcile(primary, target, runner)
        else:
            inspected = inspect(primary, target, runner)
            if args.action == "provision":
                provision(primary, target, values, env_path, runner, inspected)
            else:
                receipt["status"] = "inspected"
                persist(receipt)
    except BaseException as error:
        receipt.update(status="needs_reconciliation", error_type=type(error).__name__,
            error_code=getattr(error, "code", None),
            error=redact(getattr(error, "message", str(error)), (primary, target)))
        persist(receipt)
        print(json.dumps({"status": receipt["status"], "error_type": type(error).__name__, "error_code": receipt["error_code"]}))
        return 1
    print(json.dumps({"status": receipt["status"], "receipt": receipt_path.relative_to(ROOT).as_posix()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
