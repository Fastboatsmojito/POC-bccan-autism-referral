"""Case + decision + Q&A store.

The synthetic JSON in ``data/`` is always the source of truth for the guided demo, so the
walkthrough never fails. When ``STORE_BACKEND=cosmos`` and the account is reachable, the
operational data (clinician decisions and AI Q&A interactions) is read from and written to
Cosmos DB for NoSQL via managed identity — that is where live data lands in Azure. Cases
stay JSON-backed (they carry the citations that the faithfulness gate validates), and are
mirrored into Cosmos by ``seed_cosmos.py`` for the "your data in Cosmos" story.

If Cosmos is not configured or not reachable, decisions and Q&A fall back to the seeded
JSON plus an in-memory session log.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from specialized.bc_autism_triage import agent

from . import cosmos
from .settings import settings

_DATA_DIR = Path(agent.__file__).parent / "data"

# Decision fields surfaced to the frontend.
_DECISION_FIELDS = ("case_id", "pathway", "rationale", "decided_by", "decided_utc")


def _load_seed(name: str, key: str) -> list[dict[str, Any]]:
    path = _DATA_DIR / name
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8")).get(key, [])
    except Exception:  # noqa: BLE001
        return []


# Seeded history (always available) + this session's writes when Cosmos is off.
_DECISIONS: list[dict[str, Any]] = [dict(d) for d in _load_seed("decisions.json", "decisions")]
_QA_LOG: list[dict[str, Any]] = [dict(q) for q in _load_seed("qa_log.json", "qa_log")]


def _pseudonym_map() -> dict[str, str]:
    return {row["id"]: row["pseudonym"] for row in agent.list_cases()}


# --- Cases -------------------------------------------------------------------


def list_cases() -> list[dict[str, Any]]:
    return agent.list_cases()


def get_case(case_id: str) -> dict[str, Any]:
    return agent.load_case(case_id)


def get_case_brief(case_id: str) -> dict[str, Any]:
    """Run the triage pipeline (de-id + faithfulness gate) and return the full payload."""
    case = agent.load_case(case_id)
    result = agent.run(case)
    return {
        "id": case["id"],
        "pseudonym": case["pseudonym"],
        "age": case["age"],
        "health_authority": case["health_authority"],
        "referrer_role": case.get("referrer_role"),
        "signal": case["signal"],
        "documents": case["documents"],
        "brief": case["brief"],
        "citations": case["citations"],
        "deid_removed_counts": result.deid_removed_counts,
        "unresolved_citations": result.unresolved_citations,
        "approval": result.approval,
    }


def resolve_citation(case_id: str, citation_id: str) -> dict[str, Any] | None:
    return agent.resolve_citation(agent.load_case(case_id), citation_id)


# --- Decisions ---------------------------------------------------------------


def _decision_view(entry: dict[str, Any], names: dict[str, str]) -> dict[str, Any]:
    view = {k: entry.get(k) for k in _DECISION_FIELDS}
    view["pseudonym"] = names.get(view["case_id"], view["case_id"])
    view["persisted"] = entry.get("persisted", "memory")
    return view


def record_decision(case_id: str, pathway: str, rationale: str, decided_by: str) -> dict[str, Any]:
    entry = {
        "id": str(uuid.uuid4()),
        "caseId": case_id,
        "case_id": case_id,
        "pathway": pathway,
        "rationale": rationale,
        "decided_by": decided_by,
        "decided_utc": datetime.now(timezone.utc).isoformat(),
        "persisted": "memory",
    }
    if settings.cosmos_configured:
        container = cosmos.get_container("decisions")
        if container is not None:
            try:
                container.create_item(entry)
                entry["persisted"] = "cosmos"
            except Exception:  # noqa: BLE001 - never fail the demo on a DB hiccup
                pass
    if entry["persisted"] != "cosmos":
        _DECISIONS.append(entry)
    if settings.use_postgres and settings.pg_host:
        try:
            _persist_decision_pg(entry)
            entry["persisted"] = "postgres"
        except Exception:  # noqa: BLE001
            pass
    names = _pseudonym_map()
    return _decision_view(entry, names)


def _cosmos_decisions(case_id: str | None) -> list[dict[str, Any]] | None:
    """Read decisions from Cosmos (newest first), or None if unavailable."""
    if not settings.cosmos_configured:
        return None
    container = cosmos.get_container("decisions")
    if container is None:
        return None
    try:
        if case_id is None:
            rows = list(
                container.query_items(
                    query="SELECT * FROM c ORDER BY c.decided_utc DESC",
                    enable_cross_partition_query=True,
                )
            )
        else:
            rows = list(
                container.query_items(
                    query="SELECT * FROM c WHERE c.caseId=@id ORDER BY c.decided_utc DESC",
                    parameters=[{"name": "@id", "value": case_id}],
                    partition_key=case_id,
                )
            )
        return rows
    except Exception:  # noqa: BLE001
        return None


def _memory_decisions(case_id: str | None) -> list[dict[str, Any]]:
    rows = _DECISIONS if case_id is None else [d for d in _DECISIONS if d["case_id"] == case_id]
    # Newest first, by timestamp (seed data is authored oldest-first).
    return sorted(rows, key=lambda d: d.get("decided_utc", ""), reverse=True)


def list_all_decisions(case_id: str | None = None) -> list[dict[str, Any]]:
    """All logged decisions (most recent first), optionally filtered by record."""
    names = _pseudonym_map()
    rows = _cosmos_decisions(case_id)
    if rows is None:
        rows = _memory_decisions(case_id)
    return [_decision_view(r, names) for r in rows]


def decisions_for(case_id: str) -> list[dict[str, Any]]:
    return list_all_decisions(case_id)


# --- AI Q&A interactions -----------------------------------------------------


def record_qa(case_id: str, question: str, result: dict[str, Any]) -> None:
    """Persist an AI Q&A interaction (best-effort). Where the interaction lands in Azure."""
    entry = {
        "id": str(uuid.uuid4()),
        "caseId": case_id,
        "case_id": case_id,
        "question": question,
        "answer": result.get("answer", ""),
        "sources": result.get("sources", []),
        "mode": result.get("mode", "offline"),
        "asked_utc": datetime.now(timezone.utc).isoformat(),
    }
    if settings.cosmos_configured:
        container = cosmos.get_container("qa_log")
        if container is not None:
            try:
                container.create_item(entry)
                return
            except Exception:  # noqa: BLE001
                pass
    _QA_LOG.append(entry)


def qa_for(case_id: str) -> list[dict[str, Any]]:
    """Prior AI Q&A for a record (most recent first)."""
    if settings.cosmos_configured:
        container = cosmos.get_container("qa_log")
        if container is not None:
            try:
                return list(
                    container.query_items(
                        query="SELECT * FROM c WHERE c.caseId=@id ORDER BY c.asked_utc DESC",
                        parameters=[{"name": "@id", "value": case_id}],
                        partition_key=case_id,
                    )
                )
            except Exception:  # noqa: BLE001
                pass
    rows = [q for q in _QA_LOG if q["case_id"] == case_id]
    return sorted(rows, key=lambda q: q.get("asked_utc", ""), reverse=True)


# --- Legacy Postgres persistence (optional) ----------------------------------


def _pg_connection():
    """Open a Postgres connection using an Entra access token (managed identity)."""
    import psycopg
    from azure.identity import DefaultAzureCredential

    token = DefaultAzureCredential(exclude_interactive_browser_credential=True).get_token(
        "https://ossrdbms-aad.database.windows.net/.default"
    )
    return psycopg.connect(
        host=settings.pg_host,
        dbname=settings.pg_database,
        user=settings.pg_user,
        password=token.token,
        sslmode="require",
    )


def _persist_decision_pg(entry: dict[str, Any]) -> None:
    with _pg_connection() as conn, conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS triage_decisions (
                id SERIAL PRIMARY KEY,
                case_id TEXT NOT NULL,
                pathway TEXT NOT NULL,
                rationale TEXT,
                decided_by TEXT,
                decided_utc TIMESTAMPTZ NOT NULL
            )
            """
        )
        cur.execute(
            "INSERT INTO triage_decisions (case_id, pathway, rationale, decided_by, decided_utc)"
            " VALUES (%s, %s, %s, %s, %s)",
            (entry["case_id"], entry["pathway"], entry["rationale"], entry["decided_by"], entry["decided_utc"]),
        )
        conn.commit()
