"""MCP server for the human-in-the-loop approval primitive.

Run: python -m skills.approval_hitl.server
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("approval-hitl")

# SIMULATED approval store. Production: Teams adaptive card + durable audit log.
_REQUESTS: dict[str, dict[str, Any]] = {}


@mcp.tool()
def request_approval(summary: str, payload: dict[str, Any], approver_role: str = "referral_coordinator") -> dict[str, Any]:
    """Create a pending approval request. Returns an approval_id to poll/resolve."""
    approval_id = str(uuid.uuid4())
    _REQUESTS[approval_id] = {
        "approval_id": approval_id,
        "summary": summary,
        "payload": payload,
        "approver_role": approver_role,
        "status": "pending",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "decided_utc": None,
        "decided_by": None,
        "notes": None,
    }
    return {"approval_id": approval_id, "status": "pending"}


@mcp.tool()
def resolve_approval(approval_id: str, approved: bool, decided_by: str, notes: str | None = None) -> dict[str, Any]:
    """Record a human decision on a pending approval (SIMULATED reviewer action)."""
    req = _REQUESTS.get(approval_id)
    if not req:
        raise KeyError(f"Unknown approval_id '{approval_id}'.")
    req["status"] = "approved" if approved else "rejected"
    req["decided_by"] = decided_by
    req["decided_utc"] = datetime.now(timezone.utc).isoformat()
    req["notes"] = notes
    return req


@mcp.tool()
def get_approval(approval_id: str) -> dict[str, Any]:
    """Return the current state of an approval request."""
    req = _REQUESTS.get(approval_id)
    if not req:
        raise KeyError(f"Unknown approval_id '{approval_id}'.")
    return req


if __name__ == "__main__":
    mcp.run()
