"""Agent orchestration — supervisor and sub-agents via create_agent."""

from educode_agent.agents.factory import RoleSpec, build_role_agent, default_role_specs
from educode_agent.agents.runtime import LoopRuntime, build_supervisor_runtime
from educode_agent.agents.supervisor import (
    MockSupervisorAgent,
    SupervisorAgent,
    build_supervisor_agent,
)
from educode_agent.agents.supervisor_loop import (
    LoopEscalationRequired,
    SupervisorLoop,
    SupervisorResult,
)

__all__ = [
    "LoopEscalationRequired",
    "LoopRuntime",
    "MockSupervisorAgent",
    "RoleSpec",
    "SupervisorAgent",
    "SupervisorLoop",
    "SupervisorResult",
    "build_role_agent",
    "build_supervisor_agent",
    "build_supervisor_runtime",
    "default_role_specs",
]
