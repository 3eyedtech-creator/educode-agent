"""Tests for config.paths."""

from __future__ import annotations

from pathlib import Path

import pytest

from educode_agent.config.paths import (
    CONFIG_FILE_NAME,
    SESSIONS_DB_FILE_NAME,
    TASKS_DIR_NAME,
    get_educode_dir,
    get_project_paths,
    get_tasks_dir,
)


def test_get_educode_dir_creates_directory(tmp_path: Path) -> None:
    repo = tmp_path / "my-repo"
    repo.mkdir()

    educode_dir = get_educode_dir(repo)

    assert educode_dir == repo / ".educode"
    assert educode_dir.is_dir()


def test_get_educode_dir_without_create_does_not_mkdir(tmp_path: Path) -> None:
    repo = tmp_path / "my-repo"
    repo.mkdir()

    educode_dir = get_educode_dir(repo, create=False)

    assert educode_dir == repo / ".educode"
    assert not educode_dir.exists()


def test_get_tasks_dir_creates_subdirectory(tmp_path: Path) -> None:
    repo = tmp_path / "my-repo"
    repo.mkdir()

    tasks_dir = get_tasks_dir(repo)

    assert tasks_dir == repo / ".educode" / TASKS_DIR_NAME
    assert tasks_dir.is_dir()


def test_get_project_paths_returns_expected_files(tmp_path: Path) -> None:
    repo = tmp_path / "my-repo"
    repo.mkdir()

    paths = get_project_paths(repo)

    assert paths.root == repo / ".educode"
    assert paths.config.name == CONFIG_FILE_NAME
    assert paths.sessions_db.name == SESSIONS_DB_FILE_NAME
    assert paths.tasks == repo / ".educode" / TASKS_DIR_NAME
    assert paths.root.is_dir()
    assert paths.tasks.is_dir()


def test_get_educode_dir_resolves_relative_repo_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = tmp_path / "relative-repo"
    repo.mkdir()
    monkeypatch.chdir(tmp_path)

    educode_dir = get_educode_dir(Path("relative-repo"))

    assert educode_dir.is_absolute()
    assert educode_dir == (tmp_path / "relative-repo" / ".educode").resolve()
