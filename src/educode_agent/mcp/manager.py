"""MCP tool loading bridge."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from educode_agent.tools.registry import ExecutionContext, ToolDefinition, ToolRegistry

__all__ = ["McpTool", "McpManager"]


@dataclass(frozen=True, slots=True)
class McpTool:
    """Minimal MCP tool descriptor for registry bridging."""

    name: str
    description: str
    mutates_state: bool = False


class McpManager:
    """Loads MCP tool descriptors and registers them in ToolRegistry."""

    def __init__(self, repo_root: Path | str) -> None:
        self.repo_root = Path(repo_root).resolve()
        self._tools: list[McpTool] = []

    def bootstrap(self) -> None:
        """Initialize tool descriptors (placeholder until MCP story implementation)."""
        self._tools = []

    def register_tools(self, registry: ToolRegistry) -> None:
        """Register MCP-backed proxy tools into the common tool registry."""
        for tool in self._tools:
            registry.register(
                ToolDefinition(
                    name=tool.name,
                    description=tool.description,
                    mutates_state=tool.mutates_state,
                    handler=self._build_proxy_handler(tool.name),
                )
            )

    def _build_proxy_handler(self, tool_name: str) -> Any:
        def _handler(args: dict[str, Any], ctx: ExecutionContext) -> dict[str, Any]:
            # Full MCP call wiring is added in MCP epic stories.
            return {
                "tool": tool_name,
                "status": "not_implemented",
                "args": args,
                "session_id": ctx.session_id,
            }

        return _handler
