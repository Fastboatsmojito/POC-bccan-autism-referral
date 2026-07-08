# Copilot instructions — HealthcareAI Agent Catalog

> Auto-loaded by GitHub Copilot in VS Code. The **canonical, detailed context lives in
> [`PROJECT_GROUNDING.md`](../PROJECT_GROUNDING.md)** — read it before generating code,
> scaffolding, or docs. This file is the short, always-on rulebook.

## What we're building
A **catalog of healthcare AI agents** for Microsoft sales engineers/sellers to demo (in the
Microsoft tenant, on synthetic data) and pilot (in customer tenants). We solve healthcare
fragmentation and manual waste. **We build agents and skills on top of Microsoft's stack —
we do NOT build a platform.**

## Architecture (division of labor)
- **Fabric** = data / grounding gravity well (source of truth).
- **Foundry** = model + agent runtime + eval/safety/observability control plane.
- **MCP** = interop contract between skills and surfaces.
- **Copilot / app / API** = thin delivery adapters.

## Tech stack (defaults — deviations must be justified in PROJECT_GROUNDING.md)
- **Python** everywhere.
- **Microsoft Agent Framework (MAF)** for code-first agents/orchestration.
- Agents run on **Foundry Agent Service** (Entra Agent ID, guardrails, evals, tracing).
- **Skills = MCP servers**, reused across agents.
- Data via **Fabric Data Agent + Azure Health Data Services (FHIR/DICOM)**.
- Primary delivery surface: **Microsoft Teams** (v1).

## Hard rules
1. **Ride, don't rebuild.** If a capability exists in Foundry / Fabric / AHDS /
   Healthcare Agent Orchestrator / Healthcare Agent Service, integrate it — never reimplement.
2. **No landing-zone / networking IaC.** The LZ is pre-existing and owned by a separate team.
   Only **bind** to existing resources (resource IDs, subnet, key vault, FHIR endpoint, region)
   via parameters + RBAC. No VNet / Private Link / CMK authoring.
3. **PHI-safe by default.** Never use or hardcode real PHI. Demos use **synthetic data grounded
   in authoritative public sources** (health authorities / governments). De-id, consent, RLS,
   and audit are horizontal skills, not afterthoughts.
4. **Managed identities only** — no keys or secrets in code/config.
5. **Every agent needs a `grounding.md`** (authoritative source agreed per-agent) AND an
   **eval suite tied to those sources** before it's considered complete.
6. **Skills stay generic and reusable**; agent-specific logic lives in the agent, not the skill.
7. **Commercial Azure only** for v1 (no Gov / EU Data Boundary yet).

## Repo shape (monorepo; per-agent selectable deployment)
```
/agents/<agent-name>/   agent.py, manifest.yaml, grounding.md, eval/, demo/, value.md, seller-brief.md
/skills/                MCP servers: fhir-access, terminology, deid-consent, grounding, approval-hitl
/deploy/                azd bindings into an EXISTING landing zone (never creates one)
```

## Build loop per agent
1. Agree the **grounding brief** (authoritative source). 2. Author MAF agent + bind MCP skills.
3. **Eval** vs goldens from grounding sources + guardrails. 4. **Demo** on synthetic data.
5. Iterate until approved. 6. **Seller brief** — only when explicitly requested, last.

## Current focus
First agent (locked): **Referral Management**. Its grounding source is still to be agreed.
