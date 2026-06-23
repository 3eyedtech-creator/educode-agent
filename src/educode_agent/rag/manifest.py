"""RAG manifest for incremental indexing."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

__all__ = ["FileManifestEntry", "RagManifest"]


@dataclass(slots=True)
class FileManifestEntry:
    """Tracked metadata for one indexed source file."""

    content_hash: str
    chunk_ids: list[str] = field(default_factory=list)


class RagManifest:
    """Maps repository files to content hashes and Qdrant point ids."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self._files: dict[str, FileManifestEntry] = {}
        self._load()

    @staticmethod
    def hash_content(content: str) -> str:
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def get(self, file_path: str) -> FileManifestEntry | None:
        return self._files.get(file_path)

    def set(self, file_path: str, entry: FileManifestEntry) -> None:
        self._files[file_path] = entry

    def remove(self, file_path: str) -> None:
        self._files.pop(file_path, None)

    def files(self) -> dict[str, FileManifestEntry]:
        return dict(self._files)

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            path: {"content_hash": entry.content_hash, "chunk_ids": entry.chunk_ids}
            for path, entry in sorted(self._files.items())
        }
        self.path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")

    def _load(self) -> None:
        if not self.path.exists():
            return
        raw = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return
        for file_path, entry in raw.items():
            if not isinstance(entry, dict):
                continue
            self._files[str(file_path)] = FileManifestEntry(
                content_hash=str(entry.get("content_hash", "")),
                chunk_ids=[str(item) for item in entry.get("chunk_ids", [])],
            )
