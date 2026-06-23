"""Vector retrieval over indexed codebase chunks."""

from __future__ import annotations

from dataclasses import dataclass

from qdrant_client import QdrantClient

from educode_agent.config.defaults import DEFAULTS
from educode_agent.rag.client import COLLECTION_NAME
from educode_agent.rag.embedder import EmbeddingBackend

__all__ = ["CodeRetriever", "RetrievedChunk"]


@dataclass(frozen=True, slots=True)
class RetrievedChunk:
    """A scored chunk returned from vector search."""

    file_path: str
    content: str
    score: float
    symbol: str | None = None
    start_line: int | None = None
    end_line: int | None = None


class CodeRetriever:
    """Embed a query and search Qdrant for relevant code chunks."""

    def __init__(self, *, client: QdrantClient, embedder: EmbeddingBackend) -> None:
        self._client = client
        self._embedder = embedder

    def search(self, query: str, *, top_k: int | None = None) -> list[RetrievedChunk]:
        limit = top_k or DEFAULTS.rag.retrieval_top_k
        if not self._client.collection_exists(COLLECTION_NAME):
            return []

        vector = self._embedder.embed_query(query)
        hits = self._client.search(
            collection_name=COLLECTION_NAME,
            query_vector=vector,
            limit=limit,
            with_payload=True,
        )

        results: list[RetrievedChunk] = []
        for hit in hits:
            payload = hit.payload or {}
            results.append(
                RetrievedChunk(
                    file_path=str(payload.get("file_path", "")),
                    content=str(payload.get("content", "")),
                    score=float(hit.score or 0.0),
                    symbol=payload.get("symbol"),
                    start_line=payload.get("start_line"),
                    end_line=payload.get("end_line"),
                )
            )
        return results
