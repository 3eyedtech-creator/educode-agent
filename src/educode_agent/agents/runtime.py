"""Runtime bootstrap for production supervisor loop."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from educode_agent.agents.factory import AgentLike, build_role_agent, default_role_specs
from educode_agent.agents.supervisor_loop import SupervisorLoop
from educode_agent.memory import SessionContext
from educode_agent.tools import ExecutionContext, ToolRegistry

__all__ = ["LoopRuntime", "build_supervisor_runtime"]


@dataclass(frozen=True, slots=True)
class LoopRuntime:
    """Runtime container for one CLI run invocation."""

    loop: SupervisorLoop
    execution_context: ExecutionContext


def build_supervisor_runtime(
    *,
    model: str,
    session: SessionContext,
    registry: ToolRegistry,
    repo_root: str,
    auto_approve: bool,
    checkpointer: Any,
    approve_callback: Any,
    debug: bool = False,
) -> LoopRuntime:
    """Build role agents and supervisor loop for a run command invocation."""
    execution_context = ExecutionContext(
        session_id=session.thread_id,
        repo_root=Path(repo_root).resolve(),
        auto_approve=auto_approve,
        approve_callback=approve_callback,
    )
    specs = default_role_specs()

    if model.startswith("mock:"):
        planner = _MockAgent("planner")
        coder = _MockAgent("coder")
        reviewer = _MockAgent("reviewer")
        runner = _MockAgent("runner")
        fixer = _MockAgent("fixer")
    else:
        planner = build_role_agent(
            role=specs["planner"],
            model=model,
            registry=registry,
            execution_context=execution_context,
            checkpointer=checkpointer,
            debug=debug,
        )
        coder = build_role_agent(
            role=specs["coder"],
            model=model,
            registry=registry,
            execution_context=execution_context,
            checkpointer=checkpointer,
            debug=debug,
        )
        reviewer = build_role_agent(
            role=specs["reviewer"],
            model=model,
            registry=registry,
            execution_context=execution_context,
            checkpointer=checkpointer,
            debug=debug,
        )
        runner = build_role_agent(
            role=specs["runner"],
            model=model,
            registry=registry,
            execution_context=execution_context,
            checkpointer=checkpointer,
            debug=debug,
        )
        fixer = build_role_agent(
            role=specs["fixer"],
            model=model,
            registry=registry,
            execution_context=execution_context,
            checkpointer=checkpointer,
            debug=debug,
        )

    return LoopRuntime(
        loop=SupervisorLoop(
            planner=planner,
            coder=coder,
            reviewer=reviewer,
            runner=runner,
            fixer=fixer,
        ),
        execution_context=execution_context,
    )


class _MockAgent(AgentLike):
    def __init__(self, role: str) -> None:
        self.role = role

    def invoke(
        self,
        payload: dict[str, Any],
        config: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        prompt = str(payload.get("messages", [{}])[-1].get("content", ""))
        if self.role == "planner":
            text = "Plan: inspect code, implement, validate"
        elif self.role == "reviewer":
            text = "APPROVED: implementation looks correct"
        elif self.role == "runner":
            text = "Validation complete: tests passed"
        elif self.role == "fixer":
            text = "Applied fixes based on feedback"
        else:
            text = f"Implemented task summary: {prompt[:120]}"
        return {"messages": [{"role": "assistant", "content": text}]}
