"""MCP server for PHI de-identification and consent enforcement.

Run: python -m skills.deid_consent.server
"""

from __future__ import annotations

import hashlib
import re
from typing import Any

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("deid-consent")

# SIMULATED consent registry keyed by patient id. Production: provincial consent directives.
_CONSENT: dict[str, bool] = {}

_PATTERNS = {
    # Canadian Personal Health Number (generic 9-10 digit) — coarse demo pattern.
    "phn": re.compile(r"\b\d{9,10}\b"),
    "email": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    "phone": re.compile(r"\b(?:\+?1[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}\b"),
}


def _pseudonym(value: str, salt: str = "bcaan") -> str:
    digest = hashlib.sha256(f"{salt}:{value}".encode()).hexdigest()[:10]
    return f"PSEUDO_{digest}"


@mcp.tool()
def set_consent(patient_id: str, granted: bool) -> dict[str, Any]:
    """Record a patient's consent state (SIMULATED registry)."""
    _CONSENT[patient_id] = granted
    return {"patient_id": patient_id, "consent_granted": granted}


@mcp.tool()
def check_consent(patient_id: str) -> dict[str, Any]:
    """Check whether consent is on record for a patient. Absent = not granted (fail-closed)."""
    granted = _CONSENT.get(patient_id, False)
    return {"patient_id": patient_id, "consent_granted": granted,
            "allowed": granted, "policy": "fail-closed"}


@mcp.tool()
def deidentify_text(text: str) -> dict[str, Any]:
    """Redact/pseudonymize direct identifiers in free text. Returns cleaned text + counts."""
    counts: dict[str, int] = {}
    cleaned = text
    for label, pattern in _PATTERNS.items():
        matches = pattern.findall(cleaned)
        counts[label] = len(matches)
        cleaned = pattern.sub(lambda m: _pseudonym(m.group(0)), cleaned)
    return {"deidentified_text": cleaned, "removed_counts": counts}


@mcp.tool()
def enforce(patient_id: str, text: str) -> dict[str, Any]:
    """Combined gate: require consent, then de-identify. Raises if consent is absent."""
    consent = check_consent(patient_id)
    if not consent["allowed"]:
        raise PermissionError(f"Consent not on record for patient '{patient_id}'. Blocking PHI use.")
    return {"patient_id": patient_id, **deidentify_text(text)}


if __name__ == "__main__":
    mcp.run()
