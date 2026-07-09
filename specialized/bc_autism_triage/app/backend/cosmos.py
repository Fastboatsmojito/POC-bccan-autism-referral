"""Cosmos DB for NoSQL client (keyless / managed identity).

The account provisioned for this demo has local (key) auth disabled, so we authenticate
with Entra ID via ``DefaultAzureCredential`` — the same identity locally (``az login``) and
in Azure (the container app's managed identity). Data-plane access is granted through a
Cosmos SQL role assignment (see the deploy notes / seed script).

Everything here is best-effort: if Cosmos is not configured or not reachable, callers fall
back to the JSON seed data so the guided demo never fails.
"""

from __future__ import annotations

import threading
from typing import Any

from .settings import settings

_lock = threading.Lock()
_client: Any = None
_containers: dict[str, Any] = {}
_unavailable = False

CONTAINERS = ("cases", "decisions", "qa_log")
PARTITION_KEY = {"cases": "/id", "decisions": "/caseId", "qa_log": "/caseId"}


def _connect() -> Any:
    """Return a cached CosmosClient, or None if it cannot be created."""
    global _client, _unavailable
    if _client is not None:
        return _client
    if _unavailable or not settings.cosmos_configured:
        return None
    with _lock:
        if _client is not None:
            return _client
        try:
            from azure.cosmos import CosmosClient
            from azure.identity import DefaultAzureCredential

            credential = DefaultAzureCredential(exclude_interactive_browser_credential=True)
            _client = CosmosClient(settings.cosmos_endpoint, credential=credential)
        except Exception:  # noqa: BLE001 - never fail the app on connection issues
            _unavailable = True
            _client = None
        return _client


def get_container(name: str) -> Any:
    """Return a container client (cached), or None if Cosmos is unavailable."""
    if name in _containers:
        return _containers[name]
    client = _connect()
    if client is None:
        return None
    try:
        db = client.get_database_client(settings.cosmos_database)
        container = db.get_container_client(name)
        _containers[name] = container
        return container
    except Exception:  # noqa: BLE001
        return None


def available() -> bool:
    return _connect() is not None
