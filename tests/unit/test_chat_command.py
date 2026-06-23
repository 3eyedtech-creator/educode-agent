"""Tests for educode chat command."""

from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from educode_agent.cli.app import app


def test_chat_repl_exits_cleanly(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    runner = CliRunner()

    result = runner.invoke(
        app,
        ["--repo", str(repo), "--model", "mock:loop", "chat"],
        input="/exit\n",
    )

    assert result.exit_code == 0, result.output
    assert "EduCode Agent" in result.output


def test_chat_persists_thread_id(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    runner = CliRunner()

    result = runner.invoke(
        app,
        ["--repo", str(repo), "--model", "mock:loop", "chat", "--thread-id", "chat-thread-1"],
        input="explain the project\n/exit\n",
    )

    assert result.exit_code == 0, result.output
    assert "chat-thread-1" in result.output
    assert "mock implementation" in result.output.lower() or "Plan:" in result.output
