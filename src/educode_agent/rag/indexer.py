"""Repository indexing orchestration."""

from __future__ import annotations

import uuid
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels

from educode_agent.config.paths import get_rag_manifest_path
from educode_agent.rag.chunker import chunk_source_file, is_indexable_file, should_skip_dir
from educode_agent.rag.client import COLLECTION_NAME
from educode_agent.rag.collections import ensure_collection
from educode_agent.rag.embedder import EmbeddingBackend
from educode_agent.rag.manifest import FileManifestEntry, RagManifest

__all__ = ["IndexResult", "RepositoryIndexer"]

ProgressCallback = Callable[[int, int, str], None]


@dataclass(frozen=True, slots=True)
class IndexResult:
    """Summary of a repository indexing run."""

    files_indexed: int
    chunks_indexed: int
    files_skipped: int


class RepositoryIndexer:
    """Walk a repository, chunk files, embed, and upsert into Qdrant."""

    def __init__(
        self,
        *,
        repo_root: Path | str,
        client: QdrantClient,
        embedder: EmbeddingBackend,
    ) -> None:
        self.repo_root = Path(repo_root).resolve()
        self.client = client
        self.embedder = embedder
        self.manifest = RagManifest(get_rag_manifest_path(self.repo_root, create=True))

    def index_repository(
        self,
        *,
        progress_callback: ProgressCallback | None = None,
    ) -> IndexResult:
        files = self._discover_files()
        total = len(files)
        files_indexed = 0
        chunks_indexed = 0
        files_skipped = 0

        if not files:
            self.manifest.save()
            return IndexResult(files_indexed=0, chunks_indexed=0, files_skipped=0)

        sample_vector = self.embedder.embed_query("dimension probe")
        ensure_collection(self.client, vector_size=len(sample_vector))

        for index, file_path in enumerate(files, start=1):
            relative = str(file_path.relative_to(self.repo_root))
            if progress_callback is not None:
                progress_callback(index, total, relative)

            try:
                content = file_path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                files_skipped += 1
                continue

            content_hash = RagManifest.hash_content(content)
            existing = self.manifest.get(relative)
            if existing is not None and existing.content_hash == content_hash:
                files_skipped += 1
                continue

            if existing is not None and existing.chunk_ids:
                self.client.delete(
                    collection_name=COLLECTION_NAME,
                    points_selector=qmodels.PointIdsList(points=existing.chunk_ids),
                )

            chunks = chunk_source_file(file_path, content)
            if not chunks:
                self.manifest.remove(relative)
                continue

            texts = [chunk.content for chunk in chunks]
            vectors = self.embedder.embed_documents(texts)
            point_ids: list[str] = []
            points: list[qmodels.PointStruct] = []

            for chunk, vector in zip(chunks, vectors, strict=True):
                point_id = str(uuid.uuid4())
                point_ids.append(point_id)
                points.append(
                    qmodels.PointStruct(
                        id=point_id,
                        vector=vector,
                        payload={
                            "file_path": relative,
                            "symbol": chunk.symbol,
                            "start_line": chunk.start_line,
                            "end_line": chunk.end_line,
                            "content": chunk.content,
                            "content_hash": content_hash,
                        },
                    )
                )

            self.client.upsert(collection_name=COLLECTION_NAME, points=points)
            self.manifest.set(
                relative,
                FileManifestEntry(content_hash=content_hash, chunk_ids=point_ids),
            )
            files_indexed += 1
            chunks_indexed += len(chunks)

        self._prune_deleted_files({str(path.relative_to(self.repo_root)) for path in files})
        self.manifest.save()
        return IndexResult(
            files_indexed=files_indexed,
            chunks_indexed=chunks_indexed,
            files_skipped=files_skipped,
        )

    def _discover_files(self) -> list[Path]:
        discovered: list[Path] = []
        for path in self.repo_root.rglob("*"):
            if any(should_skip_dir(part) for part in path.parts):
                continue
            if is_indexable_file(path):
                discovered.append(path)
        return sorted(discovered)

    def _prune_deleted_files(self, current_files: set[str]) -> None:
        stale = [path for path in self.manifest.files() if path not in current_files]
        for file_path in stale:
            entry = self.manifest.get(file_path)
            if entry is not None and entry.chunk_ids:
                self.client.delete(
                    collection_name=COLLECTION_NAME,
                    points_selector=qmodels.PointIdsList(points=entry.chunk_ids),
                )
            self.manifest.remove(file_path)
