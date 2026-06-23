"""Default built-in tool registrations for the core loop."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

from educode_agent.tools.registry import ExecutionContext, ToolDefinition, ToolRegistry

__all__ = ["register_default_tools"]


def register_default_tools(registry: ToolRegistry) -> None:
    """Register baseline tools required by role allowlists."""
    registry.register(
        ToolDefinition(
            name="read_file",
            description="Read UTF-8 text file from repository path.",
            handler=_read_file,
        )
    )
    registry.register(
        ToolDefinition(
            name="write_file",
            description="Write UTF-8 content to repository path.",
            handler=_write_file,
            mutates_state=True,
        )
    )
    registry.register(
        ToolDefinition(
            name="git_diff",
            description="Show repository diff.",
            handler=_git_diff,
        )
    )
    registry.register(
        ToolDefinition(
            name="run_terminal",
            description="Run shell command in repository root.",
            handler=_run_terminal,
            mutates_state=True,
        )
    )


def _read_file(args: dict[str, Any], ctx: ExecutionContext) -> dict[str, Any]:
    relative_path = str(args.get("path", "")).strip()
    if not relative_path:
        return {"error": "path is required"}
    target = (ctx.repo_root / relative_path).resolve()
    content = target.read_text(encoding="utf-8")
    return {"path": str(target), "content": content}


def _write_file(args: dict[str, Any], ctx: ExecutionContext) -> dict[str, Any]:
    relative_path = str(args.get("path", "")).strip()
    content = str(args.get("content", ""))
    if not relative_path:
        return {"error": "path is required"}
    target = (ctx.repo_root / relative_path).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return {"path": str(target), "bytes": len(content.encode("utf-8"))}


def _git_diff(args: dict[str, Any], ctx: ExecutionContext) -> dict[str, Any]:
    command = ["git", "diff", "--no-color"]
    return _run_subprocess(command, cwd=ctx.repo_root)


def _run_terminal(args: dict[str, Any], ctx: ExecutionContext) -> dict[str, Any]:
    command = str(args.get("command", "")).strip()
    if not command:
        return {"error": "command is required"}
    return _run_subprocess(command, cwd=ctx.repo_root, shell=True)


def _run_subprocess(
    command: list[str] | str,
    *,
    cwd: Path,
    shell: bool = False,
) -> dict[str, Any]:
    process = subprocess.run(
        command,
        cwd=cwd,
        shell=shell,
        text=True,
        capture_output=True,
        check=False,
    )
    return {
        "exit_code": process.returncode,
        "stdout": process.stdout,
        "stderr": process.stderr,
    }
