"""MCP server exposing FHIR read/write as tools.

Run: python -m skills.fhir_access.server
Transport: stdio (bind from the MAF agent as an MCP tool connection).
"""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from skills.common.fhir_store import get_fhir_store

mcp = FastMCP("fhir-access")

_SUPPORTED = {
    "ServiceRequest",
    "Task",
    "Condition",
    "Observation",
    "DocumentReference",
    "Patient",
    "Practitioner",
}


def _check(resource_type: str) -> None:
    if resource_type not in _SUPPORTED:
        raise ValueError(f"Unsupported resourceType '{resource_type}'. Supported: {sorted(_SUPPORTED)}")


@mcp.tool()
def create_resource(resource_type: str, resource: dict[str, Any]) -> dict[str, Any]:
    """Create a FHIR resource. Returns the stored resource including its assigned id."""
    _check(resource_type)
    return get_fhir_store().create(resource_type, resource)


@mcp.tool()
def read_resource(resource_type: str, resource_id: str) -> dict[str, Any] | None:
    """Read a FHIR resource by id, or None if not found."""
    _check(resource_type)
    return get_fhir_store().read(resource_type, resource_id)


@mcp.tool()
def search_resources(resource_type: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Search FHIR resources by simple top-level field equality (demo backend)."""
    _check(resource_type)
    return get_fhir_store().search(resource_type, params)


@mcp.tool()
def update_resource(resource_type: str, resource_id: str, resource: dict[str, Any]) -> dict[str, Any]:
    """Update (upsert) a FHIR resource by id."""
    _check(resource_type)
    return get_fhir_store().update(resource_type, resource_id, resource)


if __name__ == "__main__":
    mcp.run()
