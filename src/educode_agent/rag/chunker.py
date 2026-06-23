"""Source file chunking for RAG indexing."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

__all__ = ["CodeChunk", "chunk_source_file", "is_indexable_file", "should_skip_dir"]

_DEFAULT_IGNORE_DIRS = {
    ".git",
    ".educode",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
}

_INDEXABLE_SUFFIXES = {
    ".py",
    ".md",
    ".yaml",
    ".yml",
    ".toml",
    ".json",
    ".txt",
    ".html",
    ".js",
    ".ts",
}


@dataclass(frozen=True, slots=True)
class CodeChunk:
    """A semantically addressable slice of a source file."""

    file_path: str
    content: str
    start_line: int
    end_line: int
    symbol: str | None = None


def is_indexable_file(path: Path) -> bool:
    """Return True when a file should be included in indexing."""
    if not path.is_file():
        return False
    if path.suffix.lower() not in _INDEXABLE_SUFFIXES:
        return False
    return not any(part in _DEFAULT_IGNORE_DIRS for part in path.parts)


def should_skip_dir(name: str) -> bool:
    """Return True for directories that should not be walked."""
    return name in _DEFAULT_IGNORE_DIRS


def chunk_source_file(path: Path, content: str, *, max_lines: int = 80) -> list[CodeChunk]:
    """Chunk a source file using symbol boundaries for Python, else line windows."""
    if path.suffix == ".py":
        return _chunk_python_file(path, content, max_lines=max_lines)
    return _chunk_by_line_windows(path, content, max_lines=max_lines)


def _chunk_by_line_windows(path: Path, content: str, *, max_lines: int) -> list[CodeChunk]:
    lines = content.splitlines()
    if not lines:
        return []
    chunks: list[CodeChunk] = []
    for start in range(0, len(lines), max_lines):
        end = min(start + max_lines, len(lines))
        chunk_lines = lines[start:end]
        chunks.append(
            CodeChunk(
                file_path=str(path),
                content="\n".join(chunk_lines),
                start_line=start + 1,
                end_line=end,
                symbol=None,
            )
        )
    return chunks


def _chunk_python_file(path: Path, content: str, *, max_lines: int) -> list[CodeChunk]:
    pattern = re.compile(r"^(async\s+def|def|class)\s+(\w+)", re.MULTILINE)
    matches = list(pattern.finditer(content))
    if not matches:
        return _chunk_by_line_windows(path, content, max_lines=max_lines)

    chunks: list[CodeChunk] = []
    lines = content.splitlines()
    for index, match in enumerate(matches):
        start_offset = match.start()
        start_line = content[:start_offset].count("\n") + 1
        end_offset = matches[index + 1].start() if index + 1 < len(matches) else len(content)
        end_line = content[:end_offset].count("\n") + 1
        chunk_content = "\n".join(lines[start_line - 1 : end_line])
        if not chunk_content.strip():
            continue
        chunks.append(
            CodeChunk(
                file_path=str(path),
                content=chunk_content,
                start_line=start_line,
                end_line=end_line,
                symbol=match.group(2),
            )
        )
    return chunks
