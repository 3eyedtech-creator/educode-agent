"""Tests for cli.commands.run."""

from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from educode_agent.cli.app import app


def test_run_command_executes_mock_supervisor(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    runner = CliRunner()

    result = runner.invoke(
        app,
        ["--repo", str(repo), "--model", "mock:loop", "run", "implement", "feature"],
    )

    assert result.exit_code == 0, result.output
    assert "thread_id=" in result.output
    assert "approved=True" in result.output
    assert "revisions=0" in result.output


def test_run_command_resumes_explicit_thread_id(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    runner = CliRunner()

    thread_id = "thread-test-123"
    first = runner.invoke(
        app,
        [
            "--repo",
            str(repo),
            "--model",
            "mock:loop",
            "run",
            "--thread-id",
            thread_id,
            "task",
            "one",
        ],
    )
    second = runner.invoke(
        app,
        [
            "--repo",
            str(repo),
            "--model",
            "mock:loop",
            "run",
            "--thread-id",
            thread_id,
            "task",
            "two",
        ],
    )

    assert first.exit_code == 0, first.output
    assert second.exit_code == 0, second.output
    assert f"thread_id={thread_id}" in first.output
    assert f"thread_id={thread_id}" in second.output
