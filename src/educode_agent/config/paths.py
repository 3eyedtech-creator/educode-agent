"""Path helpers for project-local `.educode/` state."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

EDUCODE_DIR_NAME = ".educode"
TASKS_DIR_NAME = "tasks"

CONFIG_FILE_NAME = "config.yaml"
SESSIONS_DB_FILE_NAME = "sessions.db"
AUDIT_LOG_FILE_NAME = "audit.log"
RAG_MANIFEST_FILE_NAME = "rag_manifest.json"
MCPS_FILE_NAME = "mcps.json"

__all__ = [
    "AUDIT_LOG_FILE_NAME",
    "CONFIG_FILE_NAME",
    "EDUCODE_DIR_NAME",
    "MCPS_FILE_NAME",
    "RAG_MANIFEST_FILE_NAME",
    "SESSIONS_DB_FILE_NAME",
    "TASKS_DIR_NAME",
    "ProjectPaths",
    "get_audit_log_path",
    "get_config_path",
    "get_educode_dir",
    "get_mcps_path",
    "get_project_paths",
    "get_rag_manifest_path",
    "get_sessions_db_path",
    "get_tasks_dir",
]


@dataclass(frozen=True, slots=True)
class ProjectPaths:
    """Resolved paths under a repository's `.educode/` directory."""

    root: Path
    config: Path
    sessions_db: Path
    audit_log: Path
    rag_manifest: Path
    mcps: Path
    tasks: Path


def get_educode_dir(repo_root: Path | str, *, create: bool = True) -> Path:
    """Return the project `.educode/` directory, optionally creating it."""
    educode_dir = Path(repo_root).expanduser().resolve() / EDUCODE_DIR_NAME
    if create:
        educode_dir.mkdir(parents=True, exist_ok=True)
    return educode_dir


def get_tasks_dir(repo_root: Path | str, *, create: bool = True) -> Path:
    """Return `.educode/tasks/`, optionally creating it."""
    tasks_dir = get_educode_dir(repo_root, create=create) / TASKS_DIR_NAME
    if create:
        tasks_dir.mkdir(parents=True, exist_ok=True)
    return tasks_dir


def get_config_path(repo_root: Path | str, *, create: bool = False) -> Path:
    return get_educode_dir(repo_root, create=create) / CONFIG_FILE_NAME


def get_sessions_db_path(repo_root: Path | str, *, create: bool = False) -> Path:
    return get_educode_dir(repo_root, create=create) / SESSIONS_DB_FILE_NAME


def get_audit_log_path(repo_root: Path | str, *, create: bool = False) -> Path:
    return get_educode_dir(repo_root, create=create) / AUDIT_LOG_FILE_NAME


def get_rag_manifest_path(repo_root: Path | str, *, create: bool = False) -> Path:
    return get_educode_dir(repo_root, create=create) / RAG_MANIFEST_FILE_NAME


def get_mcps_path(repo_root: Path | str, *, create: bool = False) -> Path:
    return get_educode_dir(repo_root, create=create) / MCPS_FILE_NAME


def get_project_paths(repo_root: Path | str, *, create: bool = True) -> ProjectPaths:
    """Resolve standard `.educode/` file paths for a repository."""
    root = get_educode_dir(repo_root, create=create)
    tasks = get_tasks_dir(repo_root, create=create)
    return ProjectPaths(
        root=root,
        config=root / CONFIG_FILE_NAME,
        sessions_db=root / SESSIONS_DB_FILE_NAME,
        audit_log=root / AUDIT_LOG_FILE_NAME,
        rag_manifest=root / RAG_MANIFEST_FILE_NAME,
        mcps=root / MCPS_FILE_NAME,
        tasks=tasks,
    )
