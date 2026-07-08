# Shared MCP skills

Generic, reusable capabilities exposed as **Model Context Protocol (MCP)** servers. Agents
bind these as tools (MAF MCP tool connections). Keep these **agent-agnostic** — no
BCAAN/scenario-specific logic here (that lives in the agent's `config/`).

| Skill (package) | MCP name | Purpose | Demo backend |
|---|---|---|---|
| `fhir_access` | `fhir-access` | Read/write FHIR R4 (ServiceRequest, Task, Condition, Observation, DocumentReference) | In-memory FHIR store (AHDS/Fabric later) |
| `terminology` | `terminology` | Lookup/validate ICD-10-CA, SNOMED CT-CA, LOINC/pCLOCD | Local value-set subset |
| `grounding` | `grounding` | Retrieval over the guideline corpus with citations | Local keyword search (Azure AI Search later) |
| `deid_consent` | `deid-consent` | PHI de-identification + consent enforcement (fail-closed) | Deterministic pseudonymization |
| `approval_hitl` | `approval-hitl` | Human-in-the-loop approval before finalize/transmit | In-process queue (Teams card later) |
| `provider_directory` | `provider-directory` | Referral destinations + forms + eConsult options | Synthetic PLR directory |

## Run a skill locally

```bash
python -m skills.fhir_access.server
python -m skills.terminology.server
python -m skills.grounding.server
python -m skills.deid_consent.server
python -m skills.approval_hitl.server
python -m skills.provider_directory.server
```

Each server uses stdio transport by default. `skills/common/` holds shared config (run mode,
managed-identity credential) and the FHIR store abstraction.

> **SIMULATED** boundaries are marked in code. Swap in real Azure endpoints via `.env`
> (`HCAI_RUN_MODE=azure` + endpoints) without changing the tool interfaces.
