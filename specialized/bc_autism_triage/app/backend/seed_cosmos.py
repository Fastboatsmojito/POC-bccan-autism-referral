"""Seed the synthetic data into Cosmos DB for NoSQL (keyless / managed identity).

Populates three containers in the ``triage`` database:
  * ``cases``     — the full synthetic case documents (id partition key)
  * ``decisions`` — the seeded append-only clinician decision log (caseId partition key)
  * ``qa_log``    — the seeded grounded AI Q&A interactions (caseId partition key)

The demo app keeps reading cases from JSON (they carry the citations the faithfulness gate
validates); this mirrors them into Cosmos so the "your data landed in Cosmos" story is real,
and it loads the decision + Q&A history so the app reads live data from Cosmos.

Run (from the repo root, with the env below and ``az login`` / a managed identity that has
the Cosmos SQL data-plane role):

    $env:STORE_BACKEND="cosmos"
    $env:COSMOS_ENDPOINT="https://cosmos-bcaan-triage-cwbc.documents.azure.com:443/"
    python -m specialized.bc_autism_triage.app.backend.seed_cosmos
"""

from __future__ import annotations

import json
from pathlib import Path

from specialized.bc_autism_triage import agent

from . import cosmos
from .settings import settings

_DATA_DIR = Path(agent.__file__).parent / "data"


def _slug(value: str) -> str:
    return "".join(c if c.isalnum() else "-" for c in value)


def _upsert_all(container_name: str, items: list[dict]) -> int:
    container = cosmos.get_container(container_name)
    if container is None:
        raise RuntimeError(
            f"Cosmos container '{container_name}' unavailable. "
            "Check STORE_BACKEND=cosmos, COSMOS_ENDPOINT, and your data-plane role assignment."
        )
    for item in items:
        container.upsert_item(item)
    return len(items)


def seed() -> dict[str, int]:
    if not settings.cosmos_configured:
        raise RuntimeError("Set STORE_BACKEND=cosmos and COSMOS_ENDPOINT before seeding.")

    cases = [agent.load_case(row["id"]) for row in agent.list_cases()]
    n_cases = _upsert_all("cases", cases)

    # Deterministic ids => re-seeding upserts in place (idempotent, no duplicates).
    raw_decisions = json.loads((_DATA_DIR / "decisions.json").read_text(encoding="utf-8"))["decisions"]
    decisions = [
        {
            "id": f"seed-{d['case_id']}-{_slug(d['decided_utc'])}",
            "caseId": d["case_id"],
            **d,
            "persisted": "cosmos",
        }
        for d in raw_decisions
    ]
    n_decisions = _upsert_all("decisions", decisions)

    raw_qa = json.loads((_DATA_DIR / "qa_log.json").read_text(encoding="utf-8"))["qa_log"]
    qa = [
        {"id": f"seed-{q['case_id']}-{_slug(q['asked_utc'])}", "caseId": q["case_id"], **q}
        for q in raw_qa
    ]
    n_qa = _upsert_all("qa_log", qa)

    return {"cases": n_cases, "decisions": n_decisions, "qa_log": n_qa}


if __name__ == "__main__":
    counts = seed()
    print(
        f"Seeded Cosmos: {counts['cases']} cases, "
        f"{counts['decisions']} decisions, {counts['qa_log']} Q&A interactions."
    )
