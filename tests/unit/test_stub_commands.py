"""Tests for stub CLI commands (init, chat, run, status)."""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from educode_agent.cli.app import app

STUB_COMMANDS = ("init", "chat", "run", "status")


def test_stub_commands_appear_in_help() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    for command in STUB_COMMANDS:
        assert command in result.output


@pytest.mark.parametrize("command", STUB_COMMANDS)
def test_stub_command_prints_not_implemented(tmp_path: Path, command: str) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    runner = CliRunner()

    result = runner.invoke(app, ["--repo", str(repo), command])

    assert result.exit_code == 0, result.output
    assert result.output.strip() == "not implemented"
