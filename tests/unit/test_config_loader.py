"""Tests for config.loader."""

from __future__ import annotations

from pathlib import Path

import yaml

from educode_agent.config.defaults import DEFAULTS
from educode_agent.config.loader import resolve_project_config
from educode_agent.config.paths import get_config_path
from educode_agent.config.project_config import ProjectConfig, save_project_config


def _user_educode_home(tmp_path: Path) -> Path:
    path = tmp_path / "user-home" / ".educode"
    path.mkdir(parents=True, exist_ok=True)
    return path


def test_defaults_when_no_config_files(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()

    config = resolve_project_config(repo, educode_home=_user_educode_home(tmp_path))

    assert config.model == DEFAULTS.models.default_model
    assert config.token_budget == DEFAULTS.budget.project_token_budget
    assert config.active_skill is None


def test_user_config_overrides_defaults(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    user_home = _user_educode_home(tmp_path)
    (user_home / "config.yaml").write_text(
        yaml.safe_dump({"model": "openai:gpt-4o-mini", "active_skill": "django_expert"}),
        encoding="utf-8",
    )

    config = resolve_project_config(repo, educode_home=user_home)

    assert config.model == "openai:gpt-4o-mini"
    assert config.active_skill == "django_expert"
    assert config.token_budget == DEFAULTS.budget.project_token_budget


def test_project_config_overrides_user_config(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    user_home = _user_educode_home(tmp_path)
    (user_home / "config.yaml").write_text(
        yaml.safe_dump(
            {
                "model": "openai:gpt-4o-mini",
                "active_skill": "django_expert",
                "token_budget": 300_000,
            }
        ),
        encoding="utf-8",
    )

    save_project_config(
        repo,
        ProjectConfig(
            model="openai:gpt-4o",
            auto_approve=True,
        ),
    )

    config = resolve_project_config(repo, educode_home=user_home)

    assert config.model == "openai:gpt-4o"
    assert config.active_skill == "django_expert"
    assert config.token_budget == 300_000
    assert config.auto_approve is True


def test_project_partial_override_preserves_user_fields(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    user_home = _user_educode_home(tmp_path)
    (user_home / "config.yaml").write_text(
        yaml.safe_dump({"model": "openai:gpt-4o-mini", "langsmith_tracing": True}),
        encoding="utf-8",
    )

    project_config_path = get_config_path(repo, create=True)
    project_config_path.write_text(
        yaml.safe_dump({"token_budget": 123_456}),
        encoding="utf-8",
    )

    config = resolve_project_config(repo, educode_home=user_home)

    assert config.model == "openai:gpt-4o-mini"
    assert config.token_budget == 123_456
    assert config.langsmith_tracing is True
