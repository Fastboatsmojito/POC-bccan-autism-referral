# Synthetic data — what was generated and why

Everything in this demo is **fabricated**. There is **no PHI** and no real patient, clinician,
or record. The data exists so the BCAAN / Sunny Hill triage workflow can be exercised
end-to-end — including the safety gates and the "click a citation → see the source page"
loop — without touching real health information.

> The assistant **surfaces and cites** evidence. A **clinician decides** the pathway.
> It never diagnoses. All data below is synthetic.

## Why it is shaped this way

The triage value proposition is *reading a messy longitudinal chart and surfacing the few
things that matter, each traceable to a source*. To demonstrate that credibly, the synthetic
data is built so that:

- **Every surfaced claim resolves to a real page + snippet.** Each case carries `documents`
  (with page text) and `citations`; each citation's `snippet` is an exact substring of the
  referenced page. The agent's **faithfulness gate** (`agent.py`) rejects any brief claim
  whose citation does not resolve. All 20 cases pass this gate.
- **The cohort is realistically varied**, so triage judgement (not a single happy path) is on
  display: clear autism presentations, genuine differentials, and incomplete packets that
  should pause for more information.
- **The operational data tells a story over time** — an append-only decision log with real
  clinician disagreement/updates, and a grounded Q&A history.

## 1. Cases — `data/cases/*.json` (20 total)

Synthetic children, youth, and one young adult (**ages 2–18**, within the service's 0–19
scope). Three cases pre-date this build (`sam-t`, `river-m`, `ade-k`); this build added 17.

| Dimension | Coverage |
|---|---|
| **Signal** | `autism_likely` (multi-domain, cross-setting evidence), `consider_differential` (a competing explanation is better supported), `needs_info` (packet incomplete) |
| **Age** | 2–18 (early-years screening through adolescent/young-adult presentations) |
| **Health authority** | Fraser Health, Vancouver Coastal, Interior Health, Island Health, Northern Health, Provincial (Sunny Hill) |
| **Referrer** | Pediatrician, GP, public health nurse, school psychologist, SLP, nurse practitioner |
| **Differentials modelled** | ADHD, developmental language disorder, global developmental delay / intellectual disability, anxiety / camouflaging, trauma-related presentation, FASD, hearing impairment (rule-out) |
| **Gaps modelled** | missing audiology, no structured observation, outdated records, rural access barriers, absent childhood-onset corroboration |

Each case document has this shape (abridged):

```jsonc
{
  "id": "eli-r", "pseudonym": "Eli R.", "age": 4,
  "health_authority": "Northern Health", "referrer_role": "Pediatrician",
  "signal": "autism_likely", "consent_on_record": true,
  "documents": [{ "id": "doc1", "title": "...", "year": 2024,
                  "pages": [{ "page": 1, "text": "…source text…" }] }],
  "brief": {
    "key_points": [{ "n": 1, "kind": "finding|gap", "text": "…", "citations": ["c1"] }],
    "timeline":   [{ "year": 2024, "label": "…", "note": "…", "doc": "doc1" }],
    "dsm5":       [{ "domain": "social_communication", "level": "high", "score": 0.9 }],
    "differential": [{ "label": "ADHD", "strength": "strong", "citations": ["c2"] }],
    "expert_note": "…triage reasoning…"
  },
  "citations": [{ "id": "c1", "doc": "doc1", "page": 1, "label": "…", "snippet": "…exact substring…" }]
}
```

Notes:
- `consent_on_record: true` on every case — the de-identify/consent gate runs as step 0
  (fail-closed) and would block a case without consent. Some documents contain a fake phone
  number so the de-identification counter is non-zero and visible in the UI.
- DSM-5 domains are referenced as **concepts** (see `config/dsm5_domains.yaml`), never
  reproduced verbatim, respecting APA copyright.

## 2. Decisions — `data/decisions.json` (17 entries)

An append-only clinician decision log spanning mid-June to early-July 2026, across 15 cases.
Pathways: `proceed`, `redirect`, `econsult`, `more_info`. Deliberately includes **two
pathway changes** to exercise the "Changed" flag and the current-disposition logic:

- `eli-r`: `more_info` → `proceed` (missing audiology arrived, then booked).
- `marcus-d`: `econsult` → `redirect` (eConsult clarified ADHD as primary).

Decisions are attributed to named clinicians and carry a free-text rationale.

## 3. AI Q&A log — `data/qa_log.json` (10 entries)

Grounded question/answer pairs across 8 cases, each answer citing the relevant citation ids
(e.g. `[c2][c4]`). These seed the "AI interactions" history and demonstrate that answers stay
tied to the record.

## 4. Clinician roster — `data/clinicians.json` (6)

Six fictional triage clinicians (pediatricians, a developmental pediatrician, a triage nurse,
a psychologist, an SLP, and a triage lead) used as decision authors.

## Where the data lives (Azure)

`seed_cosmos.py` mirrors this data into **Cosmos DB for NoSQL** (`triage` database) in
**Canada Central** (data residency):

| Container | Partition key | Seeded from |
|---|---|---|
| `cases` | `/id` | `data/cases/*.json` |
| `decisions` | `/caseId` | `data/decisions.json` (+ live decisions logged in the app) |
| `qa_log` | `/caseId` | `data/qa_log.json` (+ live Q&A logged in the app) |

The app keeps **reading cases from JSON** (they carry the citations the faithfulness gate
validates) and reads/writes the **operational** data (decisions, Q&A) from Cosmos when
`STORE_BACKEND=cosmos`. If Cosmos is unreachable, it falls back to the seeded JSON so the
guided demo never fails. The Cosmos account is keyless (Entra ID / managed identity only) and
private-endpoint-only.

## Guardrails reflected in the data

- No case asserts a diagnosis; `signal` is an evidence-strength cue, not a determination.
- Every `key_point` / `differential` claim carries citations that resolve to a source page.
- `needs_info` cases intentionally withhold evidence so the right triage action is to pause.
- No real names, identifiers, institutions, or dates of birth are used.
