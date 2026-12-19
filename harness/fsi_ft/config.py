"""Project-local configuration and Microsoft Entra authentication. No key auth."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

from azure.identity import DefaultAzureCredential
from dotenv import dotenv_values


@dataclass(frozen=True)
class Settings:
    project_endpoint: str
    openai_endpoint: str
    subscription_id: str
    tenant_id: str
    resource_group: str
    account_name: str
    project_name: str
    location: str
    frontier_deployment: str = ""
    azure_config_dir: str = ""
    api_version: str = "v1"
    arm_api_version: str = "2025-06-01"

    @classmethod
    def load(cls, env_file: str | Path = ".env") -> "Settings":
        """Read .env; explicit process environment takes precedence. Never read keys."""
        values = {**dotenv_values(env_file), **os.environ}
        names = {
            "project_endpoint": "FOUNDRY_PROJECT_ENDPOINT",
            "openai_endpoint": "AZURE_OPENAI_ENDPOINT",
            "subscription_id": "AZURE_SUBSCRIPTION_ID",
            "tenant_id": "AZURE_TENANT_ID",
            "resource_group": "AZURE_RESOURCE_GROUP",
            "account_name": "FOUNDRY_ACCOUNT_NAME",
            "project_name": "FOUNDRY_PROJECT_NAME",
            "location": "AZURE_LOCATION",
        }
        missing = [env for env in names.values() if not str(values.get(env) or "").strip() or "<" in str(values[env])]
        if missing:
            raise ValueError("Fill these .env values: " + ", ".join(missing))
        settings = cls(
            **{field: str(values[env]).strip() for field, env in names.items()},
            frontier_deployment=str(values.get("FRONTIER_DEPLOYMENT") or ""),
            azure_config_dir=str(values.get("AZURE_CONFIG_DIR") or ""),
            api_version=str(values.get("FOUNDRY_API_VERSION") or "v1"),
            arm_api_version=str(values.get("ARM_API_VERSION") or "2025-06-01"),
        )
        for endpoint in (settings.project_endpoint, settings.openai_endpoint):
            parsed = urlparse(endpoint)
            if parsed.scheme != "https" or not parsed.hostname or parsed.username is not None or parsed.password is not None or parsed.query or parsed.fragment:
                raise ValueError("Endpoints must be HTTPS URLs without credentials, query or fragment")
        if settings.api_version != "v1":
            raise ValueError("This harness uses FOUNDRY_API_VERSION=v1")
        return settings

    @property
    def account_resource_id(self) -> str:
        return (f"/subscriptions/{self.subscription_id}/resourceGroups/{self.resource_group}"
                f"/providers/Microsoft.CognitiveServices/accounts/{self.account_name}")


def get_credential(settings: Settings) -> DefaultAzureCredential:
    """DefaultAzureCredential uses the chosen CLI cache without changing its account."""
    if settings.azure_config_dir:
        # AzureCliCredential invokes az in this environment, which honours this path.
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    os.environ["AZURE_TENANT_ID"] = settings.tenant_id
    return DefaultAzureCredential(
        exclude_interactive_browser_credential=True,
        exclude_visual_studio_code_credential=True,
        exclude_shared_token_cache_credential=True,
        exclude_broker_credential=True,
        process_timeout=30,
    )


def load_settings(env_file: str | Path = ".env") -> Settings:
    return Settings.load(env_file)
