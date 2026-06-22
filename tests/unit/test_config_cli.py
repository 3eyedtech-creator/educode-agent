"""Tests for educode config show/set commands."""

from __future__ import annotations

from pathlib import Path

import yaml
from click.testing import CliRunner

from educode_agent.cli.app import app
from educode_agent.config.defaults import DEFAULTS
from educode_agent.config.loader import resolve_project_config
from educode_agent.config.paths import get_config_path
from educode_agent.config.project_config import load_project_config


def test_config_show_renders_rich_table(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    user_home = tmp_path / "user-home" / ".educode"
    user_home.mkdir(parents=True)
    (user_home / "config.yaml").write_text(
        yaml.safe_dump({"model": "openai:gpt-4o-mini"}),
        encoding="utf-8",
    )

    runner = CliRunner()
    result = runner.invoke(
        app,
        ["--repo", str(repo), "config", "show"],
        env={"EDUCODE_HOME": str(user_home)},
    )

    assert result.exit_code == 0, result.output
    assert "EduCode Configuration" in result.output
    assert "model" in result.output
    assert "openai:gpt-4o-mini" in result.output
    assert "token_budget" in result.output


def test_config_show_applies_global_model_override(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()

    runner = CliRunner()
    result = runner.invoke(
        app,
        ["--repo", str(repo), "--model", "openai:gpt-4o-mini", "config", "show"],
    )

    assert result.exit_code == 0, result.output
    assert "openai:gpt-4o-mini" in result.output


def test_config_set_writes_project_yaml(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    runner = CliRunner()

    result = runner.invoke(
        app,
        ["--repo", str(repo), "config", "set", "model=openai:gpt-4o-mini"],
    )

    assert result.exit_code == 0, result.output
    assert "Updated" in result.output

    config_path = get_config_path(repo)
    assert config_path.exists()

    saved = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    assert saved == {"model": "openai:gpt-4o-mini"}

    loaded = load_project_config(repo)
    assert loaded.model == "openai:gpt-4o-mini"


def test_config_set_multiple_pairs(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "--repo",
            str(repo),
            "config",
            "set",
            "model=openai:gpt-4o-mini",
            "token_budget=250000",
            "auto_approve=true",
        ],
    )

    assert result.exit_code == 0, result.output

    loaded = load_project_config(repo)
    assert loaded.model == "openai:gpt-4o-mini"
    assert loaded.token_budget == 250_000
    assert loaded.auto_approve is True


def test_config_set_preserves_existing_project_fields(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    config_path = get_config_path(repo, create=True)
    config_path.write_text(
        yaml.safe_dump({"active_skill": "django_expert", "model": "openai:gpt-4o"}),
        encoding="utf-8",
    )

    runner = CliRunner()
    result = runner.invoke(
        app,
        ["--repo", str(repo), "config", "set", "token_budget=123456"],
    )

    assert result.exit_code == 0, result.output

    loaded = load_project_config(repo)
    assert loaded.active_skill == "django_expert"
    assert loaded.model == "openai:gpt-4o"
    assert loaded.token_budget == 123_456


def test_config_set_rejects_unknown_key(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    runner = CliRunner()

    result = runner.invoke(
        app,
        ["--repo", str(repo), "config", "set", "not_a_key=value"],
    )

    assert result.exit_code != 0
    assert "Unknown config key" in result.output


def test_config_set_rejects_invalid_format(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    runner = CliRunner()

    result = runner.invoke(
        app,
        ["--repo", str(repo), "config", "set", "model"],
    )

    assert result.exit_code != 0
    assert "key=value" in result.output


def test_resolved_config_uses_defaults_without_files(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    user_home = tmp_path / "empty-home" / ".educode"
    user_home.mkdir(parents=True)

    runner = CliRunner()
    result = runner.invoke(
        app,
        ["--repo", str(repo), "config", "show"],
        env={"EDUCODE_HOME": str(user_home)},
    )

    assert result.exit_code == 0, result.output
    assert DEFAULTS.models.default_model in result.output

    resolved = resolve_project_config(repo, educode_home=user_home)
    assert resolved.model == DEFAULTS.models.default_model
