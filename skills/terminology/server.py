"""MCP server for terminology lookup/validation (Canadian editions).

Run: python -m skills.terminology.server
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("terminology")

_DATA = Path(__file__).parent / "value_sets.json"


@lru_cache(maxsize=1)
def _load() -> dict[str, Any]:
    return json.loads(_DATA.read_text(encoding="utf-8"))


@mcp.tool()
def lookup_code(system: str, code: str) -> dict[str, Any]:
    """Return the display for a code in a system (ICD-10-CA, SNOMED-CT-CA, LOINC), or a not-found result."""
    systems = _load()["systems"]
    sys = systems.get(system)
    if not sys:
        return {"found": False, "reason": f"Unknown system '{system}'.", "systems": list(systems)}
    display = sys["codes"].get(code)
    return {
        "found": display is not None,
        "system": system,
        "system_url": sys["url"],
        "code": code,
        "display": display,
    }


@mcp.tool()
def search_display(system: str, query: str) -> list[dict[str, Any]]:
    """Fuzzy (substring, case-insensitive) search for codes by display text within a system."""
    sys = _load()["systems"].get(system)
    if not sys:
        return []
    q = query.lower()
    return [
        {"system": system, "code": code, "display": display}
        for code, display in sys["codes"].items()
        if q in display.lower()
    ]


@mcp.tool()
def validate_referral_reason(system: str, code: str) -> dict[str, Any]:
    """Validate that a coded referral reason is in the BCAAN referral-reason value set."""
    vs = _load()["referral_reason_valueset"]
    ok = any(c["system"] == system and c["code"] == code for c in vs["concepts"])
    return {"valid": ok, "valueset": vs["id"], "system": system, "code": code}


if __name__ == "__main__":
    mcp.run()
