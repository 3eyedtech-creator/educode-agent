"""Layered configuration resolution across defaults, user, and project scopes."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import ValidationError

from educode_agent.config.paths import CONFIG_FILE_NAME, get_config_path
from educode_agent.config.project_config import (
    ProjectConfig,
    ProjectConfigError,
    load_config_mapping,
)

__all__ = [
    "get_user_config_path",
    "resolve_project_config",
]


def get_user_config_path(educode_home: Path | None = None) -> Path:
    """Return the user-level config file path (``~/.educode/config.yaml`` by default)."""
    root = (educode_home or Path.home() / ".educode").expanduser()
    return root / CONFIG_FILE_NAME


def resolve_project_config(
    repo_root: Path | str,
    *,
    educode_home: Path | None = None,
) -> ProjectConfig:
    """Resolve config with precedence: defaults → user → project."""
    merged: dict[str, Any] = {}
    merged.update(load_config_mapping(get_user_config_path(educode_home)))
    merged.update(load_config_mapping(get_config_path(repo_root, create=False)))

    try:
        return ProjectConfig.model_validate(merged)
    except ValidationError as exc:
        msg = "Invalid merged configuration from user and project config layers"
        raise ProjectConfigError(msg) from exc
