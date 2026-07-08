"""MCP server for grounded retrieval over the guideline corpus.

Run: python -m skills.grounding.server

- Azure mode: query an Azure AI Search index (settings.azure_search_endpoint/index).
- Simulation mode: local keyword scoring over ./corpus/*.md.

Every result carries a `source` so the agent can cite it (faithfulness requirement).
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from skills.common.config import settings

mcp = FastMCP("grounding")

_CORPUS_DIR = Path(__file__).parent / "corpus"


@lru_cache(maxsize=1)
def _load_corpus() -> list[dict[str, Any]]:
    docs: list[dict[str, Any]] = []
    for path in sorted(_CORPUS_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        # Split into paragraph chunks for coarse retrieval.
        for i, chunk in enumerate(re.split(r"\n\s*\n", text)):
            chunk = chunk.strip()
            if chunk:
                docs.append({"source": path.name, "chunk_id": i, "text": chunk})
    return docs


def _score(query: str, text: str) -> int:
    terms = {t for t in re.findall(r"\w+", query.lower()) if len(t) > 2}
    body = text.lower()
    return sum(body.count(t) for t in terms)


@mcp.tool()
def search_guidelines(query: str, top_k: int = 4) -> list[dict[str, Any]]:
    """Retrieve the most relevant grounding passages for a query, each with its source.

    Use the returned `source` values to cite claims. Do not assert anything not supported here.
    """
    if settings.azure_search_endpoint and not settings.is_simulation:
        return _search_azure(query, top_k)
    scored = [
        {**doc, "score": _score(query, doc["text"])}
        for doc in _load_corpus()
    ]
    scored = [d for d in scored if d["score"] > 0]
    scored.sort(key=lambda d: d["score"], reverse=True)
    return scored[:top_k]


def _search_azure(query: str, top_k: int) -> list[dict[str, Any]]:
    """Query Azure AI Search (managed identity). SIMULATED-safe: falls back on any error."""
    try:
        from azure.search.documents import SearchClient

        from skills.common.config import get_credential

        client = SearchClient(
            endpoint=settings.azure_search_endpoint,
            index_name=settings.azure_search_index,
            credential=get_credential(),
        )
        results = client.search(search_text=query, top=top_k)
        return [
            {"source": r.get("source", "azure-search"), "text": r.get("content", ""),
             "score": r.get("@search.score", 0.0)}
            for r in results
        ]
    except Exception:  # noqa: BLE001 - grounding must degrade gracefully in demos
        # Fall back to local corpus so the agent still runs.
        scored = [{**doc, "score": _score(query, doc["text"])} for doc in _load_corpus()]
        scored = [d for d in scored if d["score"] > 0]
        scored.sort(key=lambda d: d["score"], reverse=True)
        return scored[:top_k]


if __name__ == "__main__":
    mcp.run()
