"""Observe a registry template label without claiming a server-enforced pin.

The injected ``get(url) -> (status, JSON body)`` uses the discovery and exact
deployment-template label routes already exercised by ``hc1_checks.templates``.
This module owns no transport, credentials, mutations or file writes. It never
infers label resolution from a list's highest version. Receipts contain public
template names and hashes, never discovery identifiers or raw service bodies.
"""
from __future__ import annotations

from datetime import UTC, datetime
import hashlib
import json
import re
from urllib.parse import quote


REGISTRY_API = "2026-05-01-preview"
HASH_POLICY = "canonical-json-properties-except-audit-v1"
AUDIT_FIELDS = frozenset({"createdBy", "createdTime", "modifiedBy", "modifiedTime"})
LIMITATION = ("Registry label observations are not an atomic deployment pin. "
              "The label can change between checks or between a check and target creation. "
              "A target that echoes the label does not reveal its applied numeric template version.")


def _hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _seal(value):
    value["receipt_sha256"] = _hash(value)
    return value


class TemplateIdentityError(ValueError):
    """Fail-closed result with a safe receipt; raw service text is not exposed."""

    def __init__(self, code, receipt):
        self.receipt = _seal({**receipt, "status": "unverified", "error_code": code})
        super().__init__("Template identity check failed: " + code)


def _fail(code, receipt):
    raise TemplateIdentityError(code, receipt) from None


def _template(uri):
    # Only the registry and label used by the verified HC-1 route are accepted.
    pattern = r"azureml://registries/(azure-huggingface)/deploymenttemplates/([a-z0-9][a-z0-9-]*)/labels/(latest)"
    match = re.fullmatch(pattern, uri) if isinstance(uri, str) else None
    if not match:
        raise ValueError("Expected a public azure-huggingface deployment-template latest label URI")
    return match.groups()


def _version(value):
    if type(value) is int and value > 0:
        return str(value)
    if isinstance(value, str) and re.fullmatch(r"[1-9][0-9]*", value):
        return value
    return None


def _request(get, url, stage, receipt):
    try:
        answer = get(url)
    except Exception:
        _fail(stage + "_transport_error", receipt)
    if not isinstance(answer, tuple) or len(answer) != 2:
        _fail(stage + "_invalid_response", receipt)
    status, body = answer
    if type(status) is not int or not 100 <= status <= 599:
        _fail(stage + "_invalid_status", receipt)
    receipt[stage + "_status"] = status
    if status != 200 or not isinstance(body, dict):
        _fail(stage + "_unavailable", receipt)
    return body


def resolve_label(get, *, location, template_uri, expected_version, expected_sha256=None):
    """Resolve the exact label GET and hash its complete template properties.

    ``expected_sha256`` is optional on the initial observation and required by
    the caller on later checks to compare against the frozen initial identity.
    Envelope fields such as correlation IDs do not enter the stable hash. The
    four top-level audit fields observed in the registry response are excluded.
    Every other property, including unknown additions, does enter it: even
    harmless non-audit changes fail closed rather than being silently discarded.
    """
    registry, template, label = _template(template_uri)
    if not isinstance(location, str) or not re.fullmatch(r"[a-z][a-z0-9-]*", location):
        raise ValueError("Expected a region name")
    version = _version(expected_version)
    if version is None:
        raise ValueError("Expected template version must be numeric")
    if expected_sha256 is not None and not re.fullmatch(r"[0-9a-f]{64}", str(expected_sha256)):
        raise ValueError("Expected properties hash must be SHA-256")
    receipt = {"schema_version": 1, "checked_at": datetime.now(UTC).isoformat(),
               "template_uri": template_uri, "registry": registry, "template_name": template,
               "label": label, "expected_version": version, "api_version": REGISTRY_API,
               "hash_policy": HASH_POLICY, "server_enforced_pin": False, "limitation": LIMITATION}
    discovery_url = (f"https://{location}.api.azureml.ms/registrymanagement/v1.0/registries/"
                     f"{registry}/discovery?api-version=v1.0")
    discovery = _request(get, discovery_url, "discovery", receipt)
    # These values are discovered, never guessed or exported in the receipt.
    region, subscription, group = (discovery.get(key) for key in ("primaryRegion", "subscriptionId", "resourceGroup"))
    if (not isinstance(region, str) or not re.fullmatch(r"[a-z][a-z0-9-]*", region)
            or not isinstance(subscription, str)
            or not re.fullmatch(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", subscription)
            or not isinstance(group, str) or not group or len(group) > 90):
        _fail("discovery_identity_missing_or_invalid", receipt)
    root = (f"https://{region}.api.azureml.ms/genericasset/v2.0/subscriptions/{subscription}/"
            f"resourceGroups/{quote(group, safe='')}/providers/Microsoft.MachineLearningServices/registries/{registry}")
    body = _request(get, f"{root}/deploymenttemplates/{template}/labels/{label}?api-version={REGISTRY_API}",
                    "label", receipt)
    properties = body.get("properties", body)
    if not isinstance(properties, dict):
        _fail("template_properties_missing", receipt)
    resolved = _version(properties.get("version"))
    if resolved is None:
        _fail("label_numeric_version_unreported", receipt)
    receipt["resolved_version"] = resolved
    if resolved != version:
        _fail("label_version_mismatch", receipt)
    if "name" in properties and properties["name"] != template:
        _fail("template_name_mismatch", receipt)
    if (not isinstance(properties.get("lora"), dict) or properties["lora"].get("enabled") is not True
            or not isinstance(properties.get("acceleratorMaps"), list) or not properties["acceleratorMaps"]
            or not isinstance(properties.get("environmentVariables"), dict) or not properties["environmentVariables"]):
        _fail("template_serving_properties_missing", receipt)
    # Only the four observed top-level audit fields are excluded. Nested values
    # are untouched. IDs/environment references are important to identity and
    # enter the hash, but their raw contents never enter the returned receipt.
    stable = {key: value for key, value in properties.items() if key not in AUDIT_FIELDS}
    stable["version"] = resolved
    try:
        digest = _hash(stable)
    except (ValueError, TypeError):
        _fail("template_properties_not_canonical_json", receipt)
    receipt["properties_sha256"] = digest
    if expected_sha256 is not None and digest != expected_sha256:
        _fail("template_properties_changed", receipt)
    receipt.update(status="observed", resolution_source="exact_registry_label_get",
                   target_applied_version="not_observed_by_this_registry_request")
    return _seal(receipt)


def validate_observation(receipt):
    """Validate one successful receipt's integrity and its strict safe shape."""
    keys = {"schema_version", "checked_at", "template_uri", "registry", "template_name", "label",
            "expected_version", "api_version", "hash_policy", "server_enforced_pin", "limitation",
            "discovery_status", "label_status", "resolved_version", "properties_sha256", "status",
            "resolution_source", "target_applied_version", "receipt_sha256"}
    if (not isinstance(receipt, dict) or set(receipt) != keys or receipt.get("status") != "observed"
            or receipt.get("receipt_sha256") != _hash({k: v for k, v in receipt.items() if k != "receipt_sha256"})
            or receipt.get("resolution_source") != "exact_registry_label_get"
            or receipt.get("api_version") != REGISTRY_API or receipt.get("hash_policy") != HASH_POLICY
            or _version(receipt.get("resolved_version")) is None
            or receipt.get("resolved_version") != receipt.get("expected_version")
            or not re.fullmatch(r"[0-9a-f]{64}", str(receipt.get("properties_sha256")))
            or receipt.get("schema_version") != 1 or receipt.get("discovery_status") != 200
            or receipt.get("label_status") != 200 or receipt.get("server_enforced_pin") is not False
            or receipt.get("limitation") != LIMITATION
            or receipt.get("target_applied_version") != "not_observed_by_this_registry_request"):
        raise ValueError("Expected an intact successful label observation")
    registry, template, label = _template(receipt["template_uri"])
    if (receipt["registry"], receipt["template_name"], receipt["label"]) != (registry, template, label):
        raise ValueError("Observation public template identity differs")
    try:
        checked_at = datetime.fromisoformat(receipt["checked_at"])
    except (TypeError, ValueError):
        raise ValueError("Observation timestamp is invalid") from None
    if checked_at.tzinfo is None:
        raise ValueError("Observation timestamp needs a timezone")
    return receipt


def compare(before, after, *, served_template):
    """Check two distinct observations and the target report, without pin claims."""
    for receipt in (before, after):
        validate_observation(receipt)
    keys = ("template_uri", "resolved_version", "properties_sha256", "api_version", "hash_policy")
    if any(before[key] != after[key] for key in keys):
        raise ValueError("Template identity changed between observations")
    label_uri = before["template_uri"]
    _template(label_uri)
    try:
        earlier, later = (datetime.fromisoformat(receipt["checked_at"]) for receipt in (before, after))
        ordered = earlier.tzinfo is not None and later.tzinfo is not None and earlier < later
    except (ValueError, TypeError, KeyError):
        ordered = False
    if not ordered or before["receipt_sha256"] == after["receipt_sha256"]:
        raise ValueError("Expected distinct chronological before and after observations")
    version_uri = label_uri.rsplit("/labels/", 1)[0] + "/versions/" + before["resolved_version"]
    if not isinstance(served_template, str) or served_template not in {label_uri, version_uri}:
        raise ValueError("Target reported no matching template label or numeric version")
    return _seal({"status": "no_drift_observed", "before_sha256": before["receipt_sha256"],
                  "after_sha256": after["receipt_sha256"], "properties_sha256": before["properties_sha256"],
                  "registry_resolved_version": before["resolved_version"], "template_uri": label_uri,
                  "target_reported_template": served_template,
                  "target_reports_numeric_version": served_template == version_uri,
                  "target_applied_version": before["resolved_version"] if served_template == version_uri else "unreported",
                  "server_enforced_pin": False, "limitation": LIMITATION})
