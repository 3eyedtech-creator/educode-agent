"""Tests for config.project_config."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
import yaml

from educode_agent.config.defaults import DEFAULTS
from educode_agent.config.paths import get_config_path
from educode_agent.config.project_config import (
    ProjectConfig,
    ProjectConfigError,
    load_project_config,
    save_project_config,
)


def test_round_trip_preserves_all_fields(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()

    original = ProjectConfig(
        active_skill="django_expert",
        model="openai:gpt-4o-mini",
        token_budget=250_000,
        qdrant_path=Path("~/custom-qdrant"),
        auto_approve=True,
        strict_api_keys=False,
        langsmith_tracing=True,
    )

    save_project_config(repo, original)
    loaded = load_project_config(repo)

    assert loaded == original
    assert loaded.qdrant_path is not None
    assert loaded.qdrant_path.is_absolute()
    assert loaded.qdrant_path.name == "custom-qdrant"


def test_load_missing_config_returns_defaults(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()

    config = load_project_config(repo)

    assert config.active_skill is None
    assert config.model == DEFAULTS.models.default_model
    assert config.token_budget == DEFAULTS.budget.project_token_budget
    assert config.qdrant_path is None
    assert config.auto_approve is False
    assert config.strict_api_keys is True
    assert config.langsmith_tracing is False


def test_invalid_yaml_raises_project_config_error(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    config_path = get_config_path(repo, create=True)
    config_path.write_text("active_skill: [unclosed", encoding="utf-8")

    with pytest.raises(ProjectConfigError, match="Invalid YAML"):
        load_project_config(repo)


def test_invalid_schema_raises_project_config_error(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    config_path = get_config_path(repo, create=True)
    config_path.write_text(yaml.safe_dump({"token_budget": "not-a-number"}), encoding="utf-8")

    with pytest.raises(ProjectConfigError, match="Invalid project config"):
        load_project_config(repo)


def test_save_uses_atomic_write(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    config = ProjectConfig(active_skill="coding_agent")

    calls: list[tuple[Path, Path]] = []
    original_replace = os.replace

    def track_replace(src: os.PathLike[str] | str, dst: os.PathLike[str] | str) -> None:
        calls.append((Path(src), Path(dst)))
        original_replace(src, dst)

    monkeypatch.setattr(os, "replace", track_replace)

    path = save_project_config(repo, config)

    assert path.exists()
    assert len(calls) == 1
    assert calls[0][0].name == "config.yaml.tmp"
    assert calls[0][1] == path
