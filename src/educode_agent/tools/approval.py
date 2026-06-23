"""HITL approval tool for mutating operations."""

from __future__ import annotations

import subprocess
from collections.abc import Callable
from typing import Any, Literal

from educode_agent.tools.registry import ExecutionContext, ToolDefinition, ToolRegistry

__all__ = ["ApprovalDecision", "ApprovalHandler", "register_approval_tool"]

ApprovalDecision = Literal["approved", "rejected"]
ApprovalHandler = Callable[[str], ApprovalDecision]


def register_approval_tool(
    registry: ToolRegistry,
    *,
    handler: ApprovalHandler,
    auto_approve: bool = False,
) -> None:
    """Register supervisor-facing approval tool."""

    def _approval_tool(args: dict[str, Any], ctx: ExecutionContext) -> dict[str, Any]:
        summary = str(args.get("summary", "Apply pending changes?"))
        if auto_approve or ctx.auto_approve:
            return {"decision": "approved", "summary": summary}

        prompt = f"{summary}\nApprove changes? [y/n/diff]"
        if ctx.approve_callback is not None:
            approved = ctx.approve_callback(prompt)
            if not approved:
                return {"decision": "rejected", "summary": summary}
            return {"decision": "approved", "summary": summary}

        decision = handler(prompt)
        if decision == "rejected":
            return {"decision": "rejected", "summary": summary}

        return {"decision": "approved", "summary": summary}

    registry.register(
        ToolDefinition(
            name="approval_tool",
            description="Request human approval before applying mutating changes.",
            handler=_approval_tool,
            mutates_state=False,
        )
    )


def show_git_diff(repo_root: str) -> str:
    """Return unified git diff for approval preview."""
    process = subprocess.run(
        ["git", "diff", "--no-color"],
        cwd=repo_root,
        text=True,
        capture_output=True,
        check=False,
    )
    if process.stdout.strip():
        return process.stdout
    return process.stderr or "(no diff)"
