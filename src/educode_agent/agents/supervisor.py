"""Supervisor agent built with LangChain v1 create_agent."""

from __future__ import annotations

from typing import Any

from langchain.tools import tool

from educode_agent.agents.base import (
    AgentGraph,
    build_agent,
    build_agent_config,
    coerce_response_text,
)
from educode_agent.agents.factory import AgentLike, build_role_agent, default_role_specs
from educode_agent.agents.subagent_tools import build_subagent_tools
from educode_agent.tools.registry import ExecutionContext, ToolRegistry

__all__ = ["MockSupervisorAgent", "SupervisorAgent", "build_supervisor_agent"]

_SUPERVISOR_PROMPT = """You are EduCode, an autonomous coding agent supervisor.

Workflow:
1. Use planner_tool to understand the task and produce a plan.
2. Use coder_tool to implement changes.
3. Use reviewer_tool; if rejected, use fixer_tool and re-review (max 2 revision cycles).
4. Use approval_tool before finalizing mutating changes unless auto-approved.
5. Use runner_tool to validate with tests when appropriate.
6. Use search_codebase to find relevant code before editing.

Answer clearly. For Q&A, search the codebase and read files as needed.
"""


class SupervisorAgent:
    """Thin wrapper around the supervisor LangGraph agent."""

    def __init__(self, graph: AgentGraph, *, thread_id: str) -> None:
        self._graph = graph
        self.thread_id = thread_id

    def invoke(self, message: str) -> str:
        payload = {"messages": [{"role": "user", "content": message}]}
        response = self._graph.invoke(payload, config=build_agent_config(self.thread_id))
        return coerce_response_text(response)


class MockSupervisorAgent:
    """Deterministic supervisor for offline tests and mock mode."""

    def __init__(self, *, thread_id: str) -> None:
        self.thread_id = thread_id
        self._turns = 0

    def invoke(self, message: str) -> str:
        self._turns += 1
        if self._turns == 1:
            return (
                f"Plan: inspect repository and address request.\n"
                f"Summary: mock implementation for '{message[:120]}'.\n"
                f"Validation: tests passed (mock)."
            )
        return f"Follow-up response for: {message[:200]}"


def build_supervisor_agent(
    *,
    model: str,
    registry: ToolRegistry,
    execution_context: ExecutionContext,
    checkpointer: Any,
    thread_id: str,
    skill_prompt: str = "",
    debug: bool = False,
) -> SupervisorAgent | MockSupervisorAgent:
    """Build production or mock supervisor agent for chat/run commands."""
    if model.startswith("mock:"):
        return MockSupervisorAgent(thread_id=thread_id)

    specs = default_role_specs()
    role_agents: dict[str, AgentLike] = {
        role: build_role_agent(
            role=spec,
            model=model,
            registry=registry,
            execution_context=execution_context,
            checkpointer=checkpointer,
            debug=debug,
        )
        for role, spec in specs.items()
    }

    subagent_tools = build_subagent_tools(role_agents, thread_id=thread_id)
    supervisor_tool_names = {"search_codebase", "approval_tool", "read_file", "git_diff"}
    registry_tools = _build_registry_langchain_tools(
        registry,
        execution_context,
        allowed=supervisor_tool_names,
    )
    supervisor_tools = [*subagent_tools, *registry_tools]

    system_prompt = _SUPERVISOR_PROMPT
    if skill_prompt.strip():
        system_prompt = f"{skill_prompt.strip()}\n\n{system_prompt}"

    graph = build_agent(
        model=model,
        tools=supervisor_tools,
        system_prompt=system_prompt,
        checkpointer=checkpointer,
        name="supervisor",
        debug=debug,
    )
    return SupervisorAgent(graph=graph, thread_id=thread_id)


def _build_registry_langchain_tools(
    registry: ToolRegistry,
    execution_context: ExecutionContext,
    *,
    allowed: set[str],
) -> list[Any]:
    tools: list[Any] = []
    for tool_def in registry.list_tools():
        if tool_def.name not in allowed:
            continue
        tools.append(_wrap_registry_tool(tool_def, registry, execution_context))
    return tools


def _wrap_registry_tool(
    tool_def: Any,
    registry: ToolRegistry,
    execution_context: ExecutionContext,
) -> Any:
    name = tool_def.name
    description = tool_def.description

    @tool(name=name, description=description)
    def _callable(**kwargs: Any) -> dict[str, Any]:
        return registry.run(name, kwargs, execution_context)

    return _callable
