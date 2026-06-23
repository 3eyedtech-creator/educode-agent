"""Tests for tools.approval."""

from __future__ import annotations

from pathlib import Path

from educode_agent.tools import ExecutionContext, ToolRegistry
from educode_agent.tools.approval import register_approval_tool


def test_approval_tool_auto_approve() -> None:
    registry = ToolRegistry()
    register_approval_tool(registry, handler=lambda _p: "rejected", auto_approve=True)
    ctx = ExecutionContext(session_id="s1", repo_root=Path("."), auto_approve=True)

    result = registry.run("approval_tool", {"summary": "write files"}, ctx)

    assert result["decision"] == "approved"


def test_approval_tool_rejects_without_callback() -> None:
    registry = ToolRegistry()
    register_approval_tool(registry, handler=lambda _p: "rejected", auto_approve=False)
    ctx = ExecutionContext(session_id="s1", repo_root=Path("."), auto_approve=False)

    result = registry.run("approval_tool", {"summary": "write files"}, ctx)

    assert result["decision"] == "rejected"
