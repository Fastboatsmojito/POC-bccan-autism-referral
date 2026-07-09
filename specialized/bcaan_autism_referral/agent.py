"""BCAAN Autism Referral agent (BC) — eReferral + eConsult.

Design (PROJECT_GROUNDING.md + the merged referral spec):
    Referral Coordinator (orchestrator)
      ├─ Intake            -> structured CA:eReC ServiceRequest
      ├─ Completeness      -> gaps vs. config/completeness.yaml
      ├─ Routing/Triage    -> BCAAN vs CDBC + health-authority form + eligibility + urgency
      ├─ Coding            -> ICD-10-CA / SNOMED CT-CA referral reason
      ├─ eConsult advisor  -> offer a provider-to-provider advice alternative
      └─ HITL gate         -> human approves before finalize/transmit

In PRODUCTION this is a Microsoft Agent Framework (MAF) connected-agent workflow whose tools
are the shared MCP skills, deployed on Foundry Agent Service (Entra Agent ID, guardrails,
evals, tracing). See `build_maf_workflow()`.

For LOCAL DEMO the same steps run deterministically against the SIMULATED skills so the flow
is exercisable with zero Azure setup. Every decision cites its grounding source.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

# Shared MCP skills. In simulation we call their functions directly; in Azure the MAF agent
# binds these as MCP tool connections (see manifest.yaml / build_maf_workflow()).
from skills.approval_hitl.server import request_approval
from skills.deid_consent.server import enforce as deid_enforce
from skills.deid_consent.server import set_consent
from skills.fhir_access.server import create_resource
from skills.grounding.server import search_guidelines
from skills.provider_directory.server import find_destination, find_econsult
from skills.terminology.server import search_display, validate_referral_reason

_CONFIG_DIR = Path(__file__).parent / "config"
_DATA_DIR = Path(__file__).parent / "data"


def _load_yaml(name: str) -> dict[str, Any]:
    return yaml.safe_load((_CONFIG_DIR / name).read_text(encoding="utf-8"))


@dataclass
class ReferralResult:
    eligible: bool = True
    eligibility_notes: list[str] = field(default_factory=list)
    program: str | None = None
    routing_rationale: str | None = None
    destination: dict[str, Any] | None = None
    completeness_gaps: list[dict[str, Any]] = field(default_factory=list)
    urgency_redirect: str | None = None
    coded_reason: dict[str, Any] | None = None
    econsult_recommendation: dict[str, Any] | None = None
    fhir_service_request: dict[str, Any] | None = None
    citations: list[dict[str, Any]] = field(default_factory=list)
    approval: dict[str, Any] | None = None

    def as_dict(self) -> dict[str, Any]:
        return {k: getattr(self, k) for k in self.__dataclass_fields__}


class ReferralCoordinator:
    """Deterministic orchestrator for local demo; mirrors the MAF connected-agent design."""

    def __init__(self) -> None:
        self.routing_cfg = _load_yaml("routing.yaml")
        self.completeness_cfg = _load_yaml("completeness.yaml")

    # --- Step 0: consent + de-identification (PHI-safe by default) ---
    def _guard_phi(self, s: dict[str, Any]) -> str:
        patient_id = s.get("patient_id", "SIM_PATIENT")
        # SIMULATED consent grant for the demo patient; production reads consent directives.
        set_consent(patient_id, True)
        note = s.get("clinical_note", "")
        return deid_enforce(patient_id, note)["deidentified_text"] if note else ""

    # --- Step 1: intake -> CA:eReC ServiceRequest (FHIR R4) ---
    def _intake(self, s: dict[str, Any], deid_note: str) -> dict[str, Any]:
        service_request = {
            "resourceType": "ServiceRequest",
            "status": "draft",
            "intent": "order",
            "category": [{"text": "Referral"}],
            "subject": {"reference": f"Patient/{s.get('patient_id', 'SIM_PATIENT')}"},
            "requester": {"display": s.get("referrer_role", "unknown")},
            "reasonCode": [{"text": s.get("reason_text", "")}],
            "note": [{"text": deid_note}] if deid_note else [],
            "_meta": {"caErecProfile": "ServiceRequest", "phi": "synthetic"},
        }
        return create_resource("ServiceRequest", service_request)

    # --- Step 2: eligibility + routing/triage ---
    def _eligibility(self, s: dict[str, Any], result: ReferralResult) -> None:
        elig = self.routing_cfg["eligibility"]
        age = s.get("patient_age")
        if age is not None and age >= elig["max_age_years"]:
            result.eligible = False
            result.eligibility_notes.append(
                f"Age {age} is not under the {elig['max_age_years']}th birthday cutoff."
            )
        if elig.get("require_bc_resident") and not s.get("bc_resident", False):
            result.eligible = False
            result.eligibility_notes.append("Patient is not recorded as a BC resident.")

    def _route(self, s: dict[str, Any]) -> tuple[str, str]:
        for rule in self.routing_cfg["routing_rules"]:
            when = rule.get("when", {}) or {}
            if all(s.get(k) == v for k, v in when.items()):
                return rule["route_to"], rule["rationale"]
        return "BCAAN", "Default routing."

    # --- Step 3: completeness ---
    def _completeness(self, s: dict[str, Any], program: str) -> list[dict[str, Any]]:
        gaps: list[dict[str, Any]] = []
        age = s.get("patient_age", 0) or 0
        for req in self.completeness_cfg["requirements"]:
            if req["program"] not in ("any", program):
                continue
            applies = req["applies"]
            if applies == "age_over_5" and not age > 5:
                continue
            if applies == "program_cdbc" and program != "CDBC":
                continue
            if not s.get(req["requires_field"], False):
                gaps.append({"id": req["id"], "label": req["label"]})
        return gaps

    def _urgency(self, s: dict[str, Any]) -> str | None:
        urg = self.completeness_cfg.get("urgency", {})
        field_name = urg.get("redirect_if_field")
        if field_name and s.get(field_name):
            return urg.get("redirect_message")
        return None

    # --- Step 4: coding ---
    def _code_reason(self, s: dict[str, Any]) -> dict[str, Any] | None:
        reason = s.get("reason_text", "")
        # Prefer a SNOMED CT-CA concept; fall back to keyword search on "autism"/"developmental".
        query = "autism" if "autism" in reason.lower() else "developmental"
        matches = search_display("SNOMED-CT-CA", query)
        if not matches:
            return None
        chosen = matches[0]
        validation = validate_referral_reason(chosen["system"], chosen["code"])
        return {**chosen, "in_referral_reason_valueset": validation["valid"]}

    # --- Step 5: eConsult advisor ---
    def _econsult(self, s: dict[str, Any], gaps: list[dict[str, Any]]) -> dict[str, Any] | None:
        advice_seeking = s.get("question_type") == "advice"
        uncertain = not s.get("primary_autism_query", False)
        if advice_seeking or gaps or uncertain:
            options = find_econsult()
            reason = (
                "Advice-seeking question" if advice_seeking
                else "Referral incomplete — resolve via eConsult first" if gaps
                else "Autism query uncertain — eConsult may avoid an unnecessary referral"
            )
            return {"recommended": True, "reason": reason, "options": options}
        return {"recommended": False, "reason": "Criteria met and packet complete; proceed with eReferral."}

    def _cite(self, queries: list[str]) -> list[dict[str, Any]]:
        seen: dict[tuple[str, int], dict[str, Any]] = {}
        for q in queries:
            for hit in search_guidelines(q, top_k=2):
                seen[(hit["source"], hit.get("chunk_id", 0))] = {
                    "source": hit["source"],
                    "excerpt": hit["text"][:200],
                }
        return list(seen.values())

    def run(self, scenario: dict[str, Any]) -> ReferralResult:
        result = ReferralResult()
        deid_note = self._guard_phi(scenario)
        result.fhir_service_request = self._intake(scenario, deid_note)

        self._eligibility(scenario, result)
        program, rationale = self._route(scenario)
        result.program = program
        result.routing_rationale = rationale

        ha = scenario.get("health_authority", "")
        result.destination = find_destination(program, ha)

        result.completeness_gaps = self._completeness(scenario, program)
        result.urgency_redirect = self._urgency(scenario)
        result.coded_reason = self._code_reason(scenario)
        result.econsult_recommendation = self._econsult(scenario, result.completeness_gaps)
        result.citations = self._cite(
            [f"{program} referral requirements", "BCAAN vs CDBC routing", "eConsult alternative"]
        )

        # HITL: nothing is finalized/transmitted without human approval.
        packet_summary = (
            f"{program} referral for {scenario.get('patient_id', 'SIM_PATIENT')} "
            f"({ha}) — {len(result.completeness_gaps)} gap(s); "
            f"eConsult recommended: {result.econsult_recommendation['recommended']}"
        )
        result.approval = request_approval(
            summary=packet_summary,
            payload=result.as_dict(),
            approver_role="referral_coordinator",
        )
        return result


def handle_message(text: str) -> str:
    """Delegate to the production/runtime entry point (MAF/Foundry or offline fallback).

    Imported lazily so the deterministic pipeline + evals work without the MAF/Azure deps.
    """
    from .runtime import handle_message as _handle

    return _handle(text)


def _load_scenario(name: str) -> dict[str, Any]:
    path = _DATA_DIR / "referrals" / f"{name}.json"
    if not path.exists():
        available = sorted(p.stem for p in (_DATA_DIR / "referrals").glob("*.json"))
        raise SystemExit(f"Scenario '{name}' not found. Available: {available}")
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the BCAAN Autism Referral agent (demo).")
    parser.add_argument("--scenario", default="happy_path", help="scenario name in data/referrals/")
    args = parser.parse_args()

    scenario = _load_scenario(args.scenario)
    result = ReferralCoordinator().run(scenario)

    print(json.dumps({"scenario": args.scenario, "result": result.as_dict()}, indent=2, default=str))


if __name__ == "__main__":
    main()
