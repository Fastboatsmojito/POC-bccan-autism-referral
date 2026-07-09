# Grounding brief — BC Autism Triage Copilot (specialized)

> Authoritative-source brief per PROJECT_GROUNDING.md §9. **Demo status:** all data is
> synthetic (no PHI). The customer's real gold-standard triage set and expert rubric are
> introduced only in the customer-tenant POC.

**Agent:** BC Autism Assessment Network (BCAAN) — Triage Copilot

**Clinical/operational task:** Turn a de-identified, OCR'd longitudinal pediatric chart
(report cards, psychiatry assessments, child-development-centre reports) into a **cited
triage brief** — developmental-trajectory timeline, DSM-5 domain map, and a **differential**
(autism vs. anxiety / intellectual disability / learning disorder) — so a triage clinician
can decide the pathway faster and more consistently, including at regional centres without
on-site psychiatry.

**The AI surfaces and cites evidence. A clinician decides the pathway. It never diagnoses.**

## Authoritative grounding sources (to agree/verify before POC)
- **BCAAN triage rubric & "priority of intervention" scoring** — the customer's own
  triage-team rubric (inter-rater-reliability-tested on ~30 cases). *Not yet provided; the
  demo uses a SIMULATED stand-in rubric (`config/triage_rubric.yaml`).*
- **DSM-5 diagnostic domains** — mapped as domain **concepts**, not reproduced verbatim
  (APA copyright). See `config/dsm5_domains.yaml`.
- **BC Children's Hospital — BCAAN referral criteria** (eligibility, referrer rules).
- **Expert differential heuristics** — distilled psychiatric/developmental-pediatric
  reasoning for autism vs. anxiety / ID / LD. *SIMULATED for demo; sourced from Sunny Hill
  experts at POC.*

## Synthetic data plan
Fabricated longitudinal cases (no PHI) with multi-year documents and a deliberately planted
"autism raised at age 12, not pursued" needle. Each brief claim resolves to a real
document page + snippet so "click a citation → see the source" is genuine, not decorative.
The demo cohort is **20 cases** (ages 2–18) across all BC health authorities, spanning
autism-likely, differential, and needs-more-info presentations, plus a seeded append-only
decision log, grounded AI Q&A history, and a clinician roster. Operational data lands in
**Cosmos DB for NoSQL** (Canada Central). Full details: `DATA_SYNTHESIS.md`.

## Terminology / value sets
SNOMED CT-CA / ICD-10-CA concepts for neurodevelopmental presentations (via the shared
terminology skill). DSM-5 domains referenced as concepts only.

## Freshness / versioning
Rubric and differential heuristics are versioned per POC; DSM revisions monitored.

## Out-of-scope / guardrails
- No autism diagnosis or clinical determination; no scoring presented as an AI decision.
- No pathway decision — clinician-only (HITL is mandatory).
- Every surfaced claim must carry a citation; ungrounded assertions are suppressed.
- De-identification is step 0 (fail-closed on consent). Never emit real PHI.
- Data residency = Canada regions at POC.
