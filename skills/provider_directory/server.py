"""MCP server for the (simulated) provider/location directory.

Run: python -m skills.provider_directory.server
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("provider-directory")

_DATA = Path(__file__).parent / "directory.json"


@lru_cache(maxsize=1)
def _load() -> dict[str, Any]:
    return json.loads(_DATA.read_text(encoding="utf-8"))


@mcp.tool()
def find_destination(program: str, health_authority: str) -> dict[str, Any]:
    """Find the assessment destination + intake form for a program (BCAAN/CDBC) and health authority."""
    for dest in _load()["assessment_destinations"]:
        if dest["program"].upper() == program.upper() and health_authority in dest["health_authorities"]:
            return {"found": True, **dest}
    return {
        "found": False,
        "reason": f"No {program} destination for health authority '{health_authority}'.",
        "known_health_authorities": sorted(
            {ha for d in _load()["assessment_destinations"] for ha in d["health_authorities"]}
        ),
    }


@mcp.tool()
def list_destinations(program: str | None = None) -> list[dict[str, Any]]:
    """List assessment destinations, optionally filtered by program."""
    dests = _load()["assessment_destinations"]
    if program:
        dests = [d for d in dests if d["program"].upper() == program.upper()]
    return dests


@mcp.tool()
def find_econsult(query: str = "") -> list[dict[str, Any]]:
    """List eConsult specialist options (e.g., RACE developmental pediatrics)."""
    specialists = _load()["econsult_specialists"]
    if not query:
        return specialists
    q = query.lower()
    return [s for s in specialists if q in json.dumps(s).lower()]


if __name__ == "__main__":
    mcp.run()
