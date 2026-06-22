"""Application settings and defaults."""

from educode_agent.config.defaults import DEFAULTS, AppDefaults
from educode_agent.config.paths import ProjectPaths, get_educode_dir, get_project_paths
from educode_agent.config.settings import Settings, get_settings, load_settings

__all__ = [
    "DEFAULTS",
    "AppDefaults",
    "ProjectPaths",
    "Settings",
    "get_educode_dir",
    "get_project_paths",
    "get_settings",
    "load_settings",
]
