# HealthcareAI Agent Catalog

A catalog of **healthcare AI agents** that Microsoft sales engineers/sellers can **demo**
(in the Microsoft tenant, on synthetic data) and **pilot** (in customer tenants) to attack
healthcare fragmentation and manual waste.

> **We build on top of Microsoft's stack — we do not rebuild it.**
> Fabric = data gravity · Foundry = agent/eval control plane · MCP = interop · Copilot/app = delivery.

**Read [`PROJECT_GROUNDING.md`](./PROJECT_GROUNDING.md) first.** It is the single source of
truth for mission, architecture, scope, decisions, and conventions. AI code editors: the
always-on rules live in [`.github/copilot-instructions.md`](./.github/copilot-instructions.md).

## Repository layout

```
agents/                     # self-contained specialized agents (one folder each)
  bcaan_autism_referral/    # AGENT #1 — BC Autism Assessment Network referral + eConsult
    agent.py                #   deterministic pipeline (offline demo + evals)
    runtime.py              #   MAF/Foundry runtime (MCP tools) + offline fallback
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
python -m agents.bcaan_autism_referral.agent --scenario missing_community_letter

# or via the runtime entry point (MAF/Foundry when configured, offline fallback otherwise):
python -m agents.bcaan_autism_referral.runtime "scenario happy_path"

# run the Teams adapter (Bot Framework Emulator -> http://localhost:3978/api/messages):
pip install -e ".[teams]"
python -m delivery.teams.bot
```

## Agent #1 — BCAAN Autism Referral

BC autism/neurodevelopmental referrals are a poster child for referral waste: 5 health-authority
specific fax forms, BCAAN-vs-CDBC routing confusion, strict completeness rules causing
decline/"need-more-info" rework, and 12–48 month waitlists. The agent validates completeness,
routes to the correct program + form, structures to **CA:eReC (FHIR R4)**, offers an **eConsult**
alternative, and keeps a human in the loop. See [`agents/bcaan_autism_referral/`](./agents/bcaan_autism_referral/).

## Status

Prod-ready **structure** with **simulated data and endpoints**. Real endpoints (AHDS/Fabric FHIR,
PLR, EMR eReferral transport) are wired behind interfaces and swap in later without rework.
Every simulated boundary is marked `SIMULATED` in code.
