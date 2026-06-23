"""Tests for educode init command."""

from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from educode_agent.cli.app import app
from educode_agent.config.paths import get_config_path, get_rag_manifest_path


def test_init_creates_educode_directory(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    runner = CliRunner()

    result = runner.invoke(
        app,
        ["--repo", str(repo), "init", "--mock-index", "--skip-index"],
    )

    assert result.exit_code == 0, result.output
    assert get_config_path(repo).exists()
    assert "Initialized EduCode" in result.output


def test_init_is_idempotent(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    runner = CliRunner()

    first = runner.invoke(app, ["--repo", str(repo), "init", "--mock-index", "--skip-index"])
    second = runner.invoke(app, ["--repo", str(repo), "init", "--mock-index", "--skip-index"])

    assert first.exit_code == 0, first.output
    assert second.exit_code == 0, second.output
    assert "already initialized" in second.output


def test_init_indexes_repository(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "main.py").write_text("def hello():\n    return 'hi'\n", encoding="utf-8")
    runner = CliRunner()

    result = runner.invoke(app, ["--repo", str(repo), "init", "--mock-index"])

    assert result.exit_code == 0, result.output
    assert get_rag_manifest_path(repo).exists()
