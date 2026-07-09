# BC Autism Triage Copilot (specialized demo)

A bespoke, customer-specific demo for the **BC Autism Assessment Network (BCAAN) / Sunny Hill**
triage team. It turns a de-identified, OCR'd longitudinal chart into a **cited triage brief** —
a developmental-trajectory timeline, a DSM-5 domain map, and a differential (autism vs.
anxiety / intellectual disability / learning disorder) — so a triage clinician can decide the
pathway faster and more consistently, including at regional centres without on-site psychiatry.

> The assistant **surfaces and cites** evidence. A **clinician decides** the pathway.
> It never diagnoses. All demo data is **synthetic** (no PHI).

This lives under `/specialized` (bespoke builds), separate from the reusable `/agents` catalog.

## Layout
| Path | What |
|---|---|
| `grounding.md` | Authoritative-source brief (per PROJECT_GROUNDING.md §9); DSM-5/licensing notes |
| `agent.py` | Triage pipeline: de-id + consent → assemble brief → faithfulness gate → HITL |
| `config/` | SIMULATED triage rubric + DSM-5 domain concepts (swapped for the real ones at POC) |
| `data/cases/` | 20 synthetic longitudinal cases with documents, seeded briefs, and real citations |
| `data/*.json` | Seed `decisions`, `qa_log`, and clinician roster (see `DATA_SYNTHESIS.md`) |
| `app/` | Delivery surface: React (Vite) + FastAPI, single container, on Azure Container Apps |
| `app/backend/seed_cosmos.py` | Loads the synthetic data into Cosmos DB for NoSQL (keyless) |
| `DATA_SYNTHESIS.md` | What synthetic data was generated and why |

## Run the agent pipeline (no Azure)
```bash
pip install -e ".[dev]"
python -m specialized.bc_autism_triage.agent --case sam-t
```

## Run the app locally
Backend (serves the API on :8000):
```bash
pip install -r specialized/bc_autism_triage/app/requirements.txt
uvicorn specialized.bc_autism_triage.app.backend.main:app --reload --port 8000
```
Frontend (Vite dev server on :5173, proxies /api → :8000):
```bash
cd specialized/bc_autism_triage/app/frontend
npm install
npm run dev
```

## Container (single image: SPA + API)
```bash
# build context is the repo root
docker build -f specialized/bc_autism_triage/app/Dockerfile -t bc-autism-triage .
docker run -p 8000:8000 bc-autism-triage
# open http://localhost:8000
```

## Data strategy (hybrid)
- **Seeded** briefs, timelines, and citations render deterministically (the guided walkthrough
  never fails; every citation resolves to a real page + snippet). All 20 cases pass the
  faithfulness gate. See `DATA_SYNTHESIS.md`.
- **Live** "ask the record" chat uses Azure OpenAI (`gpt-4.1`) via managed identity when
  configured, with a strict grounded prompt; falls back to a deterministic grounded answer
  offline. See `app/backend/llm.py`.
- **Operational data** (clinician decisions + AI Q&A) reads from and writes to **Cosmos DB for
  NoSQL** when `STORE_BACKEND=cosmos`, and falls back to the seeded JSON otherwise. See
  `app/backend/store.py` and `app/backend/cosmos.py`.

## Data store (Cosmos DB for NoSQL)
Set these to persist operational data to Cosmos (keyless — Entra ID / managed identity):
```
STORE_BACKEND=cosmos
COSMOS_ENDPOINT=https://cosmos-bcaan-triage-cwbc.documents.azure.com:443/
COSMOS_DATABASE=triage
```
Database `triage` has containers `cases` (`/id`), `decisions` (`/caseId`), `qa_log` (`/caseId`).
Seed it (requires the Cosmos SQL data-plane role + network line-of-sight to the account):
```bash
python -m specialized.bc_autism_triage.app.backend.seed_cosmos
```

## Azure (deployment)
The single-container image runs on **Azure Container Apps** (Canada Central) with:
- **External ingress** → public FQDN; **VNet-integrated** environment for private egress.
- **System-assigned managed identity** granted the Cosmos DB SQL **Data Contributor** role
  (data-plane), plus `Cognitive Services OpenAI User` for the live chat at POC.
- A **private endpoint** to the Cosmos account (public network access is disabled by policy);
  private DNS zone `privatelink.documents.azure.com` linked to the VNet.
- Image built with `az acr build` (no local Docker) and pulled via managed identity.

### Live demo
**https://ca-bcaan-triage.kindground-f0bb7cf8.canadacentral.azurecontainerapps.io**

### Deployed resources (`rg-bcaan_autism_referral`, Canada Central)
| Resource | Name |
|---|---|
| Cosmos DB for NoSQL | `cosmos-bcaan-triage-cwbc` (db `triage`; keyless; public access disabled) |
| Container registry | `acrbcaancwbc` |
| Container Apps env | `cae-bcaan-cwbc` (VNet-integrated, external ingress) |
| Container app | `ca-bcaan-triage` (system-assigned MI → Cosmos SQL Data Contributor) |
| VNet | `vnet-bcaan-cwbc` (`snet-aca` delegated, `snet-pe` for private endpoints) |
| Private endpoint + DNS | `pe-cosmos-bcaan` + `privatelink.documents.azure.com` |

### Reproduce the deploy (sketch)
```bash
# 1) Cosmos: account + db + containers (serverless, keyless, Canada Central)
az cosmosdb create -g rg-bcaan_autism_referral -n cosmos-bcaan-triage-cwbc \
  --locations regionName=canadacentral --capabilities EnableServerless
az cosmosdb sql database create -g rg-bcaan_autism_referral -a cosmos-bcaan-triage-cwbc -n triage
# containers: cases (/id), decisions (/caseId), qa_log (/caseId)

# 2) Image (cloud build; no local Docker), context = repo root
az acr create -g rg-bcaan_autism_referral -n acrbcaancwbc --sku Standard
az acr build -r acrbcaancwbc -t bc-autism-triage:v2 -f specialized/bc_autism_triage/app/Dockerfile .

# 3) VNet + private endpoint to Cosmos + private DNS (account is public-access-disabled)
# 4) VNet-integrated Container Apps env (external ingress) + the container app (system MI)
# 5) Grant the app's identity the Cosmos SQL "Data Contributor" data-plane role
az cosmosdb sql role assignment create -g rg-bcaan_autism_referral -a cosmos-bcaan-triage-cwbc \
  --role-definition-id 00000000-0000-0000-0000-000000000002 --principal-id <app-mi> --scope "/"
# 6) Seed: the app self-seeds on startup (SEED_ON_STARTUP=1) from inside the VNet, or run
#    python -m specialized.bc_autism_triage.app.backend.seed_cosmos from within the VNet.
```

See `DATA_SYNTHESIS.md` for the data and the repo `README.md` for the catalog overview.
