"""Session and checkpointer lifecycle helpers."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from langgraph.checkpoint.sqlite import SqliteSaver

from educode_agent.config.paths import get_tasks_dir

__all__ = ["SessionContext", "SessionManager"]

_SESSIONS_INDEX_FILE = "sessions.json"


@dataclass(frozen=True, slots=True)
class SessionContext:
    """Persistent session identity used by the agent loop."""

    thread_id: str
    checkpoint_path: Path


class SessionManager:
    """Owns session indexing and sqlite checkpointer creation."""

    def __init__(self, repo_root: Path | str) -> None:
        self._tasks_dir = get_tasks_dir(repo_root, create=True)
        self._index_path = self._tasks_dir / _SESSIONS_INDEX_FILE
        self._connections: dict[str, sqlite3.Connection] = {}
        self._checkpointers: dict[str, SqliteSaver] = {}

    def load_or_create(self, thread_id: str | None = None) -> SessionContext:
        """Return existing or newly created session context."""
        sessions = self._load_index()

        resolved_thread_id = thread_id or str(uuid4())
        checkpoint_path = self._tasks_dir / f"{resolved_thread_id}.sqlite"

        if resolved_thread_id not in sessions:
            sessions[resolved_thread_id] = str(checkpoint_path)
            self._save_index(sessions)

        return SessionContext(thread_id=resolved_thread_id, checkpoint_path=checkpoint_path)

    def get_checkpointer(self, session: SessionContext) -> SqliteSaver:
        """Return reusable SqliteSaver for the provided session."""
        existing = self._checkpointers.get(session.thread_id)
        if existing is not None:
            return existing

        connection = sqlite3.connect(str(session.checkpoint_path), check_same_thread=False)
        checkpointer = SqliteSaver(connection)
        self._connections[session.thread_id] = connection
        self._checkpointers[session.thread_id] = checkpointer
        return checkpointer

    def close(self) -> None:
        """Close all managed sqlite connections."""
        for connection in self._connections.values():
            connection.close()
        self._connections.clear()
        self._checkpointers.clear()

    def _load_index(self) -> dict[str, str]:
        if not self._index_path.exists():
            return {}
        raw = self._index_path.read_text(encoding="utf-8")
        parsed = json.loads(raw)
        if not isinstance(parsed, dict):
            return {}
        return {str(k): str(v) for k, v in parsed.items()}

    def _save_index(self, sessions: dict[str, str]) -> None:
        payload = json.dumps(sessions, indent=2, sort_keys=True)
        self._index_path.write_text(payload, encoding="utf-8")
