"""Central configuration and credential resolution for all skills.

Design rules (see PROJECT_GROUNDING.md):
- Managed identity only in Azure (no keys/secrets). We use DefaultAzureCredential.
- Local runs default to SIMULATION mode so the catalog is demoable with zero Azure setup.
"""

from __future__ import annotations

import os
from enum import Enum
from functools import lru_cache

from pydantic import BaseModel


class RunMode(str, Enum):
    SIMULATION = "simulation"
    AZURE = "azure"


class Settings(BaseModel):
    run_mode: RunMode = RunMode.SIMULATION
    azure_region: str = "canadacentral"  # BC: keep data resident in Canada

    # Foundry
    foundry_project_endpoint: str | None = None
    foundry_model_deployment: str = "gpt-4o"

    # Grounding (Azure AI Search)
    azure_search_endpoint: str | None = None
    azure_search_index: str = "bcaan-grounding"

    # FHIR (AHDS / Fabric). Blank -> simulated in-memory store.
    fhir_base_url: str | None = None

    # Observability
    appinsights_connection_string: str | None = None

    @property
    def is_simulation(self) -> bool:
        return self.run_mode == RunMode.SIMULATION


@lru_cache(maxsize=1)
def _load_settings() -> Settings:
    return Settings(
        run_mode=RunMode(os.getenv("HCAI_RUN_MODE", "simulation")),
        azure_region=os.getenv("AZURE_REGION", "canadacentral"),
        foundry_project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT") or None,
        foundry_model_deployment=os.getenv("FOUNDRY_MODEL_DEPLOYMENT", "gpt-4o"),
        azure_search_endpoint=os.getenv("AZURE_SEARCH_ENDPOINT") or None,
        azure_search_index=os.getenv("AZURE_SEARCH_INDEX", "bcaan-grounding"),
        fhir_base_url=os.getenv("FHIR_BASE_URL") or None,
        appinsights_connection_string=os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING") or None,
    )


settings = _load_settings()


def get_credential():
    """Return a managed-identity credential for Azure calls.

    Never returns keys/secrets. In simulation mode callers should not need this.
    """
    from azure.identity import DefaultAzureCredential

    return DefaultAzureCredential(exclude_interactive_browser_credential=True)
