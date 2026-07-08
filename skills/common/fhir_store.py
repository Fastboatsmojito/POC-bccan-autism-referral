"""FHIR access backend abstraction.

A single interface with two implementations:
- SimulatedFhirStore: in-memory store for local demos (no PHI, no Azure).
- AhdsFhirStore: SIMULATED placeholder wired for Azure Health Data Services / Fabric FHIR.
  Real REST calls are intentionally stubbed until endpoints are provisioned in the LZ.

CA:eReC (pan-Canadian eReferral/eConsult) is built on FHIR R4; the referral itself is a
ServiceRequest, tracked with a Task, supported by DocumentReference/Condition/Observation.
"""

from __future__ import annotations

import uuid
from typing import Protocol

from .config import settings


class FhirStore(Protocol):
    def create(self, resource_type: str, resource: dict) -> dict: ...
    def read(self, resource_type: str, resource_id: str) -> dict | None: ...
    def search(self, resource_type: str, params: dict | None = None) -> list[dict]: ...
    def update(self, resource_type: str, resource_id: str, resource: dict) -> dict: ...


class SimulatedFhirStore:
    """In-memory FHIR store for demos. SIMULATED — not for production data."""

    def __init__(self) -> None:
        self._db: dict[str, dict[str, dict]] = {}

    def create(self, resource_type: str, resource: dict) -> dict:
        resource = dict(resource)
        resource.setdefault("resourceType", resource_type)
        resource["id"] = resource.get("id") or str(uuid.uuid4())
        self._db.setdefault(resource_type, {})[resource["id"]] = resource
        return resource

    def read(self, resource_type: str, resource_id: str) -> dict | None:
        return self._db.get(resource_type, {}).get(resource_id)

    def search(self, resource_type: str, params: dict | None = None) -> list[dict]:
        items = list(self._db.get(resource_type, {}).values())
        if not params:
            return items
        # Minimal equality filtering on top-level string fields (demo only).
        out = []
        for item in items:
            if all(str(item.get(k)) == str(v) for k, v in params.items()):
                out.append(item)
        return out

    def update(self, resource_type: str, resource_id: str, resource: dict) -> dict:
        resource = dict(resource)
        resource["id"] = resource_id
        resource.setdefault("resourceType", resource_type)
        self._db.setdefault(resource_type, {})[resource_id] = resource
        return resource


class AhdsFhirStore:
    """SIMULATED wiring for Azure Health Data Services / Fabric FHIR.

    Auth is managed identity (get_credential). Real REST calls are stubbed until the FHIR
    endpoint exists in the landing zone; today it delegates to an in-memory store so the
    interface is exercised end-to-end.
    """

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url
        # SIMULATED: until real endpoints exist, back with the in-memory store.
        self._fallback = SimulatedFhirStore()

    def create(self, resource_type: str, resource: dict) -> dict:
        return self._fallback.create(resource_type, resource)

    def read(self, resource_type: str, resource_id: str) -> dict | None:
        return self._fallback.read(resource_type, resource_id)

    def search(self, resource_type: str, params: dict | None = None) -> list[dict]:
        return self._fallback.search(resource_type, params)

    def update(self, resource_type: str, resource_id: str, resource: dict) -> dict:
        return self._fallback.update(resource_type, resource_id, resource)


_store: FhirStore | None = None


def get_fhir_store() -> FhirStore:
    """Return the configured FHIR store (singleton)."""
    global _store
    if _store is None:
        if settings.fhir_base_url and not settings.is_simulation:
            _store = AhdsFhirStore(settings.fhir_base_url)
        else:
            _store = SimulatedFhirStore()
    return _store
