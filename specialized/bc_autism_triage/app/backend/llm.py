"""Grounded chat over a single de-identified chart.

Azure mode: Azure OpenAI (managed identity, no keys) with a strict grounded-generation
system prompt. Offline/fallback: a deterministic answer synthesized from the case citations
so the demo always responds. Either way the assistant cites sources and never diagnoses.
"""

from __future__ import annotations

from typing import Any

from .settings import settings

_SYSTEM_PROMPT = (
    "You are a triage support assistant for the BC Autism Assessment Network. "
    "You help a triage clinician by surfacing and summarizing evidence from ONE person's "
    "de-identified record. Rules: (1) Use ONLY the provided document excerpts. "
    "(2) Cite every claim with the given citation ids in square brackets, e.g. [c3]. "
    "(3) If the record does not contain the answer, say so plainly. "
    "(4) Never diagnose, never decide the pathway, never speculate beyond the record. "
    "Keep answers concise and clinical."
)


def _context_block(case: dict[str, Any]) -> str:
    lines: list[str] = []
    for c in case.get("citations", []):
        lines.append(f"[{c['id']}] ({c['label']}) \"{c['snippet']}\"")
    return "\n".join(lines)


def _fallback_answer(case: dict[str, Any], question: str) -> dict[str, Any]:
    """Deterministic grounded answer: rank citations by term overlap with the question."""
    q_terms = {t for t in question.lower().split() if len(t) > 3}
    scored = []
    for c in case.get("citations", []):
        body = f"{c['label']} {c['snippet']}".lower()
        score = sum(body.count(t) for t in q_terms)
        scored.append((score, c))
    scored.sort(key=lambda x: x[0], reverse=True)
    top = [c for s, c in scored if s > 0][:3] or [c for _, c in scored[:2]]
    cited = " ".join(f"[{c['id']}]" for c in top)
    summary = "; ".join(c["snippet"] for c in top)
    answer = f"Based on the record: {summary}. Sources: {cited}."
    return {"answer": answer, "sources": [c["id"] for c in top], "mode": "offline"}


def answer_question(case: dict[str, Any], question: str) -> dict[str, Any]:
    if not settings.llm_configured:
        return _fallback_answer(case, question)
    try:
        from azure.identity import DefaultAzureCredential, get_bearer_token_provider
        from openai import AzureOpenAI

        token_provider = get_bearer_token_provider(
            DefaultAzureCredential(exclude_interactive_browser_credential=True),
            "https://cognitiveservices.azure.com/.default",
        )
        client = AzureOpenAI(
            azure_endpoint=settings.azure_openai_endpoint,
            azure_ad_token_provider=token_provider,
            api_version=settings.azure_openai_api_version,
        )
        completion = client.chat.completions.create(
            model=settings.azure_openai_chat_deployment,
            temperature=0.1,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Person (pseudonym): {case['pseudonym']}.\n"
                        f"Available cited excerpts:\n{_context_block(case)}\n\n"
                        f"Question: {question}"
                    ),
                },
            ],
        )
        answer = completion.choices[0].message.content or ""
        sources = [c["id"] for c in case.get("citations", []) if f"[{c['id']}]" in answer]
        return {"answer": answer, "sources": sources, "mode": "azure"}
    except Exception:  # noqa: BLE001 - demo must always respond
        return _fallback_answer(case, question)
