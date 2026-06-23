"""Supervisor loop orchestration with revision guard and escalation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from educode_agent.agents.factory import AgentLike

__all__ = [
    "LoopEscalationRequired",
    "SupervisorLoop",
    "SupervisorResult",
]


class LoopEscalationRequired(RuntimeError):
    """Raised when revision guard is exhausted without approval."""


@dataclass(frozen=True, slots=True)
class SupervisorResult:
    """Final result of a single run-loop execution."""

    thread_id: str
    approved: bool
    revisions: int
    summary: str
    steps: tuple[str, ...]


class SupervisorLoop:
    """Coordinator for planner/coder/reviewer/runner/fixer role agents."""

    def __init__(
        self,
        *,
        planner: AgentLike,
        coder: AgentLike,
        reviewer: AgentLike,
        runner: AgentLike,
        fixer: AgentLike,
    ) -> None:
        self._planner = planner
        self._coder = coder
        self._reviewer = reviewer
        self._runner = runner
        self._fixer = fixer

    def run(self, *, task: str, thread_id: str, max_revisions: int = 2) -> SupervisorResult:
        """Run orchestration loop with deterministic revision guard."""
        steps: list[str] = []
        plan = self._invoke(self._planner, f"Plan implementation for: {task}", thread_id)
        steps.append(f"planner:{plan}")

        revisions = 0
        code_summary = ""
        feedback = ""
        approved = False

        while revisions <= max_revisions:
            coder_prompt = f"Task: {task}\nPlan: {plan}\nFeedback: {feedback}".strip()
            code_summary = self._invoke(self._coder, coder_prompt, thread_id)
            steps.append(f"coder:{code_summary}")

            review_prompt = (
                "Review this implementation summary and respond APPROVED or REJECTED.\n"
                f"{code_summary}"
            )
            verdict = self._invoke(self._reviewer, review_prompt, thread_id)
            steps.append(f"reviewer:{verdict}")

            if "APPROVED" in verdict.upper():
                approved = True
                break

            revisions += 1
            feedback = verdict
            if revisions > max_revisions:
                break

            fix_prompt = f"Address reviewer feedback:\n{feedback}\nCurrent summary:\n{code_summary}"
            fix_summary = self._invoke(self._fixer, fix_prompt, thread_id)
            steps.append(f"fixer:{fix_summary}")

        if not approved:
            msg = "Revision guard exhausted. Escalation to human required."
            raise LoopEscalationRequired(msg)

        run_summary = self._invoke(self._runner, "Run validation for completed changes.", thread_id)
        steps.append(f"runner:{run_summary}")

        return SupervisorResult(
            thread_id=thread_id,
            approved=approved,
            revisions=revisions,
            summary=code_summary,
            steps=tuple(steps),
        )

    def _invoke(self, agent: AgentLike, prompt: str, thread_id: str) -> str:
        payload = {"messages": [{"role": "user", "content": prompt}]}
        config = {"configurable": {"thread_id": thread_id}}
        response = agent.invoke(payload, config=config)
        return _coerce_response_text(response)


def _coerce_response_text(response: dict[str, Any]) -> str:
    messages = response.get("messages")
    if isinstance(messages, list) and messages:
        last = messages[-1]
        if isinstance(last, dict):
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
