# Grounding brief — BCAAN Autism Referral (BC)

> Authoritative-source brief per PROJECT_GROUNDING.md §9. Agreed for build. Verify source
> versions before any POC; all patient data in demos is synthetic (no PHI).

**Agent:** BCAAN Autism Referral (BC) — eReferral + eConsult

**Clinical/operational task:** Intake, validate, route, and structure pediatric autism /
neurodevelopmental referrals to BCAAN (or CDBC) across BC health authorities; surface eConsult
alternatives; reduce declines / "need more info" rework. **Drafts only; a human approves.**

## Authoritative grounding sources
- **BC Children's Hospital — BCAAN Referral** (eligibility, referrer rules, required docs, triage outcomes).
- **BC Children's Hospital — CDBC Referral** (routing counterpart; incl. FASD; pediatrician/psychiatrist referral; hearing/vision).
- **Health-authority BCAAN/CDBC referral forms** — Interior, Island, Northern (NHAN), Vancouver Coastal + Fraser; Sunny Hill triage (Lower Mainland).
- **Canada Health Infoway — CA:eReC** pan-Canadian eReferral/eConsult Specification (FHIR R4); track v1.2.0-DFT (balloted) / v1.3.0 pre-ballot.
- **BC Ministry of Health — HIE Systems Conformance Standards v3.6** (BC integration constraints; non-public — POC only).
- **BC Provider & Location Registry (PLR)** — provider/destination routing (simulated for demo).
- **PHSA Digital Referrals & Orders (DRO)** — BC eReferral/eConsult workflow model.
- **RACE (Rapid Access to Consultative Expertise)** + **Pathways BC** — eConsult / referral appropriateness / required fields.

## Routing logic grounded in
- BCAAN vs CDBC eligibility; MD/NP referrer rules (CDBC prefers pediatrician/child psychiatrist); age < 19; BC residency.
- Age > 5 → mandatory community-provider letter; consult report must be based on direct interaction.
- Health authority → correct form + triage destination mapping.

## Synthetic data plan
Synthea-style FHIR R4 conformed to CA Core / CA:eReC; generate `ServiceRequest` + `Task`
referrals, supporting `DocumentReference`s, and a synthetic PLR-like directory. No real PHI.
Data residency modeled to Canada regions (`canadacentral`).

## Terminology / value sets
SNOMED CT Canadian Edition; ICD-10-CA (CIHI); LOINC / pCLOCD; provider specialty/role codes
per CA:eReC / PLR.

## Freshness / versioning
Pin CA:eReC + BC Conformance versions; re-check BCAAN/CDBC form versions and the BC HIS
Standards Catalogue quarterly.
**NOTE:** BC is transitioning Autism Funding → Children & Youth Disability Benefit (Apr 2027);
the diagnostic *referral* pathway is unchanged through the transition, but monitor for
form/criteria updates.

## Out-of-scope / guardrails
- No autism diagnosis or clinical determination.
- No funding/benefit eligibility decisions.
- No auto-submission without human approval (HITL).
- Never emit real PHI; data residency = Canada regions.
