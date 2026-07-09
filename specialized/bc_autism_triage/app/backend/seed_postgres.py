"""Seed the synthetic cases into Postgres (customer-tenant story).

Loads the JSON cases into a `cases` table (jsonb). Reads stay JSON-backed for the guided
demo; this exists so the POC can show data landing in the provisioned Postgres.

Run (with PGHOST/PGDATABASE/PGUSER set and managed identity / az login available):
    USE_POSTGRES=1 python -m specialized.bc_autism_triage.app.backend.seed_postgres
"""

from __future__ import annotations

import json

from specialized.bc_autism_triage import agent

from .store import _pg_connection  # noqa: PLC2701 - internal reuse is intentional


def seed() -> int:
    cases = [agent.load_case(row["id"]) for row in agent.list_cases()]
    with _pg_connection() as conn, conn.cursor() as cur:
        cur.execute(
            "CREATE TABLE IF NOT EXISTS cases (id TEXT PRIMARY KEY, doc JSONB NOT NULL)"
        )
        for case in cases:
            cur.execute(
                "INSERT INTO cases (id, doc) VALUES (%s, %s) "
                "ON CONFLICT (id) DO UPDATE SET doc = EXCLUDED.doc",
                (case["id"], json.dumps(case)),
            )
        conn.commit()
    return len(cases)


if __name__ == "__main__":
    n = seed()
    print(f"Seeded {n} synthetic case(s) into Postgres.")
