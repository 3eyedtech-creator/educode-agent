"""Qdrant collection setup for codebase chunks."""

from __future__ import annotations

from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels

from educode_agent.config.defaults import DEFAULTS
from educode_agent.rag.client import COLLECTION_NAME

__all__ = ["ensure_collection", "COLLECTION_NAME"]


def ensure_collection(client: QdrantClient, *, vector_size: int) -> None:
    """Create the codebase collection when missing (idempotent)."""
    existing = {collection.name for collection in client.get_collections().collections}
    if COLLECTION_NAME in existing:
        return

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=qmodels.VectorParams(
            size=vector_size,
            distance=qmodels.Distance.COSINE,
            hnsw_config=qmodels.HnswConfigDiff(
                m=DEFAULTS.rag.hnsw_m,
                ef_construct=DEFAULTS.rag.hnsw_ef_construct,
            ),
        ),
    )
