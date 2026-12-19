"""Injected-transport checks; no registry or deployment operations are performed."""
from copy import deepcopy
import json
import traceback

import pytest

from labs.hc4 import template_identity as identity


TEMPLATE = "openai--gpt-oss-120b--lora-64k-nvidia-2xh100"
URI = f"azureml://registries/azure-huggingface/deploymenttemplates/{TEMPLATE}/labels/latest"
SUBSCRIPTION = "00000000-0000-0000-0000-000000000000"


def properties():
    return {"name": TEMPLATE, "version": "5", "lora": {"enabled": True},
            "acceleratorMaps": [{"acceleratorType": "H100_80GB", "numberOfAcceleratorsPerModelInstance": 2}],
            "environmentVariables": {"AZ_VLLM_ENABLE_LORA": "true", "AZ_VLLM_MAX_MODEL_LEN": "65536"}}


class Transport:
    def __init__(self, body=None):
        self.calls = []
        self.discovery = {"primaryRegion": "westus", "subscriptionId": SUBSCRIPTION,
                          "resourceGroup": "private-registry-group"}
        self.body = body if body is not None else {"properties": properties(), "correlation": "response-only"}
        self.label_status = 200

    def __call__(self, url):
        self.calls.append(url)
        if len(self.calls) == 1:
            return 200, self.discovery
        return self.label_status, self.body


def resolve(transport=None, **kwargs):
    return identity.resolve_label(transport or Transport(), location="eastus2", template_uri=URI,
                                  expected_version="5", **kwargs)


def test_exact_existing_routes_use_discovery_and_never_infer_list_maximum():
    transport = Transport()
    receipt = resolve(transport)
    assert transport.calls == [
        "https://eastus2.api.azureml.ms/registrymanagement/v1.0/registries/azure-huggingface/discovery?api-version=v1.0",
        f"https://westus.api.azureml.ms/genericasset/v2.0/subscriptions/{SUBSCRIPTION}/resourceGroups/"
        f"private-registry-group/providers/Microsoft.MachineLearningServices/registries/azure-huggingface/"
        f"deploymenttemplates/{TEMPLATE}/labels/latest?api-version=2026-05-01-preview"]
    assert receipt["resolved_version"] == "5"
    assert receipt["resolution_source"] == "exact_registry_label_get"
    assert receipt["server_enforced_pin"] is False
    assert receipt["target_applied_version"] == "not_observed_by_this_registry_request"
    serialized = json.dumps(receipt)
    assert SUBSCRIPTION not in serialized
    assert "private-registry-group" not in serialized
    assert "response-only" not in serialized


def test_wrapper_changes_do_not_change_complete_properties_hash():
    first = resolve()
    body = {"properties": properties(), "correlation": "different", "time": "dynamic", "id": "private-resource-path"}
    second = resolve(Transport(body), expected_sha256=first["properties_sha256"])
    report = identity.compare(first, second, served_template=URI)
    assert report["status"] == "no_drift_observed"
    assert report["target_reports_numeric_version"] is False
    assert report["target_applied_version"] == "unreported"
    assert report["server_enforced_pin"] is False
    assert "between checks" in report["limitation"]


def test_unwrapped_properties_and_integer_version_are_supported_without_numeric_pin_claim():
    body = properties()
    body["version"] = 5
    first = resolve(Transport(body))
    second = resolve()
    assert first["properties_sha256"] == second["properties_sha256"]
    numeric_uri = URI.replace("/labels/latest", "/versions/5")
    result = identity.compare(first, second, served_template=numeric_uri)
    assert result["target_reports_numeric_version"] is True
    assert result["target_applied_version"] == "5"
    assert result["server_enforced_pin"] is False


def test_only_confirmed_top_level_audit_fields_are_excluded():
    original = properties()
    original.update(createdBy={"identity": "private-creator"}, createdTime="first-creation-time",
                    modifiedBy={"identity": "private-modifier"}, modifiedTime="first-modification-time")
    first = resolve(Transport(original))
    changed = deepcopy(original)
    changed.update(createdBy={"identity": "different-private-creator"}, createdTime="second-creation-time",
                   modifiedBy={"identity": "different-private-modifier"}, modifiedTime="second-modification-time")
    second = resolve(Transport(changed), expected_sha256=first["properties_sha256"])
    assert second["properties_sha256"] == first["properties_sha256"]
    assert "private-" not in json.dumps(first)
    changed["environmentVariables"]["modifiedTime"] = "serving-config-value"
    with pytest.raises(identity.TemplateIdentityError, match="template_properties_changed"):
        resolve(Transport(changed), expected_sha256=first["properties_sha256"])


@pytest.mark.parametrize("field", ["id", "environmentId", "engine", "requestSettings", "scoringPort"])
def test_all_non_audit_template_identity_and_runtime_properties_enter_hash(field):
    original = properties()
    first = resolve(Transport(original))
    changed = deepcopy(original)
    changed[field] = "changed-runtime-identity"
    with pytest.raises(identity.TemplateIdentityError, match="template_properties_changed") as caught:
        resolve(Transport(changed), expected_sha256=first["properties_sha256"])
    assert "changed-runtime-identity" not in json.dumps(caught.value.receipt)


@pytest.mark.parametrize("change", ["environment", "unknown_property", "lora_limit", "description"])
def test_same_version_property_drift_is_rejected(change):
    first = resolve()
    body = properties()
    if change == "environment":
        body["environmentVariables"]["AZ_VLLM_MAX_MODEL_LEN"] = "32768"
    elif change == "unknown_property":
        body["servingImageDigest"] = "new-immutable-image"
    elif change == "lora_limit":
        body["lora"]["maxAdapters"] = 4
    else:
        body["description"] = "Even a harmless properties change fails closed"
    with pytest.raises(identity.TemplateIdentityError, match="template_properties_changed") as caught:
        resolve(Transport({"properties": body}), expected_sha256=first["properties_sha256"])
    assert caught.value.receipt["resolved_version"] == "5"
    assert caught.value.receipt["status"] == "unverified"
    assert caught.value.receipt["properties_sha256"] != first["properties_sha256"]


@pytest.mark.parametrize("version", [None, "latest", "", False, 5.0, "5/anything"])
def test_missing_or_label_only_registry_version_is_unobservable(version):
    body = properties()
    body["version"] = version
    with pytest.raises(identity.TemplateIdentityError, match="label_numeric_version_unreported") as caught:
        resolve(Transport({"properties": body}))
    assert "resolved_version" not in caught.value.receipt


def test_numeric_version_mismatch_is_rejected_before_any_target_operation():
    body = properties()
    body["version"] = "6"
    with pytest.raises(identity.TemplateIdentityError, match="label_version_mismatch") as caught:
        resolve(Transport({"properties": body}))
    assert caught.value.receipt["resolved_version"] == "6"
    assert caught.value.receipt["expected_version"] == "5"


@pytest.mark.parametrize("key", ["lora", "acceleratorMaps", "environmentVariables"])
def test_version_only_or_incomplete_serving_body_cannot_establish_identity(key):
    body = properties()
    del body[key]
    with pytest.raises(identity.TemplateIdentityError, match="template_serving_properties_missing"):
        resolve(Transport({"properties": body}))


def test_error_receipt_never_exports_raw_service_text_or_discovery_identifiers():
    transport = Transport({"error": "sensitive-server-error-text", "requestHeaders": "sensitive-authorization-value"})
    transport.label_status = 400
    with pytest.raises(identity.TemplateIdentityError, match="label_unavailable") as caught:
        resolve(transport)
    serialized = json.dumps(caught.value.receipt) + str(caught.value)
    for private in ("sensitive-server-error-text", "sensitive-authorization-value", SUBSCRIPTION, "private-registry-group"):
        assert private not in serialized
    assert caught.value.receipt["label_status"] == 400


def test_transport_exception_text_is_sanitized():
    def fail(url):
        raise RuntimeError("private connection details")
    with pytest.raises(identity.TemplateIdentityError) as caught:
        resolve(fail)
    assert "private connection details" not in str(caught.value)
    assert "private connection details" not in "".join(traceback.format_exception(caught.value))
    assert caught.value.receipt["error_code"] == "discovery_transport_error"


@pytest.mark.parametrize("key", ["primaryRegion", "subscriptionId", "resourceGroup"])
def test_missing_discovery_identity_stops_before_template_read(key):
    transport = Transport()
    del transport.discovery[key]
    with pytest.raises(identity.TemplateIdentityError, match="discovery_identity_missing_or_invalid"):
        resolve(transport)
    assert len(transport.calls) == 1


@pytest.mark.parametrize("served", [None, "", URI.replace("/latest", "/different"), URI.replace("/labels/latest", "/versions/6")])
def test_mismatched_or_missing_target_echo_is_rejected(served):
    before, after = resolve(), resolve()
    with pytest.raises(ValueError, match="Target reported no matching"):
        identity.compare(before, after, served_template=served)


def test_independently_successful_observations_still_must_match():
    first = resolve()
    body = properties()
    body["environmentVariables"]["newOption"] = "newValue"
    second = resolve(Transport({"properties": body}))
    with pytest.raises(ValueError, match="changed between observations"):
        identity.compare(first, second, served_template=URI)


def test_tampered_receipt_cannot_satisfy_pre_post_comparison():
    first, second = resolve(), resolve()
    second["properties_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="intact successful"):
        identity.compare(first, second, served_template=URI)


def test_reversed_observations_cannot_claim_a_before_after_check():
    first, second = resolve(), resolve()
    with pytest.raises(ValueError, match="chronological"):
        identity.compare(second, first, served_template=URI)


@pytest.mark.parametrize("mode", ["same", "copy", "same_time"])
def test_postcheck_cannot_reuse_precheck_receipt(mode):
    first = resolve()
    if mode == "same":
        second = first
    elif mode == "copy":
        second = deepcopy(first)
    else:
        second = resolve()
        second["checked_at"] = first["checked_at"]
        second.pop("receipt_sha256")
        identity._seal(second)
    with pytest.raises(ValueError, match="distinct chronological"):
        identity.compare(first, second, served_template=URI)


def test_sanitized_observation_shape_cannot_carry_extra_private_fields():
    receipt = resolve()
    receipt["privateField"] = "private-value"
    receipt.pop("receipt_sha256")
    identity._seal(receipt)
    with pytest.raises(ValueError, match="intact successful"):
        identity.validate_observation(receipt)


def test_failure_receipt_cannot_satisfy_pre_post_comparison():
    first, second = resolve(), resolve()
    second["status"] = "unverified"
    with pytest.raises(ValueError, match="intact successful"):
        identity.compare(first, second, served_template=URI)


def test_template_name_mismatch_is_not_hidden_by_matching_version():
    body = properties()
    body["name"] = "different-template"
    with pytest.raises(identity.TemplateIdentityError, match="template_name_mismatch"):
        resolve(Transport({"properties": body}))


def test_nonfinite_properties_are_rejected():
    body = properties()
    body["someNumber"] = float("nan")
    with pytest.raises(identity.TemplateIdentityError, match="not_canonical_json"):
        resolve(Transport({"properties": body}))


def test_no_guessed_numeric_get_route_or_other_registry_is_used():
    for invalid_uri in (URI.replace("/labels/latest", "/versions/5"), URI.replace("azure-huggingface", "other-registry")):
        transport = Transport()
        with pytest.raises(ValueError, match="latest label URI"):
            identity.resolve_label(transport, location="eastus2", template_uri=invalid_uri, expected_version="5")
        assert not transport.calls
