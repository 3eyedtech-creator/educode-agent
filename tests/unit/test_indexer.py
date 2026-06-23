"""Tests for rag indexer and manifest."""

from __future__ import annotations

from pathlib import Path

from educode_agent.rag import (
    RagManifest,
    RepositoryIndexer,
    create_embedder,
    create_qdrant_client,
)


def test_repository_indexer_indexes_sample_repo(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "main.py").write_text(
        "def add(a, b):\n    return a + b\n\ndef sub(a, b):\n    return a - b\n",
        encoding="utf-8",
    )
    (repo / "node_modules").mkdir()
    (repo / "node_modules" / "skip.js").write_text("skip", encoding="utf-8")

    client = create_qdrant_client(memory=True)
    embedder = create_embedder(mock=True)
    indexer = RepositoryIndexer(repo_root=repo, client=client, embedder=embedder)

    result = indexer.index_repository()

    assert result.files_indexed == 1
    assert result.chunks_indexed >= 2
    manifest = RagManifest(indexer.manifest.path)
    assert "main.py" in manifest.files()


def test_manifest_detects_unchanged_file(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    file_path = repo / "main.py"
    file_path.write_text("print('x')\n", encoding="utf-8")

    client = create_qdrant_client(memory=True)
    embedder = create_embedder(mock=True)
    indexer = RepositoryIndexer(repo_root=repo, client=client, embedder=embedder)

    first = indexer.index_repository()
    second = indexer.index_repository()

    assert first.files_indexed == 1
    assert second.files_skipped == 1
    assert second.files_indexed == 0
