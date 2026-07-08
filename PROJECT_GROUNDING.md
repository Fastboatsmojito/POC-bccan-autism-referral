# HealthcareAI Agent Catalog — Project Grounding

> **Purpose of this file:** Single source of truth / context primer for AI code editors
> (Cursor, Copilot, etc.) and human engineers working in this repo. Read this before
> generating any code, scaffolding, or documentation. It captures the mission, strategic
> positioning, architecture decisions, scope boundaries, and conventions that every
> contribution must respect.
>
> **Status:** Living document. Sections marked `TBD` or `OPEN` are not yet decided —
> do not invent answers for them; ask or leave a clearly-marked placeholder.

---

## 1. Mission

Healthcare is highly fragmented: disparate systems, heavy manual work, and large amounts
of wasted time, effort, and money. We are building a **catalog of healthcare AI agents**
that Microsoft **sales engineers (SEs) and sellers** can take to healthcare customers to
demonstrate and then pilot real solutions to that fragmentation and waste.

We are **not** building a platform. We are building **reusable, deployable agents and
skills that ride Microsoft's existing GA healthcare AI stack.**

## 2. Who we are

A team of **Azure Solution Engineers at Microsoft**:

| Role | Owns |
|------|------|
| **Data engineer** | L3 data/grounding: Fabric medallion, Azure Health Data Services (FHIR/DICOM), Fabric Data Agent, synthetic-data generators conforming to grounding briefs, terminology skill |
| **Infra engineer** | Deployment **binding** into a pre-existing landing zone: Foundry project + agent provisioning, Fabric/AHDS connections, managed-identity RBAC (NOT building the LZ itself) |
| **AI + Apps engineer** | L4–L7: MAF agent authoring, MCP skills, eval suites, delivery adapters (Teams/Copilot/app) |

## 3. Audience for the output

The **consumers of this catalog** are Microsoft SEs/sellers who will:
1. **Demo** agents in **our (Microsoft) tenant** using synthetic data.
2. Run **POCs** in the **customer's tenant** against (eventually) their real data.

---

## 4. Strategic positioning — why this does NOT conflict with existing Microsoft products

We researched Microsoft's existing healthcare AI portfolio. Our proposed architecture is,
by design, the **same reference architecture Microsoft publishes**. Therefore we **must not
rebuild the platform** — we **compose and package on top of it**. As a Microsoft field team,
building vertical agents/skills on this stack is exactly the intended partner/field pattern.

### Existing Microsoft products we RIDE (do not rebuild these)

| Product | Role in our stack | Status |
|---------|-------------------|--------|
| **Microsoft Dragon Copilot** | Clinician-facing ambient documentation front-end (a delivery surface, not something we replace) | GA |
| **Healthcare Agent Orchestrator** (open-source, Foundry Agent Catalog) | Reference multi-agent skeleton (Semantic Kernel group chat; tumor-board pattern). Fork/learn from it. | Open-source accelerator |
| **Healthcare Agent Service** (Copilot Studio) | Built-in clinical safeguards: detects fabrications/omissions, verifies clinical codes | GA |
| **Azure AI Foundry** | Model catalog + deployments, **Foundry Agent Service** runtime, evals, guardrails, tracing (OTel → App Insights), Entra Agent ID | GA (some guardrails preview) |
| **Microsoft Fabric — Healthcare data solutions** | OneLake medallion (bronze→gold), FHIR/DICOM/claims/SDOH, Fabric Data Agent | GA |
| **Azure Health Data Services (AHDS)** | FHIR + DICOM services | GA |
| **Microsoft Purview / Defender / Entra** | PHI classification/lineage, security posture, identity & RBAC | GA |

### Our differentiated value (the whitespace)
- **Breadth of vertical agents** across the care value chain (Microsoft ships only a few reference agents).
- **Reusable L4 skills** authored once as MCP servers.
- **Packaging for the field**: each agent bundled with grounding, evals, ROI narrative, and a demo.

---

## 5. Product model — the 2-D catalog grid

The catalog is a grid of **vertical domains ("the what") × horizontal skills ("the how")**.
Skills are authored once and composed into agents that serve any vertical.

### Vertical domains (sequenced by clinical risk, low → high)
Start low-risk (admin/revenue-cycle) and climb the clinical-risk ladder only as
governance/eval maturity is proven.

1. **Operational & administrative** — scheduling/capacity, patient flow, bed management, staffing/rostering, OR/clinic utilization, supply chain, demand forecasting.
2. **Patient-facing / front door** — navigation, symptom triage, intake/registration, pre-visit questionnaires, reminders/adherence, post-discharge follow-up, chronic-disease coaching.
3. **Revenue cycle / back office** — prior authorization, medical coding/CDI, claims & denials, eligibility, contract management.
4. **Clinical / provider-facing** — ambient documentation (scribe), chart summarization, care-gap detection, referral management, medication reconciliation, guideline/protocol adherence, decision support.
5. **Population health & quality** — risk stratification, cohort identification, registries, quality measures (e.g. HEDIS), SDOH, outreach.
6. **Safety, surveillance & governance** — adverse-event detection, infection surveillance, incident reporting, compliance/audit agents.
7. **Research & life sciences (adjacent)** — trial matching, cohort discovery, literature synthesis, pharmacovigilance, real-world evidence.

### Horizontal skills (reused by every vertical) — authored as MCP servers
- **FHIR / clinical data access** (Azure Health Data Services + Fabric healthcare data solutions / OneLake)
- **Terminology & ontology mapping** (SNOMED CT, ICD-10/11, LOINC, RxNorm)
- **PHI de-identification & consent enforcement**
- **Retrieval / grounding** over clinical knowledge (guidelines, protocols, policy)
- **Identity & role resolution** (Entra), RLS, and the **human-in-the-loop approval** primitive
- **Evaluation, guardrails, content safety, audit/trace** (Foundry)
- **Translation / accessibility / readability**

### Beachhead (starting wedge)
Highest waste + lowest clinical risk = **Operational/Admin + Revenue Cycle**.
**First agent (locked): Referral Management** (referral leakage / cross-system referral
coordination) — a textbook fragmentation problem: manual faxing, phone tag, and lost
referrals across disconnected systems.

---

## 6. Architecture — layers & division of labor

**Division of labor (the core thesis):**
- **Fabric** = the governed **data / grounding gravity well** (source of truth).
- **Foundry** = the **model + agent runtime + eval/safety/observability control plane**.
- **MCP** = the **interop contract** between skills and consuming surfaces.
- **Copilot / app / API** = thin **delivery adapters**.

### Layer stack

| Layer | Purpose | Primary platform | Key components |
|-------|---------|------------------|----------------|
| **L7 — Surface / Experience** | How partners consume a skill/agent | MCP + Azure | MCP endpoints; Copilot Studio / M365 Copilot; Teams bot; custom app; REST via API Management. Thin adapters over the same agents/skills. |
| **L6 — Orchestration** | Coordinate agents & turns | Foundry / MAF | Multi-agent / connected agents, routing, handoff, thread & conversation state, human-in-the-loop approval. |
| **L5 — Agent (personas)** | Reusable agent definition | Foundry / MAF | Manifest = model + instructions + bound tools + policy + eval suite (e.g. Capacity Coordinator, Prior-Auth, Discharge Follow-up). |
| **L4 — Skill / Tool** | Atomic reusable capabilities | MCP + Foundry tools | Horizontal skills as MCP / OpenAPI / Logic Apps tools; Fabric Data Agent as a tool; AI Search grounding; FHIR access; terminology; de-id; consent. |
| **L3 — Grounding / Data** | Governed source of truth | Fabric + AHDS | OneLake medallion (bronze→gold); governed semantic models; Fabric Data Agents; AHDS FHIR/DICOM; de-identified zones. |
| **L2 — Model** | Models & model safety | Foundry | Model catalog & deployments; in-region / Data-Zone deployments; fine-tuning; model router; Content Safety. |
| **Cross — Trust & Governance** | Safe & auditable | Foundry + Azure | Foundry evaluations, guardrails, tracing/observability; Purview (classification, lineage, PHI scan); Defender for Cloud. |
| **Cross — Identity & Access** | Who can do what, on which data | Entra + Fabric | Entra ID; managed identities only (no keys); RBAC; Fabric RLS/OLS/CLS; Conditional Access; PIM; break-glass. |
| **L1 — Azure Infra / Secure Landing Zone** | Sovereign, private, residency-compliant envelope | Azure infra | Region-pinned; Private Link; customer-managed keys; policy-enforced sovereignty. **Assumed pre-existing — see scope.** |

---

## 7. Tech stack (locked)

- **Language:** Python.
- **Agent framework:** **Microsoft Agent Framework (MAF)** — the converged Semantic Kernel + AutoGen SDK. Code-first multi-agent orchestration, workflows, handoff, HITL.
- **Runtime:** MAF agents deployed onto **Foundry Agent Service** to inherit Entra Agent ID, guardrails, evals, and tracing (OpenTelemetry → App Insights).
- **Skills:** authored as **MCP servers** (Python), bound as MAF tools; reused across agents.
- **Data/grounding:** Fabric Data Agent + AHDS FHIR attached as tools/knowledge.
- **Delivery adapters:** Teams / M365 Copilot / custom app / REST via APIM — thin, over the same agents.

---

## 8. Scope boundaries — what we DO and DO NOT build

### We DO build
- **L4 skills** as reusable MCP servers.
- **L5 agents** as MAF code + manifest + eval suite + demo + ROI narrative.
- **Deployment bindings** (`azd`) that wire agents into an existing environment.
- **Synthetic datasets** grounded in authoritative public sources (see §9).

### We DO NOT build
- **The landing zone / infra (L1).** It is **assumed to already exist**. In customer POCs a
  **separate team owns the LZ** in the customer tenant. We only **bind** to it via parameters
  (resource IDs, subnet, key vault, FHIR endpoint, region) and RBAC role assignments.
  → No VNet / Private Link / CMK Bicep authoring by us.
- **The underlying Microsoft products** in §4 (we ride them, not rebuild them).

---

## 9. Grounding policy (per-agent, mandatory)

**Grounding source is a first-class, per-agent design decision — decided fresh for every
agent, not defaulted.** For demos we use **synthetic data grounded in information, protocols,
and datasets published by health authorities and governments** (e.g. CMS, CDC, WHO, NICE,
USPSTF, payer policy). The specific authoritative source **must be discussed and agreed
each time we build an agent.**

Every agent MUST include a `grounding.md` using this template:

```
Agent: <name>
Clinical/operational task: <what it decides or drafts>
Authoritative grounding sources:
  - <authority/govt body> — <dataset/protocol/guideline> — <URL / version / date>
Synthetic data plan: <generator (e.g. Synthea) + public schemas/value sets it conforms to>
Terminology / value sets used: <SNOMED / ICD-10 / LOINC / RxNorm subsets>
Freshness / versioning: <how source updates are tracked>
Out-of-scope / guardrails: <what the agent must NOT assert>
```

The eval golden set is derived from these same authoritative sources.

---

## 10. Repository structure

Each specialized agent is a **self-contained folder** — all of its grounding, config, data,
evals, and demo live in one place (not spread across one long shared doc). Generic, reusable
capability lives in `/skills/` as MCP servers shared by every agent.

```
/agents/<agent-name>/          # SELF-CONTAINED per specialized agent
  README.md           # what this agent is, the waste story, how to run
  agent.py            # MAF agent/workflow (Python)
  manifest.yaml       # model, instructions, bound MCP tools, policy
  grounding.md        # per-agent authoritative source brief (see §9)
  config/             # agent-specific rules (routing, completeness, etc.)
  data/               # SIMULATED synthetic data for this agent (no real PHI)
  eval/               # goldens from grounding sources + Foundry evals + guardrail config
  demo/               # click-through seller demo script
  value.md            # ROI narrative (baseline hrs/$ -> after)
  seller-brief.md     # generated LAST, on request, after the agent is approved (see §12)

/skills/              # MCP servers reused by every agent (generic, no agent-specific logic)
  common/             # shared helpers (FHIR models, simulation backend)
  fhir-access/        # read/write FHIR (AHDS / Fabric) — simulated backend for demo
  terminology/        # SNOMED CT-CA / ICD-10-CA / LOINC(pCLOCD) lookup + validation
  grounding/          # retrieval over the chosen guideline corpus (Azure AI Search)
  deid-consent/       # PHI de-identification + consent enforcement
  approval-hitl/      # human-in-the-loop approval primitive
  provider-directory/ # provider/location lookup (simulated PLR for demo)

/deploy/              # binds to an EXISTING landing zone (does NOT create one)
  azure.yaml          # azd project (per-agent selectable via AGENT env)
  bindings.bicepparam # inputs: foundry project id, vnet/subnet, key vault, FHIR endpoint, region
  main.bicep          # role assignments + connections against EXISTING LZ resources only
```

**First agent (in build): `agents/bcaan_autism_referral/`** — BC Autism Assessment Network
(BCAAN) referral + eConsult, grounded in CA:eReC + BC/BCAAN sources (see that folder's
`grounding.md`). (Folder uses underscores so it is importable as a Python package.)

This is a **monorepo**: all agents, shared skills, and deploy tooling live together.
Deployment is **per-agent selectable** — sellers/engineers choose which agent(s) to deploy
(e.g. `azd` targets a single `agents/<agent-name>`); the whole catalog is never force-deployed
as one unit.

### Deploy profiles
- **`demo`** — Microsoft tenant; seeds synthetic data; used for seller demos.
- **`poc`** — customer tenant; binds to their pre-existing LZ, region, CMK, and FHIR endpoint.
- **Cloud/sovereignty target:** **Commercial Azure only** for v1 (no Azure Government / EU Data Boundary yet).

### Primary delivery surface (L7)
**Microsoft Teams** is the primary demo surface for v1 (matches the Healthcare Agent
Orchestrator pattern and is the fastest to demo). Other adapters (M365 Copilot, custom app,
REST via APIM) are secondary and added later as thin adapters over the same agents.

---

## 11. The catalog entry (unit of reuse)

Every agent is the **same standardized bundle** (§10). Standardizing this bundle IS the
product — it makes the Nth agent as cheap to build and sell as the first. Do not deviate
from the bundle shape without updating this document.

## 12. Build loop (per agent)

1. **Grounding brief** — agree the authoritative grounding source (§9).
2. **Author** the MAF agent + bind shared MCP skills.
3. **Eval** against goldens derived from the grounding sources + attach guardrails.
4. **Demo** on synthetic data (seller click-through).
5. *Team reviews; iterate until satisfied.*
6. **Seller brief** — produced **only when explicitly prompted**, after the agent is approved.
   (1-page seller brief + demo script so non-engineers can run the demo.)

---

## 13. Conventions & guardrails for AI code editors

- **Ride, don't rebuild.** If a capability exists in a §4 product, integrate it — do not reimplement.
- **No landing-zone / networking IaC.** Bind to existing resources only (§8).
- **PHI-safe by default.** De-id, consent, RLS, and audit are horizontal skills, not afterthoughts. Never hardcode real PHI. Demos use synthetic, authority-grounded data only.
- **Managed identities only** — no keys/secrets in code or config.
- **Every agent needs a `grounding.md`** before code is considered complete (§9).
- **Every agent needs an eval suite** tied to its grounding sources before it ships.
- **Python + MAF + MCP** are the defaults; deviations must be justified and recorded here.
- Keep skills **generic and reusable**; agent-specific logic lives in the agent, not the skill.

---

## 14. Decision log

| # | Decision | Status |
|---|----------|--------|
| D1 | Build a catalog of healthcare AI agents for Microsoft SEs/sellers, not a platform | Locked |
| D2 | Ride existing Microsoft products (Foundry, Fabric, AHDS, Healthcare Agent Orchestrator/Service); do not rebuild | Locked |
| D3 | Division of labor: Fabric=data, Foundry=agent/eval control plane, MCP=interop, Copilot/app=delivery | Locked |
| D4 | Dual deploy: demo in Microsoft tenant (synthetic data), POC in customer tenant | Locked |
| D5 | Grounding source decided per-agent, from authoritative public (health-authority/government) sources; synthetic demo data | Locked |
| D6 | Tech stack: Python + Microsoft Agent Framework; skills as MCP servers; runtime on Foundry Agent Service | Locked |
| D7 | Landing zone is pre-existing / owned by a separate team; we only bind to it | Locked |
| D8 | Seller brief is the final, on-demand deliverable after agent approval | Locked |
| D9 | First agent to build: **Referral Management — BCAAN autism referral (BC)**, eReferral + eConsult, prod-ready | Locked |
| D10 | Region / sovereignty target: **Commercial Azure only** for v1 | Locked |
| D11 | Primary delivery surface: **Microsoft Teams** for v1 | Locked |
| D12 | **Monorepo** with **per-agent selectable deployment** | Locked |
| D13 | Build environment: **VS Code + GitHub Copilot** (context via `.github/copilot-instructions.md`) | Locked |

---

## 15. Open items (do not guess — resolve with the team)

- **BCAAN agent grounding is agreed** — see `agents/bcaan_autism_referral/grounding.md`
  (CA:eReC + BCAAN/CDBC + BC HIE/PLR + RACE/Pathways BC). Remaining sub-item: confirm access
  to non-public BC ministry artifacts (PLR, HIE Conformance v3.6) for the eventual POC; demo
  simulates them.
- **Real endpoint wiring** (AHDS/Fabric FHIR, PLR, EMR eReferral transports) — deferred; all
  simulated behind interfaces for v1.
- Anything else marked `OPEN`/`TBD` above.

---

## 16. Glossary

- **MAF** — Microsoft Agent Framework (Python/.NET code-first agent SDK; converged Semantic Kernel + AutoGen).
- **MCP** — Model Context Protocol; the interop contract exposing skills as tools.
- **Foundry** — Azure AI Foundry (model substrate + agent runtime + eval/safety/observability).
- **AHDS** — Azure Health Data Services (FHIR/DICOM).
- **Fabric Data Agent** — a Fabric capability that answers natural-language queries over governed OneLake data; attachable to a Foundry/MAF agent as a tool.
- **LZ** — Landing Zone (the secure, sovereign Azure environment; assumed pre-existing).
- **HITL** — Human-in-the-loop approval primitive.
- **PHI** — Protected Health Information.
- **SE** — Sales Engineer.
```
