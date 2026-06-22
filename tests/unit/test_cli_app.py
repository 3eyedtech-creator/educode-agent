"""Tests for cli.app global options and context."""

from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from educode_agent.cli.app import app
from educode_agent.cli.context import build_cli_context
from educode_agent.config.paths import get_config_path
from educode_agent.config.settings import load_settings


def test_build_cli_context_stores_global_options(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    settings = load_settings(strict_api_keys=False)

    ctx = build_cli_context(
        verbose=True,
        model_override="openai:gpt-4o-mini",
        repo_root=repo,
        settings=settings,
    )

    assert ctx.verbose is True
    assert ctx.model_override == "openai:gpt-4o-mini"
    assert ctx.repo_root == repo.resolve()
    assert ctx.settings is settings


def test_app_help_lists_global_options() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "--verbose" in result.output
    assert "--model" in result.output
    assert "--repo" in result.output
    assert "config" in result.output


def test_app_registers_config_subcommand(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    runner = CliRunner()

    result = runner.invoke(app, ["--repo", str(repo), "config", "--help"])

    assert result.exit_code == 0
    assert "show" in result.output
    assert "set" in result.output


def test_global_repo_option_targets_project_config(tmp_path: Path) -> None:
    repo_a = tmp_path / "repo-a"
    repo_b = tmp_path / "repo-b"
    repo_a.mkdir()
    repo_b.mkdir()
    runner = CliRunner()

    result = runner.invoke(
        app,
        ["--repo", str(repo_a), "config", "set", "model=openai:gpt-4o-mini"],
    )

    assert result.exit_code == 0, result.output
    assert get_config_path(repo_a).exists()
    assert not get_config_path(repo_b, create=False).exists()
