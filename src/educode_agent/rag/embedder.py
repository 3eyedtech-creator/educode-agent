"""Embedding helpers for RAG indexing and retrieval."""

from __future__ import annotations

import hashlib
import math
from typing import Protocol

from educode_agent.config.defaults import DEFAULTS

__all__ = ["DeterministicEmbedder", "DocumentEmbedder", "create_embedder"]

_VECTOR_SIZE = 64
_BATCH_SIZE = 32


class EmbeddingBackend(Protocol):
    def embed_documents(self, texts: list[str]) -> list[list[float]]: ...

    def embed_query(self, text: str) -> list[float]: ...


class DeterministicEmbedder:
    """Hash-based embedder for offline tests (no network)."""

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vectorize(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vectorize(text)

    def _vectorize(self, text: str) -> list[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        values: list[float] = []
        for index in range(_VECTOR_SIZE):
            byte = digest[index % len(digest)]
            values.append((byte / 255.0) * 2.0 - 1.0)
        norm = math.sqrt(sum(value * value for value in values)) or 1.0
        return [value / norm for value in values]


class DocumentEmbedder:
    """Production embedder using LangChain ``init_embeddings``."""

    def __init__(self, model: str | None = None) -> None:
        from langchain.embeddings import init_embeddings

        model_id = model or DEFAULTS.models.embedding_model
        self._embeddings = init_embeddings(model_id)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for start in range(0, len(texts), _BATCH_SIZE):
            batch = texts[start : start + _BATCH_SIZE]
            vectors.extend(self._embeddings.embed_documents(batch))
        return vectors

    def embed_query(self, text: str) -> list[float]:
        return self._embeddings.embed_query(text)


def create_embedder(*, mock: bool = False, model: str | None = None) -> EmbeddingBackend:
    if mock:
        return DeterministicEmbedder()
    return DocumentEmbedder(model=model)
