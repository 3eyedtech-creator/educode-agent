"""Packaging and distribution metadata tests."""

from __future__ import annotations

import re
import tomllib
from importlib.metadata import entry_points, version
from pathlib import Path

import educode_agent


def test_version_matches_pyproject() -> None:
    pyproject = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
    poetry_version = pyproject["tool"]["poetry"]["version"]
    assert educode_agent.__version__ == poetry_version


def test_pyproject_has_pypi_metadata() -> None:
    pyproject = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
    poetry = pyproject["tool"]["poetry"]

    assert poetry["name"] == "educode-agent"
    assert poetry["license"] == "MIT"
    assert poetry["readme"] == "README.md"
    assert poetry["authors"]
    assert poetry["classifiers"]
    assert poetry["scripts"]["educode"] == "educode_agent.main:app"


def test_educode_console_script_is_registered() -> None:
    scripts = entry_points(group="console_scripts")
    names = {entry.name for entry in scripts}
    assert "educode" in names


def test_installed_distribution_name() -> None:
    dist_version = version("educode-agent")
    assert re.match(r"^\d+\.\d+\.\d+", dist_version)
