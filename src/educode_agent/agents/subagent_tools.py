"""Wrap role agents as LangChain tools for the supervisor."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from langchain.tools import tool

from educode_agent.agents.base import build_agent_config, coerce_response_text
from educode_agent.agents.factory import AgentLike

__all__ = ["build_subagent_tools"]


def build_subagent_tools(
    agents: dict[str, AgentLike],
    *,
    thread_id: str,
) -> list[Callable[..., Any]]:
    """Create planner/coder/reviewer/runner/fixer tools for supervisor delegation."""

    @tool
    def planner_tool(task: str) -> str:
        """Break a coding task into concrete implementation steps."""
        return _invoke_agent(agents["planner"], task, thread_id)

    @tool
    def coder_tool(task: str) -> str:
        """Implement code changes for the given task description."""
        return _invoke_agent(agents["coder"], task, thread_id)

    @tool
    def reviewer_tool(summary: str) -> str:
        """Review code changes and return APPROVED or actionable feedback."""
        return _invoke_agent(agents["reviewer"], summary, thread_id)

    @tool
    def runner_tool(command_context: str) -> str:
        """Run tests or validation commands and summarize results."""
        return _invoke_agent(agents["runner"], command_context, thread_id)

    @tool
    def fixer_tool(feedback: str) -> str:
        """Apply minimal fixes based on reviewer or test feedback."""
        return _invoke_agent(agents["fixer"], feedback, thread_id)

    return [planner_tool, coder_tool, reviewer_tool, runner_tool, fixer_tool]


def _invoke_agent(agent: AgentLike, prompt: str, thread_id: str) -> str:
    payload = {"messages": [{"role": "user", "content": prompt}]}
    response = agent.invoke(payload, config=build_agent_config(thread_id))
    return coerce_response_text(response)
