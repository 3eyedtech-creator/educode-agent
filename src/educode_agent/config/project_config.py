"""Per-project `.educode/config.yaml` persistence."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml  # type: ignore[import-untyped]
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from educode_agent.config.defaults import DEFAULTS
from educode_agent.config.paths import get_config_path

__all__ = [
    "ProjectConfig",
    "ProjectConfigError",
    "load_project_config",
    "save_project_config",
]


class ProjectConfigError(Exception):
    """Raised when project config cannot be read, parsed, or validated."""


class ProjectConfig(BaseModel):
    """Settings persisted in a repository's `.educode/config.yaml`."""

    model_config = ConfigDict(extra="forbid")

    active_skill: str | None = None
    model: str = Field(default_factory=lambda: DEFAULTS.models.default_model)
    token_budget: int = Field(default_factory=lambda: DEFAULTS.budget.project_token_budget)
    qdrant_path: Path | None = None
    auto_approve: bool = False
    strict_api_keys: bool = True
    langsmith_tracing: bool = False

    @field_validator("qdrant_path", mode="before")
    @classmethod
    def expand_qdrant_path(cls, value: str | Path | None) -> Path | None:
        if value is None or value == "":
            return None
        return Path(value).expanduser()

    def to_yaml_dict(self) -> dict[str, Any]:
        """Serialize to a YAML-friendly dictionary."""
        data = self.model_dump(mode="json")
        qdrant_path = data.get("qdrant_path")
        if qdrant_path is not None:
            data["qdrant_path"] = str(qdrant_path)
        return data


def load_project_config(
    repo_root: Path | str,
    *,
    create_dirs: bool = False,
) -> ProjectConfig:
    """Load project config from `.educode/config.yaml`, or defaults if missing."""
    config_path = get_config_path(repo_root, create=create_dirs)
    if not config_path.exists():
        return ProjectConfig()

    try:
        raw = config_path.read_text(encoding="utf-8")
        parsed = yaml.safe_load(raw)
    except yaml.YAMLError as exc:
        msg = f"Invalid YAML in project config {config_path}"
        raise ProjectConfigError(msg) from exc
    except OSError as exc:
        msg = f"Unable to read project config {config_path}"
        raise ProjectConfigError(msg) from exc

    if parsed is None:
        return ProjectConfig()

    if not isinstance(parsed, dict):
        msg = f"Project config must be a mapping, got {type(parsed).__name__}"
        raise ProjectConfigError(msg)

    try:
        return ProjectConfig.model_validate(parsed)
    except ValidationError as exc:
        msg = f"Invalid project config in {config_path}"
        raise ProjectConfigError(msg) from exc


def save_project_config(repo_root: Path | str, config: ProjectConfig) -> Path:
    """Atomically write project config to `.educode/config.yaml`."""
    config_path = get_config_path(repo_root, create=True)
    tmp_path = config_path.with_name(f"{config_path.name}.tmp")

    payload = config.to_yaml_dict()
    yaml_text = yaml.safe_dump(payload, sort_keys=False, default_flow_style=False)

    try:
        tmp_path.write_text(yaml_text, encoding="utf-8")
        os.replace(tmp_path, config_path)
    except OSError as exc:
        msg = f"Unable to write project config {config_path}"
        raise ProjectConfigError(msg) from exc
    finally:
        if tmp_path.exists() and not config_path.exists():
            tmp_path.unlink(missing_ok=True)

    return config_path
