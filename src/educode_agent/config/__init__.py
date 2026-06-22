"""Application settings and defaults."""

from educode_agent.config.defaults import DEFAULTS, AppDefaults
from educode_agent.config.loader import get_user_config_path, resolve_project_config
from educode_agent.config.paths import ProjectPaths, get_educode_dir, get_project_paths
from educode_agent.config.project_config import (
    ProjectConfig,
    ProjectConfigError,
    load_config_mapping,
    load_project_config,
    save_project_config,
)
from educode_agent.config.settings import Settings, get_settings, load_settings

__all__ = [
    "DEFAULTS",
    "AppDefaults",
    "ProjectConfig",
    "ProjectConfigError",
    "ProjectPaths",
    "Settings",
    "get_educode_dir",
    "get_project_paths",
    "get_settings",
    "get_user_config_path",
    "load_config_mapping",
    "load_project_config",
    "load_settings",
    "resolve_project_config",
    "save_project_config",
]
