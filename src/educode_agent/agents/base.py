"""LangChain v1 agent factory helpers."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Any

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model

__all__ = ["AgentGraph", "build_agent", "build_agent_config", "coerce_response_text"]


AgentGraph = Any


def build_agent_config(thread_id: str) -> dict[str, Any]:
    """Build LangGraph invoke config for a persistent session thread."""
    return {"configurable": {"thread_id": thread_id}}


def build_agent(
    *,
    model: str,
    tools: Sequence[Callable[..., Any]],
    system_prompt: str,
    checkpointer: Any,
    name: str | None = None,
    debug: bool = False,
    middleware: Sequence[Any] = (),
) -> AgentGraph:
    """Create a LangChain v1 agent graph with shared checkpointer."""
    chat_model = init_chat_model(model)
    return create_agent(
        model=chat_model,
        tools=list(tools),
        system_prompt=system_prompt,
        checkpointer=checkpointer,
        debug=debug,
        name=name,
        middleware=list(middleware),
    )


def coerce_response_text(response: dict[str, Any]) -> str:
    """Extract assistant text from an agent invoke result."""
    messages = response.get("messages")
    if isinstance(messages, list) and messages:
        last = messages[-1]
        content = getattr(last, "content", None)
        if content is None and isinstance(last, dict):
            content = last.get("content")
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            joined = "".join(
                part.get("text", "") for part in content if isinstance(part, dict)
            ).strip()
            if joined:
                return joined
    output = response.get("output")
    if isinstance(output, str):
        return output
    return str(response)
