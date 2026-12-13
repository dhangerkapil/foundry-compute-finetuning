"""Secondary access probes stay read-only, scoped and explicit about uncertainty."""
from types import SimpleNamespace
import json

import httpx
import pytest

from labs.lab04.probe_fallback import mapped_secondary, probe


ENV = {"role": "secondary", "tenant_id": "tenant-private", "subscription_id": "sub-private",
       "azure_config_dir": "C:/private-cli", "account": "private@example.test"}
ACCOUNT = "private-foundry"
ACCOUNT_ID = "/subscriptions/sub-private/resourceGroups/private-group/providers/Microsoft.CognitiveServices/accounts/" + ACCOUNT


class Credential:
    def get_token(self, scope, *, tenant_id):
        assert tenant_id == ENV["tenant_id"]
        assert scope == "https://management.azure.com/.default"
        return SimpleNamespace(token="fake-test-token")


def transport(*, failure=None, account_id=ACCOUNT_ID):
    def handler(request):
        assert request.method == "GET"
        assert request.url.host == "management.azure.com"
        assert request.url.path.startswith("/subscriptions/sub-private/")
        path = request.url.path
        if failure and path.endswith(failure):
            return httpx.Response(403, json={"error": {"code": "AuthorizationFailed", "message": ACCOUNT_ID}})
        if path.endswith("/resources"):
            assert request.url.params["$filter"] == "name eq '" + ACCOUNT + "'"
            rows = [{"name": ACCOUNT, "type": "Microsoft.CognitiveServices/accounts", "id": account_id}]
        elif path.endswith("/models"):
            rows = [{"name": "MAI-Code-1.1-Flash", "version": "2026-09-15", "format": "Microsoft",
                     "id": ACCOUNT_ID + "/models/irrelevant", "skus": [{"name": "GlobalStandard",
                     "usageName": "AIServices.GlobalStandard.MAI-Code-1.1-Flash-finetune"}]}]
        elif path.endswith("/usages"):
            rows = [{"name": {"value": "AIServices.GlobalStandard.MAI-Code-1.1-Flash-finetune"},
                     "currentValue": 0, "limit": 2000, "unit": "Count"}]
        else:
            rows = [{"name": "Microsoft.CognitiveServices/MAIExperimental", "properties": {"state": "NotRegistered"}}]
        return httpx.Response(200, json={"value": rows})
    return httpx.MockTransport(handler)


def test_secondary_probe_never_mutates_and_does_not_leak_connection_identifiers(monkeypatch):
    monkeypatch.setenv("AZURE_CONFIG_DIR", "primary-profile")
    result = probe(ENV, account=ACCOUNT, credential=Credential(), transport=transport())
    assert result["ok"]
    assert result["environment"] == "mapped_secondary"
    assert result["azure_mutations"] == 0 and result["paid_operations"] == 0
    assert result["summary"]["MAI-Code-2-Flash"]["account"]["visible"] is False
    assert result["summary"]["MAI-Code-1.1-Flash"]["account"]["deployable"] == "UNVERIFIED"
    serialized = json.dumps(result)
    for private in (*ENV.values(), ACCOUNT, "private-group"):
        if private != "secondary":
            assert private not in serialized


def test_catalog_denial_is_unknown_not_false_absence():
    result = probe(ENV, account=ACCOUNT, credential=Credential(), transport=transport(failure="/models"))
    assert not result["ok"]
    assert result["summary"]["MAI-Code-2-Flash"]["account"]["visible"] is None
    assert result["checks"]["account_models"]["pages"][0]["error_code"] == "AuthorizationFailed"


def test_discovered_account_cannot_escape_the_mapped_subscription():
    with pytest.raises(ValueError, match="left the selected"):
        probe(ENV, account=ACCOUNT, credential=Credential(),
              transport=transport(account_id=ACCOUNT_ID.replace("sub-private", "different-sub")))


def test_environment_map_must_identify_one_secondary():
    with pytest.raises(ValueError, match="unambiguous"):
        mapped_secondary({"environments": [ENV, dict(ENV)]})
    assert mapped_secondary({"environments": [ENV]}) == ENV
