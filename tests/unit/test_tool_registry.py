"""Tests for tools.registry."""

from __future__ import annotations

from pathlib import Path

import pytest

from educode_agent.tools import ExecutionContext, ToolDefinition, ToolExecutionError, ToolRegistry


def test_tool_registry_runs_registered_tool() -> None:
    registry = ToolRegistry()
    registry.register(
        ToolDefinition(
            name="echo",
            description="Echo args",
            handler=lambda args, _ctx: {"echo": args["value"]},
        )
    )
    ctx = ExecutionContext(session_id="s1", repo_root=Path("."), auto_approve=True)

    result = registry.run("echo", {"value": "ok"}, ctx)

    assert result == {"echo": "ok"}


def test_tool_registry_blocks_mutating_tool_without_approval() -> None:
    registry = ToolRegistry()
    registry.register(
        ToolDefinition(
            name="write_file",
            description="Mutates state",
            mutates_state=True,
            handler=lambda args, _ctx: {"ok": True},
        )
    )
    ctx = ExecutionContext(session_id="s1", repo_root=Path("."), auto_approve=False)

    with pytest.raises(ToolExecutionError, match="requires approval"):
        registry.run("write_file", {}, ctx)


def test_tool_registry_uses_approval_callback() -> None:
    registry = ToolRegistry()
    registry.register(
        ToolDefinition(
            name="write_file",
            description="Mutates state",
            mutates_state=True,
            handler=lambda args, _ctx: {"ok": args["ok"]},
        )
    )
    ctx = ExecutionContext(
        session_id="s1",
        repo_root=Path("."),
        auto_approve=False,
        approve_callback=lambda _prompt: True,
    )

    result = registry.run("write_file", {"ok": 1}, ctx)

    assert result == {"ok": 1}
