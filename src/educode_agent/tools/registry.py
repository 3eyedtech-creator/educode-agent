"""Tool registry and execution middleware."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

__all__ = [
    "ExecutionContext",
    "ToolDefinition",
    "ToolExecutionError",
    "ToolMiddleware",
    "ToolRegistry",
]


class ToolExecutionError(RuntimeError):
    """Raised when tool execution fails validation or authorization."""


@dataclass(frozen=True, slots=True)
class ExecutionContext:
    """Context propagated through the tool pipeline."""

    session_id: str
    repo_root: Path
    auto_approve: bool
    approve_callback: Callable[[str], bool] | None = None


@dataclass(frozen=True, slots=True)
class ToolDefinition:
    """Metadata and callable for a registered tool."""

    name: str
    description: str
    handler: Callable[[dict[str, Any], ExecutionContext], dict[str, Any]]
    mutates_state: bool = False


class ToolMiddleware(Protocol):
    """Middleware function for tool execution."""

    def __call__(
        self,
        tool: ToolDefinition,
        args: dict[str, Any],
        ctx: ExecutionContext,
        call_next: Callable[[dict[str, Any]], dict[str, Any]],
    ) -> dict[str, Any]: ...


class ToolRegistry:
    """Registry for tool definitions with middleware execution support."""

    def __init__(self) -> None:
        self._tools: dict[str, ToolDefinition] = {}
        self._middleware: list[ToolMiddleware] = []

    def register(self, tool: ToolDefinition) -> None:
        """Register a single tool by unique name."""
        if tool.name in self._tools:
            msg = f"Tool already registered: {tool.name}"
            raise ToolExecutionError(msg)
        self._tools[tool.name] = tool

    def list_tools(self) -> list[ToolDefinition]:
        """Return registered tools sorted by name."""
        return sorted(self._tools.values(), key=lambda item: item.name)

    def get(self, name: str) -> ToolDefinition:
        """Get a tool by name, raising ToolExecutionError when missing."""
        try:
            return self._tools[name]
        except KeyError as exc:
            msg = f"Unknown tool: {name}"
            raise ToolExecutionError(msg) from exc

    def add_middleware(self, middleware: ToolMiddleware) -> None:
        """Append middleware to the execution chain."""
        self._middleware.append(middleware)

    def run(self, name: str, args: dict[str, Any], ctx: ExecutionContext) -> dict[str, Any]:
        """Execute a tool with approval and middleware chain."""
        tool = self.get(name)
        self._ensure_approval(tool, ctx)

        def invoke(index: int, current_args: dict[str, Any]) -> dict[str, Any]:
            if index >= len(self._middleware):
                return tool.handler(current_args, ctx)

            middleware = self._middleware[index]
            return middleware(
                tool,
                current_args,
                ctx,
                lambda next_args: invoke(index + 1, next_args),
            )

        return invoke(0, args)

    def _ensure_approval(self, tool: ToolDefinition, ctx: ExecutionContext) -> None:
        if not tool.mutates_state:
            return
        if ctx.auto_approve:
            return
        if ctx.approve_callback is None:
            msg = f"Tool '{tool.name}' requires approval and no callback is configured"
            raise ToolExecutionError(msg)
        approved = ctx.approve_callback(
            f"Approve execution of mutating tool '{tool.name}'? [y/n]"
        )
        if not approved:
            msg = f"Tool '{tool.name}' was rejected by user"
            raise ToolExecutionError(msg)
