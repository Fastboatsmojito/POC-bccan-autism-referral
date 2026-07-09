# How the BCAAN Autism Referral agent works

A plain-language write-up of what this agent actually does, end to end. For the file map and
run commands see [`README.md`](./README.md); for the authoritative sources see
[`grounding.md`](./grounding.md).

---

## 1. The job in one sentence

Given a provider's request to refer a child for an autism/neurodevelopmental assessment in BC,
the agent **turns a messy, free-text referral into a complete, correctly-routed, coded, and
structured referral packet — and flags anything that would get it bounced — while a human makes
the final call.**

It is a **coordination assistant**, not a clinician. It never diagnoses and never submits
anything on its own.

## 2. Why it exists (the problem it removes)

Referring a child for autism assessment in BC is slow and error-prone:
- **5 different health-authority fax forms** — you must pick the right one by the child's home community.
- **Two overlapping programs** — BCAAN (autism) vs CDBC (complex developmental/behavioural, incl. FASD).
- **Strict completeness rules** — e.g. a child over age 5 needs a community-provider letter; the
  consult report must be based on direct interaction (not a phone call).
- **Consequences of getting it wrong** — the referral is **declined** or returned as **"need more
  info"** weeks later, adding months to a **12–48 month** wait.

The agent catches those problems **before submission**, which is where the time and money are lost.

## 3. What it takes in and what it gives back

**Input:** a referral "intake" — the child's basic facts (age, BC residency, health authority),
who is referring, the clinical concern in free text, and which supporting documents exist. In the
demo this is a JSON scenario; in production it comes from the EMR/eReferral message.

**Output:** a structured result containing:
- an eligibility decision,
- the chosen **program** (BCAAN or CDBC) and **why**,
- the correct **destination + form** for that health authority,
- a **list of completeness gaps** (what's missing before it can be sent),
- a **coded referral reason** (ICD-10-CA / SNOMED CT-CA),
- an **eConsult recommendation** (when advice may avoid a full referral),
- a **CA:eReC FHIR ServiceRequest** (the interoperable, structured referral),
- **citations** to the BC source documents behind each decision, and
- a **pending human approval** — nothing is final until a person signs off.

## 4. The steps it runs (the pipeline)

The orchestrator is the **Referral Coordinator**. It runs these steps in order:

1. **Consent + de-identification (safety first).**
   Before touching the free-text clinical note, it checks consent (fail-closed — no consent, no
   processing) and strips/pseudonymizes direct identifiers (phone, email, health number).

2. **Intake → structured referral.**
   Converts the request into a **FHIR R4 `ServiceRequest`** shaped to the pan-Canadian CA:eReC
   standard (status `draft`, the subject, requester, reason, and de-identified note).

3. **Eligibility check.**
   Confirms the child is **under 19** and a **BC resident**. If not, it says so and why.

4. **Routing / triage (BCAAN vs CDBC).**
   Applies transparent rules: prenatal substance exposure or a broad multi-domain picture →
   **CDBC**; a primary autism query → **BCAAN** (default BCAAN otherwise). It records the exact
   rule that fired as the rationale.

5. **Destination + form selection.**
   Uses the (simulated) provider directory to find the right assessment centre and the correct
   **health-authority form** for the child's community.

6. **Completeness validation.**
   Checks the packet against the program's requirements (`config/completeness.yaml`): completed
   form, direct-interaction consult report, developmental/medical history, the **age > 5
   community-provider letter**, and (for CDBC) hearing/vision testing. Anything missing is
   returned as a **gap to fix before sending**.

7. **Urgency triage.**
   If an acute mental-health risk is present, it **redirects** to urgent services rather than the
   (months-long) assessment pathway.

8. **Reason coding.**
   Codes the referral reason to **SNOMED CT-CA / ICD-10-CA** and validates it against the
   referral-reason value set.

9. **eConsult advisor.**
   If the question is advice-seeking, the case is uncertain, or the packet is incomplete, it
   recommends a **provider-to-provider eConsult** (e.g. RACE / developmental pediatrics) that may
   resolve the question **without** adding to the assessment queue.

10. **Grounding citations.**
    Pulls the supporting passages from the BC source corpus so every recommendation is traceable.

11. **Human-in-the-loop approval.**
    Assembles the packet and creates a **pending approval**. A coordinator/provider reviews and
    approves in Teams before anything is finalized or transmitted. **This gate is mandatory.**

## 5. A worked example

**Scenario:** an 8-year-old in Vancouver Coastal Health, referred by a nurse practitioner for
suspected autism, but **no community-provider letter** is attached.

The agent:
- structures the referral as a CA:eReC `ServiceRequest`,
- routes to **BCAAN** ("primary suspected autism query"),
- picks the **VCH & Fraser form / Sunny Hill triage** destination,
- flags one **completeness gap**: *"Community-provider letter (required for age > 5)"*,
- codes the reason (SNOMED CT-CA autism concept),
- recommends an **eConsult first** because the packet is incomplete,
- cites the BCAAN requirements + routing source documents, and
- creates a **pending approval**.

Net effect: the missing letter is caught **now**, instead of a decline arriving weeks later and
pushing the family further down a multi-year waitlist.

## 6. What it deliberately does NOT do

- It does **not** diagnose autism or make any clinical determination.
- It does **not** decide funding/benefit eligibility.
- It does **not** auto-submit or transmit a referral — a human always approves first.
- It does **not** use real patient data in demos — everything is synthetic.

## 7. Demo vs production (same behaviour, different backends)

- **Demo (offline):** deterministic pipeline over synthetic scenarios; simulated FHIR, provider
  directory, and grounding — runs with zero Azure setup.
- **Production:** the same steps run as a Microsoft Agent Framework agent on **Foundry Agent
  Service** with the shared skills bound as **MCP tools**, real **FHIR (AHDS/Fabric)** and **PLR**
  behind the same interfaces, guardrails/evals/tracing from Foundry, and delivery through
  **Microsoft Teams** — all in Canada regions on the existing landing zone.
