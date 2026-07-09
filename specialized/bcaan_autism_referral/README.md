# BCAAN Autism Referral agent (BC)

**Agent #1** in the catalog. Intakes, validates, routes, and structures pediatric autism /
neurodevelopmental referrals to **BCAAN** (or **CDBC**) across BC health authorities, offers an
**eConsult** alternative, and keeps a **human in the loop**. eReferral + eConsult, built on
**CA:eReC (FHIR R4)**. Drafts only — it never diagnoses and never auto-submits.

Self-contained folder (everything about this agent lives here):

| Path | What |
|---|---|
| `HOW_IT_WORKS.md` | Plain-language write-up of what the agent does, step by step |
| `grounding.md` | Authoritative BC/Canada sources (CA:eReC, BCAAN/CDBC, PLR, RACE/Pathways) |
| `agent.py` | Referral Coordinator (deterministic demo pipeline + MAF/Foundry prod stub) |
| `manifest.yaml` | Model + connected agents + bound MCP tools + policy |
| `config/routing.yaml` | BCAAN vs CDBC + referrer rules + eligibility |
| `config/completeness.yaml` | Required docs/fields (age > 5 letter, consult report, …) |
| `data/` | Synthetic referral scenarios (no PHI) |
| `eval/` | Goldens + eval suite + guardrail intent |
| `demo/` | Seller click-through script |
| `value.md` | ROI narrative |

## Run locally (simulation, no Azure)
```bash
pip install -e ".[dev]"
copy .env.example .env
python -m agents.bcaan_autism_referral.agent --scenario missing_community_letter
python -m agents.bcaan_autism_referral.eval.eval_suite
```

## How it maps to production
- **Runtime:** `runtime.py` runs a Microsoft Agent Framework `ChatAgent` on **Foundry Agent
  Service** (Entra Agent ID, guardrails, evals, tracing) with the MCP skills bound as tools.
  It falls back to the deterministic `agent.py` pipeline offline. Single entry point:
  `runtime.handle_message()` / `ahandle_message()`.
- **Tools:** the shared MCP skills in `/skills` (FHIR, terminology, grounding, de-id/consent,
  HITL, provider directory).
- **Delivery:** `delivery/teams` — a thin Teams bot that routes to `runtime.ahandle_message()`.
- **Data:** simulated FHIR + PLR today; bind AHDS/Fabric FHIR + BC PLR via `.env`
  (`HCAI_RUN_MODE=azure`) with **no interface changes**.
- **Deploy:** `/deploy` binds into an **existing** landing zone (Canada regions).

## Scope (v1)
**In:** intake → completeness → routing/triage → reason coding → eConsult advice → draft packet
→ HITL approval, with CA:eReC structuring. **Out:** real transmission to an EHR, funding/benefit
determinations, any autonomous clinical decision.

See the catalog-wide rules in [`../../PROJECT_GROUNDING.md`](../../PROJECT_GROUNDING.md).
