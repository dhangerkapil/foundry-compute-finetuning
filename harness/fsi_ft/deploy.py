"""ARM deployment operations through the signed-in Azure CLI.

Only deployments in the configured account can be touched. Creation never
replaces an existing deployment with a different model or SKU.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
from typing import Any, Callable
from urllib.parse import quote, urlsplit

SKUS = {"GlobalStandard", "DataZoneStandard", "Developer"}
WORKSHOP_TAG = {"workshop": "fsi-ft"}


class ArmError(RuntimeError):
    def __init__(self, message: str, *, not_found: bool = False, error_code: str | None = None):
        super().__init__(message)
        self.not_found = not_found
        self.error_code = error_code


class DeploymentExists(ValueError):
    """Creation refused before any request: the name belongs to a deployment
    with a different model, SKU or ownership tag. The caller does not own it."""


def _segment(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_.()-]+", value):
        raise ValueError("Invalid ARM resource path segment")
    return quote(value, safe="")


def account_path(settings: Any) -> str:
    return (f"/subscriptions/{_segment(settings.subscription_id)}"
            f"/resourceGroups/{_segment(settings.resource_group)}"
            f"/providers/Microsoft.CognitiveServices/accounts/{_segment(settings.account_name)}")


def _arm_error_code(stderr: str) -> str | None:
    """Read the top-level ARM code, never a word in an error's message.

    ``az rest`` can print the JSON response body or a formatted ``(Code)`` /
    ``Code: ...`` error. Unknown shapes fail closed instead of treating an
    account, resource group or subscription failure as deployment absence.
    """
    start = stderr.find("{")
    if start >= 0:
        try:
            payload, _ = json.JSONDecoder().raw_decode(stderr[start:])
        except json.JSONDecodeError:
            pass
        else:
            if isinstance(payload, dict):
                error = payload.get("error", payload)
                code = error.get("code") if isinstance(error, dict) else None
                return code if isinstance(code, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", code) else None
            return None
    for line in stderr.splitlines():
        match = re.match(r"\s*(?:ERROR:\s*)?(?:\(([A-Za-z][A-Za-z0-9]*)\)|Code:\s*([A-Za-z][A-Za-z0-9]*)\s*$)", line)
        if match:
            return match.group(1) or match.group(2)
    return None


def arm_request(settings: Any, method: str, path: str, *, body: dict[str, Any] | None = None,
                runner: Callable[..., Any] | None = None, timeout: float = 60) -> dict[str, Any]:
    """Call ARM without keys, shell interpolation or credential-bearing output."""
    if not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("timeout must be positive and finite")
    if method not in {"GET", "PUT", "DELETE"}:
        raise ValueError("Unsupported ARM method")
    base = account_path(settings)
    if path.startswith("https://"):
        parts = urlsplit(path)
        if parts.netloc != "management.azure.com" or not parts.path.startswith(base + "/"):
            raise ValueError("ARM pagination URL left the configured account")
        url = path
    else:
        if not (path == base or path.startswith(base + "/")):
            raise ValueError("ARM path left the configured account")
        url = f"https://management.azure.com{path}?api-version={settings.arm_api_version}"
    command = [shutil.which("az") or "az", "rest", "--method", method, "--url", url,
               "--subscription", settings.subscription_id, "--output", "json", "--only-show-errors"]
    environment = os.environ.copy()
    if settings.azure_config_dir:
        environment["AZURE_CONFIG_DIR"] = str(settings.azure_config_dir)
    temporary: str | None = None
    try:
        if body is not None:
            # Passing an @file keeps JSON out of the Windows .cmd quoting path.
            with tempfile.NamedTemporaryFile(mode="w", suffix=".json", encoding="utf-8", delete=False) as handle:
                json.dump(body, handle)
                temporary = handle.name
            command += ["--headers", "Content-Type=application/json", "--body", "@" + temporary]
        result = (runner or subprocess.run)(command, capture_output=True, text=True,
                                             env=environment, timeout=timeout, check=False)
        if result.returncode:
            stderr = result.stderr or ""
            deployment_prefix = base + "/deployments/"
            request_path = urlsplit(url).path
            is_deployment = (request_path.startswith(deployment_prefix) and
                             bool(request_path[len(deployment_prefix):]) and
                             "/" not in request_path[len(deployment_prefix):])
            error_code = _arm_error_code(stderr)
            missing = is_deployment and error_code == "DeploymentNotFound"
            raise ArmError("ARM request failed (resource not found)" if missing else
                           "ARM request failed; check sign-in, permissions, SKU and model availability",
                           not_found=missing, error_code=error_code)
        return json.loads(result.stdout) if result.stdout and result.stdout.strip() else {}
    finally:
        if temporary:
            Path(temporary).unlink(missing_ok=True)


def _deadline(timeout: float) -> float:
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("timeout must be positive and finite")
    return time.monotonic() + timeout


def _remaining(deadline: float) -> float:
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("Deployment lookup exceeded its timeout; absence is not confirmed")
    return remaining


def list_deployments(settings: Any, *, runner: Any = None, timeout: float = 60) -> list[dict[str, Any]]:
    """Read a complete, validated inventory within one timeout budget."""
    deadline = _deadline(timeout)
    collection = account_path(settings) + "/deployments"
    path = collection
    result = []
    visited = set()
    while path:
        if path in visited:
            raise RuntimeError("ARM returned a repeated pagination URL")
        visited.add(path)
        page = arm_request(settings, "GET", path, runner=runner, timeout=min(60, _remaining(deadline)))
        _remaining(deadline)
        if not isinstance(page, dict) or not isinstance(page.get("value"), list):
            raise ArmError("ARM deployment inventory has no valid value list; absence is not confirmed")
        for item in page["value"]:
            if not isinstance(item, dict) or not isinstance(item.get("name"), str):
                raise ArmError("ARM deployment inventory has an invalid item; absence is not confirmed")
            try:
                name = _segment(item["name"])
            except ValueError:
                raise ArmError("ARM deployment inventory has an invalid name; absence is not confirmed") from None
            if "id" in item and (not isinstance(item["id"], str) or
                                 item["id"].casefold() != (collection + "/" + name).casefold()):
                raise ArmError("ARM deployment inventory item left the configured account; absence is not confirmed")
            result.append(item)
        next_link = page.get("nextLink")
        if next_link is None or next_link == "":
            break
        if not isinstance(next_link, str):
            raise ArmError("ARM deployment inventory has an invalid nextLink; absence is not confirmed")
        parts = urlsplit(next_link)
        if (parts.scheme != "https" or parts.netloc != "management.azure.com" or
            parts.path != collection or parts.fragment):
            raise ArmError("ARM pagination URL left the configured deployment collection; absence is not confirmed")
        path = next_link
    return result


def get_deployment(settings: Any, name: str, *, runner: Any = None, timeout: float = 60) -> dict[str, Any]:
    deadline = _deadline(timeout)
    try:
        return arm_request(settings, "GET", account_path(settings) + "/deployments/" + _segment(name),
                           runner=runner, timeout=_remaining(deadline))
    except ArmError as error:
        # A generic child 404 also occurs when its parent is missing. Only a
        # successful inventory of that same account can disambiguate it.
        if error.error_code not in {"NotFound", "ResourceNotFound"}:
            raise
        try:
            inventory = list_deployments(settings, runner=runner, timeout=_remaining(deadline))
            _remaining(deadline)
        except (ArmError, RuntimeError, ValueError, TimeoutError, subprocess.TimeoutExpired) as confirmation_error:
            raise ArmError("Deployment absence could not be confirmed by its parent inventory",
                           error_code=error.error_code) from confirmation_error
        if any(item["name"].casefold() == name.casefold() for item in inventory):
            raise
        raise ArmError("Deployment not found (confirmed by complete parent inventory)",
                       not_found=True, error_code=error.error_code) from error


def _workshop_name(name: str) -> None:
    if not re.fullmatch(r"fsi-[a-z0-9]+-[a-z0-9-]+-[a-z0-9]+", name):
        raise ValueError("Use a deployment name fsi-<lab>-<purpose>-<short-id>")


def _timing(timeout: float, poll_interval: float) -> None:
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0
           for v in (timeout, poll_interval)):
        raise ValueError("timeout and poll_interval must be positive and finite")


def create_deployment(settings: Any, name: str, *, model: str = "gpt-oss-20b",
                      model_version: str | None = None, sku: str = "GlobalStandard",
                      capacity: int = 1, model_format: str = "OpenAI", wait: bool = True,
                      timeout: float = 600, poll_interval: float = 10,
                      runner: Any = None, on_created: Any = None) -> dict[str, Any]:
    _workshop_name(name)
    _timing(timeout, poll_interval)
    if sku not in SKUS:
        raise ValueError("sku must be GlobalStandard, DataZoneStandard or Developer")
    if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
        raise ValueError("capacity must be a positive integer")
    if not isinstance(model, str) or not model.strip() or not model_format:
        raise ValueError("model and model_format are required")
    if model_version is not None and (not isinstance(model_version, str) or not model_version.strip()):
        raise ValueError("model_version must be a nonempty string")
    model_spec = {"format": model_format, "name": model}
    if model_version:
        model_spec["version"] = model_version
    desired = {"sku": {"name": sku, "capacity": capacity}, "tags": dict(WORKSHOP_TAG),
               "properties": {"model": model_spec}}
    try:
        existing = get_deployment(settings, name, runner=runner)
    except ArmError as error:
        if not error.not_found:
            raise
    else:
        actual_model = existing.get("properties", {}).get("model", {})
        matches = (all(actual_model.get(k) == v for k, v in model_spec.items()) and
                   all(existing.get("sku", {}).get(k) == v for k, v in desired["sku"].items()) and
                   existing.get("tags", {}).get("workshop") == "fsi-ft")
        if not matches:
            raise DeploymentExists("Deployment already exists with a different model, SKU or ownership tag; choose a new name")
        if on_created:
            on_created(existing)
        return wait_for_deployment(settings, name, timeout=timeout, poll_interval=poll_interval, runner=runner) if wait else existing
    result = arm_request(settings, "PUT", account_path(settings) + "/deployments/" + _segment(name),
                         body=desired, runner=runner)
    if on_created:
        on_created({**result, "name": name})
    return wait_for_deployment(settings, name, timeout=timeout, poll_interval=poll_interval, runner=runner) if wait else result


def wait_for_deployment(settings: Any, name: str, *, timeout: float = 600,
                        poll_interval: float = 10, runner: Any = None) -> dict[str, Any]:
    _timing(timeout, poll_interval)
    deadline = time.monotonic() + timeout
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError(f"Deployment {name} is not ready; retain its name for cleanup")
        try:
            result = get_deployment(settings, name, runner=runner, timeout=min(60, remaining))
        except ArmError as error:
            if not error.not_found:
                raise
        else:
            state = result.get("properties", {}).get("provisioningState")
            if state == "Succeeded":
                return result
            if state in {"Failed", "Canceled", "Cancelled", "Deleted"}:
                raise RuntimeError(f"Deployment {name} entered terminal state {state}")
        time.sleep(min(poll_interval, max(0, deadline - time.monotonic())))


def delete_deployment(settings: Any, name: str, *, runner: Any = None,
                      wait: bool = True, timeout: float = 600, poll_interval: float = 10,
                      owned: Callable[[dict[str, Any]], bool] | None = None) -> dict[str, Any]:
    """Delete a workshop-tagged deployment. ``owned`` (optional) checks the
    same lookup the DELETE follows: a live deployment it rejects is left alone
    and reported as ``not_owned``."""
    _workshop_name(name)
    _timing(timeout, poll_interval)
    try:
        current = get_deployment(settings, name, runner=runner)
    except ArmError as error:
        if error.not_found:
            return {"name": name, "status": "already_absent"}
        raise
    if owned is not None and not owned(current):
        return {"name": name, "status": "not_owned"}
    if current.get("tags", {}).get("workshop") != "fsi-ft":
        raise ValueError("Refusing to delete a deployment without workshop=fsi-ft")
    arm_request(settings, "DELETE", account_path(settings) + "/deployments/" + _segment(name), runner=runner)
    if not wait:
        return {"name": name, "status": "deletion_requested"}
    deadline = time.monotonic() + timeout
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError(f"Deletion of {name} has not completed; check again before recording it as deleted")
        try:
            get_deployment(settings, name, runner=runner, timeout=min(60, remaining))
        except ArmError as error:
            if error.not_found:
                return {"name": name, "status": "deleted"}
            raise
        time.sleep(min(poll_interval, max(0, deadline - time.monotonic())))


def deploy_managed_compute(*args: Any, **kwargs: Any) -> None:
    """Explicit extension point: supply a verified GPU/template/adapter recipe."""
    raise NotImplementedError("Managed Compute requires a model-specific template, GPU quota and a separate lab recipe; see docs/HARNESS_API.md")


def delete_managed_compute(*args: Any, **kwargs: Any) -> None:
    raise NotImplementedError("Managed Compute cleanup must be supplied by the lab recipe that created it")
