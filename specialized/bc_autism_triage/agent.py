"""BC Autism Triage Copilot — triage decision-support pipeline (demo).

Design (PROJECT_GROUNDING.md + the triage grounding brief):
    Triage Coordinator (orchestrator)
      -> De-identify + consent   (PHI-safe by default, fail-closed)
      -> Retrieve / assemble     (longitudinal brief from the chart)
      -> DSM-5 map + differential (autism vs anxiety / ID / LD)
      -> Faithfulness gate       (every surfaced claim must resolve to a source page)
      -> HITL                    (clinician decides the pathway; AI only surfaces)

In PRODUCTION this is a Microsoft Agent Framework connected-agent workflow whose tools are
the shared MCP skills (de-id/consent, grounding/retrieval, terminology, HITL), deployed on
Foundry Agent Service. For the DEMO the brief/timeline/citations are pre-seeded synthetic
data; this pipeline de-identifies, validates citations, and assembles the result so the flow
is exercised end-to-end with zero Azure setup.

The AI surfaces and cites evidence. A clinician decides the pathway. It never diagnoses.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from skills.approval_hitl.server import request_approval
from skills.deid_consent.server import enforce as deid_enforce
from skills.deid_consent.server import set_consent

_DATA_DIR = Path(__file__).parent / "data" / "cases"


class ConsentError(PermissionError):
    """Raised when a case is processed without consent on record (fail-closed)."""


@dataclass
class TriageResult:
    case_id: str
    pseudonym: str
    signal: str
    key_points: list[dict[str, Any]] = field(default_factory=list)
    timeline: list[dict[str, Any]] = field(default_factory=list)
    dsm5: list[dict[str, Any]] = field(default_factory=list)
    differential: list[dict[str, Any]] = field(default_factory=list)
    expert_note: str | None = None
    citations: list[dict[str, Any]] = field(default_factory=list)
    deid_removed_counts: dict[str, int] = field(default_factory=dict)
    unresolved_citations: list[str] = field(default_factory=list)
    approval: dict[str, Any] | None = None

    def as_dict(self) -> dict[str, Any]:
        return {k: getattr(self, k) for k in self.__dataclass_fields__}


def load_case(case_id: str) -> dict[str, Any]:
    path = _DATA_DIR / f"{case_id}.json"
    if not path.exists():
        available = sorted(p.stem for p in _DATA_DIR.glob("*.json"))
        raise FileNotFoundError(f"Case '{case_id}' not found. Available: {available}")
    return json.loads(path.read_text(encoding="utf-8"))


def list_cases() -> list[dict[str, Any]]:
    """Lightweight inbox rows (no document bodies)."""
    rows: list[dict[str, Any]] = []
    for path in sorted(_DATA_DIR.glob("*.json")):
        c = json.loads(path.read_text(encoding="utf-8"))
        rows.append(
            {
                "id": c["id"],
                "pseudonym": c["pseudonym"],
                "age": c["age"],
                "health_authority": c["health_authority"],
                "signal": c["signal"],
                "document_count": len(c.get("documents", [])),
                "gap_count": sum(1 for k in c["brief"]["key_points"] if k["kind"] == "gap"),
            }
        )
    return rows


def resolve_citation(case: dict[str, Any], citation_id: str) -> dict[str, Any] | None:
    """Resolve a citation id to its document, page, and highlighted snippet."""
    cite = next((c for c in case.get("citations", []) if c["id"] == citation_id), None)
    if not cite:
        return None
    doc = next((d for d in case.get("documents", []) if d["id"] == cite["doc"]), None)
    page = None
    if doc:
        page = next((p for p in doc["pages"] if p["page"] == cite["page"]), None)
    return {
        "id": cite["id"],
        "label": cite["label"],
        "doc_id": cite["doc"],
        "doc_title": doc["title"] if doc else None,
        "page": cite["page"],
        "snippet": cite["snippet"],
        "page_text": page["text"] if page else None,
        "resolves": bool(page and cite["snippet"] in page["text"]),
    }


def _guard_phi(case: dict[str, Any]) -> dict[str, int]:
    """Consent gate + de-identify every document page. Returns aggregate removal counts."""
    patient_id = case["id"]
    # SIMULATED consent grant for the demo case; production reads consent directives.
    if not case.get("consent_on_record", False):
        raise ConsentError(f"Consent not on record for case '{patient_id}'. Blocking PHI use.")
    set_consent(patient_id, True)
    totals: dict[str, int] = {}
    for doc in case.get("documents", []):
        for page in doc["pages"]:
            result = deid_enforce(patient_id, page["text"])
            for label, n in result["removed_counts"].items():
                totals[label] = totals.get(label, 0) + n
    return totals


def run(case: dict[str, Any]) -> TriageResult:
    """Assemble a cited triage brief for one case, with safety gates."""
    deid_counts = _guard_phi(case)
    brief = case["brief"]

    # Faithfulness gate: every citation referenced by a key point / differential must resolve
    # to a real source page + snippet. Anything unresolved is flagged (would be suppressed).
    referenced: set[str] = set()
    for kp in brief["key_points"]:
        referenced.update(kp.get("citations", []))
    for d in brief.get("differential", []):
        referenced.update(d.get("citations", []))
    unresolved = [cid for cid in sorted(referenced) if not (resolve_citation(case, cid) or {}).get("resolves")]

    result = TriageResult(
        case_id=case["id"],
        pseudonym=case["pseudonym"],
        signal=case["signal"],
        key_points=brief["key_points"],
        timeline=brief["timeline"],
        dsm5=brief["dsm5"],
        differential=brief.get("differential", []),
        expert_note=brief.get("expert_note"),
        citations=case.get("citations", []),
        deid_removed_counts=deid_counts,
        unresolved_citations=unresolved,
    )

    gaps = sum(1 for k in brief["key_points"] if k["kind"] == "gap")
    result.approval = request_approval(
        summary=(
            f"Triage brief for {case['pseudonym']} ({case['health_authority']}) — "
            f"signal '{case['signal']}', {gaps} gap(s). Clinician decides the pathway."
        ),
        payload={"case_id": case["id"], "signal": case["signal"]},
        approver_role="triage_clinician",
    )
    return result


def _main() -> None:
    parser = argparse.ArgumentParser(description="Run the BC Autism Triage Copilot (demo).")
    parser.add_argument("--case", default="sam-t", help="case id in data/cases/")
    args = parser.parse_args()
    result = run(load_case(args.case))
    print(json.dumps(result.as_dict(), indent=2, default=str))


if __name__ == "__main__":
    _main()
