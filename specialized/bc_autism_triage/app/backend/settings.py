"""Backend configuration. Managed identity only in Azure (no keys)."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AppSettings:
    azure_openai_endpoint: str | None
    azure_openai_chat_deployment: str
    azure_openai_api_version: str
    # Operational data store. "cosmos" persists decisions + Q&A to Cosmos DB for NoSQL
    # (keyless, via managed identity). Anything else keeps the demo JSON-only.
    store_backend: str
    cosmos_endpoint: str | None
    cosmos_database: str
    # Legacy Postgres path (kept for the earlier customer-tenant story; optional).
    use_postgres: bool
    pg_host: str | None
    pg_database: str
    pg_user: str
    appinsights_connection_string: str | None

    @property
    def llm_configured(self) -> bool:
        return bool(self.azure_openai_endpoint)

    @property
    def cosmos_configured(self) -> bool:
        return self.store_backend == "cosmos" and bool(self.cosmos_endpoint)


def load_settings() -> AppSettings:
    return AppSettings(
        azure_openai_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT") or None,
        azure_openai_chat_deployment=os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4.1"),
        azure_openai_api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21"),
        store_backend=os.getenv("STORE_BACKEND", "json").lower(),
        cosmos_endpoint=os.getenv("COSMOS_ENDPOINT") or None,
        cosmos_database=os.getenv("COSMOS_DATABASE", "triage"),
        use_postgres=os.getenv("USE_POSTGRES", "0") == "1",
        pg_host=os.getenv("PGHOST") or None,
        pg_database=os.getenv("PGDATABASE", "triage"),
        pg_user=os.getenv("PGUSER", "pgadmin"),
        appinsights_connection_string=os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING") or None,
    )


settings = load_settings()
