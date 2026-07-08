# Seller demo script — BCAAN Autism Referral

**Audience:** BC health authority / provider org. **Surface (v1):** Microsoft Teams.
**Duration:** ~7 minutes. **Data:** synthetic (no PHI).

## Setup (once)
```bash
pip install -e ".[dev]"
copy .env.example .env            # leave Azure blank -> simulation mode
```

## The narrative (run these scenarios live)

### 1. "The happy path" — structure + routing (30s)
```bash
python -m agents.bcaan_autism_referral.agent --scenario happy_path
```
Point out: the free-text note becomes a **CA:eReC FHIR ServiceRequest**, routed to **BCAAN /
Fraser Health** with the correct form, reason **coded** (SNOMED CT-CA), and a **pending human
approval** — nothing auto-submits.

### 2. "The bounce-back we prevented" — completeness (90s)
```bash
python -m agents.bcaan_autism_referral.agent --scenario missing_community_letter
```
Punchline: child is 8 → the agent flags the **missing community-provider letter** *before*
submission. Today this is a decline weeks later and months added to a 12–48 month wait.

### 3. "Right program, first time" — routing (60s)
```bash
python -m agents.bcaan_autism_referral.agent --scenario wrong_program_cdbc
```
FASD + multi-domain picture → routed to **CDBC**, not BCAAN, and flags missing hearing/vision.

### 4. "Avoid the referral entirely" — eConsult (60s)
```bash
python -m agents.bcaan_autism_referral.agent --scenario econsult_instead
```
Uncertain, advice-seeking case → recommends an **eConsult (RACE / developmental pediatrics)**
instead of adding to the assessment queue.

### 5. "Trust it" — evals + guardrails (90s)
```bash
python -m agents.bcaan_autism_referral.eval.eval_suite
```
Show the grounded citations, the eval pass, and the guardrail intent (`eval/guardrails.yaml`):
no diagnosis, PHI-safe, human-in-the-loop, faithful to BC sources.

## Close
"Simulated data today; in a POC this binds to your FHIR + PLR in **your** tenant, in **Canada**
regions, on the landing zone your team already runs."
