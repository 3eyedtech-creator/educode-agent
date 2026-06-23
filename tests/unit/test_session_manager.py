"""Tests for memory.session_manager."""

from __future__ import annotations

from pathlib import Path

from educode_agent.memory import SessionManager


def test_session_manager_creates_new_session(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()

    manager = SessionManager(repo)
    session = manager.load_or_create()
    try:
        assert session.thread_id
        assert session.checkpoint_path.name.endswith(".sqlite")
    finally:
        manager.close()


def test_session_manager_reuses_explicit_thread_id(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()

    manager = SessionManager(repo)
    first = manager.load_or_create("thread-1")
    second = manager.load_or_create("thread-1")
    try:
        assert first.thread_id == "thread-1"
        assert second.thread_id == "thread-1"
        assert first.checkpoint_path == second.checkpoint_path
    finally:
        manager.close()


def test_session_manager_returns_reusable_checkpointer(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    manager = SessionManager(repo)
    session = manager.load_or_create("thread-1")
    try:
        cp1 = manager.get_checkpointer(session)
        cp2 = manager.get_checkpointer(session)
        assert cp1 is cp2
    finally:
        manager.close()
