"""Tests for agents.supervisor loop behavior."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pytest

from educode_agent.agents.supervisor_loop import LoopEscalationRequired, SupervisorLoop


@dataclass
class FakeAgent:
    outputs: list[str]
    calls: int = 0

    def invoke(
        self,
        payload: dict[str, Any],
        config: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        _ = payload, config
        idx = min(self.calls, len(self.outputs) - 1)
        self.calls += 1
        return {"messages": [{"role": "assistant", "content": self.outputs[idx]}]}


def test_supervisor_loop_happy_path() -> None:
    loop = SupervisorLoop(
        planner=FakeAgent(["plan-ok"]),
        coder=FakeAgent(["code-ok"]),
        reviewer=FakeAgent(["APPROVED"]),
        runner=FakeAgent(["tests-pass"]),
        fixer=FakeAgent(["fix-ok"]),
    )

    result = loop.run(task="implement endpoint", thread_id="t1", max_revisions=2)

    assert result.approved is True
    assert result.revisions == 0
    assert any(step.startswith("planner:") for step in result.steps)


def test_supervisor_loop_escalates_after_revision_guard() -> None:
    loop = SupervisorLoop(
        planner=FakeAgent(["plan-ok"]),
        coder=FakeAgent(["code-v1", "code-v2", "code-v3"]),
        reviewer=FakeAgent(["REJECTED-1", "REJECTED-2", "REJECTED-3"]),
        runner=FakeAgent(["tests-pass"]),
        fixer=FakeAgent(["fix-1", "fix-2", "fix-3"]),
    )

    with pytest.raises(LoopEscalationRequired, match="Revision guard exhausted"):
        loop.run(task="hard task", thread_id="t1", max_revisions=2)
