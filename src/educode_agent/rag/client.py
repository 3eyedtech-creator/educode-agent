"""Qdrant client factory for local RAG storage."""

from __future__ import annotations

from pathlib import Path

from qdrant_client import QdrantClient

__all__ = ["create_qdrant_client"]

COLLECTION_NAME = "educode_codebase"


def create_qdrant_client(
    *,
    path: Path | str | None = None,
    memory: bool = False,
) -> QdrantClient:
    """Return a Qdrant client for embedded local storage or in-memory tests."""
    if memory:
        return QdrantClient(location=":memory:")
    storage_path = Path(path or Path.home() / ".educode" / "qdrant").expanduser()
    storage_path.mkdir(parents=True, exist_ok=True)
    return QdrantClient(path=str(storage_path))
