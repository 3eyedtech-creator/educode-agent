"""LangChain v1 agent factory for supervisor and role agents."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

from educode_agent.tools.registry import ExecutionContext, ToolDefinition, ToolRegistry

__all__ = [
    "AgentLike",
    "RoleSpec",
    "build_role_agent",
    "default_role_specs",
]


class AgentLike(Protocol):
    """Minimal invoke protocol for agent runtime."""

    def invoke(
        self,
        payload: dict[str, Any],
        config: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Invoke the underlying agent/graph."""


@dataclass(frozen=True, slots=True)
class RoleSpec:
    """Role metadata for building sub-agents."""

    name: str
    system_prompt: str
    allowed_tools: tuple[str, ...]


def default_role_specs() -> dict[str, RoleSpec]:
    """Return baseline role prompts and tool allowlists."""
    return {
        "planner": RoleSpec(
            name="planner",
            system_prompt="Decompose task into concrete execution steps and risks.",
            allowed_tools=("read_file", "git_diff"),
        ),
        "coder": RoleSpec(
            name="coder",
            system_prompt="Implement changes incrementally and explain assumptions.",
            allowed_tools=("read_file", "write_file", "git_diff"),
        ),
        "reviewer": RoleSpec(
            name="reviewer",
            system_prompt="Review for correctness, regressions, and missing tests.",
            allowed_tools=("read_file", "git_diff"),
        ),
        "runner": RoleSpec(
            name="runner",
            system_prompt="Run validation commands and summarize failing signals.",
            allowed_tools=("run_terminal",),
        ),
        "fixer": RoleSpec(
            name="fixer",
            system_prompt="Apply minimal patches to address concrete failures.",
            allowed_tools=("read_file", "write_file", "run_terminal"),
        ),
    }


def build_role_agent(
    *,
    role: RoleSpec,
    model: str,
    registry: ToolRegistry,
    execution_context: ExecutionContext,
    checkpointer: Any,
    debug: bool = False,
) -> AgentLike:
    """Build a role-specific LangChain v1 agent graph."""
    tools = _build_langchain_tools(role.allowed_tools, registry, execution_context)
    chat_model = init_chat_model(model)
    return create_agent(
        model=chat_model,
        tools=tools,
        system_prompt=role.system_prompt,
        checkpointer=checkpointer,
        debug=debug,
        name=role.name,
    )


def _build_langchain_tools(
    allowed_tools: tuple[str, ...],
    registry: ToolRegistry,
    execution_context: ExecutionContext,
) -> list[Callable[..., dict[str, Any]]]:
    wrapped: list[Callable[..., dict[str, Any]]] = []

    for tool_name in allowed_tools:
        tool = registry.get(tool_name)
        wrapped.append(_wrap_tool(tool, registry, execution_context))

    return wrapped


def _wrap_tool(
    tool: ToolDefinition,
    registry: ToolRegistry,
    execution_context: ExecutionContext,
) -> Callable[..., dict[str, Any]]:
    def _callable(**kwargs: Any) -> dict[str, Any]:
        return registry.run(tool.name, kwargs, execution_context)

    _callable.__name__ = tool.name
    _callable.__doc__ = tool.description
    return _callable
