# HealthcareAI Agent Catalog

A catalog of **healthcare AI agents** that Microsoft sales engineers/sellers can **demo**
(in the Microsoft tenant, on synthetic data) and **pilot** (in customer tenants) to attack
healthcare fragmentation and manual waste.


> Fabric = data gravity · Foundry = agent/eval control plane · MCP = interop · Copilot/app = delivery.

**Read [`PROJECT_GROUNDING.md`](./PROJECT_GROUNDING.md) first.** It is the single source of
truth for mission, architecture, scope, decisions, and conventions. AI code editors: the
always-on rules live in [`.github/copilot-instructions.md`](./.github/copilot-instructions.md).

## Repository layout

```
agents/                     # reusable catalog agents (generic, tenant-portable)
specialized/                # bespoke, customer-specific builds (kept out of the catalog)
  bcaan_autism_referral/    # BCAAN referral + eConsult (deterministic pipeline + evals)
  bc_autism_triage/         # BCAAN Triage Copilot — cited triage brief + HITL (web app)
    agent.py                #   de-id + assemble brief + faithfulness gate + HITL
    data/                   #   20 synthetic cases + seed decisions / Q&A / roster
    app/                    #   React (Vite) + FastAPI, single container, Azure Container Apps
skills/                     # shared MCP servers reused by every agent
  common/  fhir_access/  terminology/  grounding/  deid_consent/
  approval_hitl/  provider_directory/
delivery/                   # thin L7 adapters over the same agents
  teams/                    # Microsoft Teams bot (Bot Framework + aiohttp)
deploy/                     # azd bindings into an EXISTING landing zone (never creates one)
```

## Tech stack

- **Python 3.11+**
- **Microsoft Agent Framework (MAF)** — code-first multi-agent orchestration
- **Model Context Protocol (MCP)** — skills exposed as tools
- Runtime: **Azure AI Foundry Agent Service** (Entra Agent ID, guardrails, evals, tracing)
- Data: **Azure Health Data Services (FHIR)** / **Microsoft Fabric** (simulated for demo)
- Delivery: **Microsoft Teams** (v1)

## Quick start (local, simulated)

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"

# copy env template and fill in (managed identity used in Azure; local uses simulation)
copy .env.example .env

# run the shared skills as MCP servers (each in its own terminal), e.g.:
python -m skills.fhir_access.server
python -m skills.terminology.server

# run the BCAAN referral agent locally against simulated data:
python -m specialized.bcaan_autism_referral.agent --scenario missing_community_letter

# or via the runtime entry point (MAF/Foundry when configured, offline fallback otherwise):
python -m specialized.bcaan_autism_referral.runtime "scenario happy_path"

# run the BCAAN Triage Copilot pipeline (no Azure):
python -m specialized.bc_autism_triage.agent --case river-m

# run the Teams adapter (Bot Framework Emulator -> http://localhost:3978/api/messages):
pip install -e ".[teams]"
python -m delivery.teams.bot
```

## BCAAN Autism Referral (specialized)

BC autism/neurodevelopmental referrals are a poster child for referral waste: 5 health-authority
specific fax forms, BCAAN-vs-CDBC routing confusion, strict completeness rules causing
decline/"need-more-info" rework, and 12–48 month waitlists. The agent validates completeness,
routes to the correct program + form, structures to **CA:eReC (FHIR R4)**, offers an **eConsult**
alternative, and keeps a human in the loop. See [`specialized/bcaan_autism_referral/`](./specialized/bcaan_autism_referral/).

## BCAAN Triage Copilot (specialized demo — deployed)

Turns a de-identified, OCR'd longitudinal chart into a **cited triage brief** (developmental
timeline, DSM-5 domain map, differential) so a triage clinician can decide the pathway faster.
**The assistant surfaces and cites evidence; a clinician decides; it never diagnoses.** A React +
FastAPI web app on **Azure Container Apps**, with operational data (decisions, AI Q&A) in
**Cosmos DB for NoSQL** (Canada Central, keyless, private endpoint). All data is synthetic — see
[`specialized/bc_autism_triage/DATA_SYNTHESIS.md`](./specialized/bc_autism_triage/DATA_SYNTHESIS.md).

- **Live demo:** https://ca-bcaan-triage.kindground-f0bb7cf8.canadacentral.azurecontainerapps.io
- **Details / deploy walkthrough:** [`specialized/bc_autism_triage/`](./specialized/bc_autism_triage/)

## Status

Prod-ready **structure** with **simulated data and endpoints**. Real endpoints (AHDS/Fabric FHIR,
PLR, EMR eReferral transport) are wired behind interfaces and swap in later without rework.
Every simulated boundary is marked `SIMULATED` in code.
