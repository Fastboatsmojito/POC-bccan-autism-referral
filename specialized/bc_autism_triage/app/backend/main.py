"""FastAPI backend for the BC Autism Triage Copilot demo.

Serves the JSON API and, in the container image, the built React frontend (single-container
topology). All patient data is synthetic. The assistant surfaces and cites evidence; the
clinician decides the pathway.

Run locally:
    uvicorn specialized.bc_autism_triage.app.backend.main:app --reload --port 8000
"""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import store
from .llm import answer_question
from .settings import settings

app = FastAPI(title="BC Autism Triage Copilot", version="0.1.0")


@app.on_event("startup")
def _maybe_seed_cosmos() -> None:
    """Optionally seed Cosmos on startup (idempotent upsert), off the request path.

    Enabled with SEED_ON_STARTUP=1 so the container — which runs inside the VNet with a
    private endpoint + managed-identity access to Cosmos — can populate the store itself.
    Best-effort in a daemon thread: never blocks readiness or breaks the app.
    """
    if os.getenv("SEED_ON_STARTUP", "0") != "1" or not settings.cosmos_configured:
        return
    import threading

    def _run() -> None:
        try:
            from .seed_cosmos import seed

            counts = seed()
            print(f"[startup-seed] Cosmos seeded: {counts}", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"[startup-seed] skipped: {exc}", flush=True)

    threading.Thread(target=_run, daemon=True).start()

# CORS for local dev (Vite on :5173). In the container the SPA is same-origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str


class DecisionRequest(BaseModel):
    pathway: str
    rationale: str = ""
    decided_by: str = "triage_clinician"


@app.get("/api/health")
def health() -> dict[str, object]:
    return {"status": "ok", "llm_mode": "azure" if settings.llm_configured else "offline"}


@app.get("/api/cases")
def get_cases() -> dict[str, object]:
    return {"cases": store.list_cases()}


@app.get("/api/cases/{case_id}")
def get_case(case_id: str) -> dict[str, object]:
    try:
        return store.get_case_brief(case_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/cases/{case_id}/citations/{citation_id}")
def get_citation(case_id: str, citation_id: str) -> dict[str, object]:
    resolved = store.resolve_citation(case_id, citation_id)
    if not resolved:
        raise HTTPException(status_code=404, detail="Citation not found")
    return resolved


@app.post("/api/cases/{case_id}/chat")
def chat(case_id: str, req: ChatRequest) -> dict[str, object]:
    try:
        case = store.get_case(case_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    result = answer_question(case, req.question)
    store.record_qa(case_id, req.question, result)
    return result


@app.post("/api/cases/{case_id}/decision")
def decision(case_id: str, req: DecisionRequest) -> dict[str, object]:
    return store.record_decision(case_id, req.pathway, req.rationale, req.decided_by)


@app.get("/api/decisions")
def decisions(case_id: str | None = None) -> dict[str, object]:
    return {"decisions": store.list_all_decisions(case_id)}


@app.get("/api/cases/{case_id}/decisions")
def case_decisions(case_id: str) -> dict[str, object]:
    return {"decisions": store.decisions_for(case_id)}


@app.get("/api/cases/{case_id}/qa")
def case_qa(case_id: str) -> dict[str, object]:
    return {"qa": store.qa_for(case_id)}


# --- Static SPA (mounted only when a built frontend is present, e.g. in the image) ---
_STATIC_DIR = Path(os.getenv("FRONTEND_DIST", Path(__file__).parent / "static"))
if _STATIC_DIR.is_dir():
    app.mount("/", StaticFiles(directory=str(_STATIC_DIR), html=True), name="spa")
