"""Skill loading and prompt construction."""

from __future__ import annotations

from dataclasses import dataclass

__all__ = ["Skill", "SkillManager"]


@dataclass(frozen=True, slots=True)
class Skill:
    """A named behavior bundle for agent prompt/tool policy."""

    name: str
    system_prompt: str
    allowed_tools: tuple[str, ...]


class SkillManager:
    """In-memory skill catalog for core loop bootstrap."""

    def __init__(self, skills: list[Skill]) -> None:
        self._skills = {skill.name: skill for skill in skills}

    @classmethod
    def with_defaults(cls) -> SkillManager:
        return cls(
            skills=[
                Skill(
                    name="default",
                    system_prompt=(
                        "You are EduCode supervisor. Plan, implement, review, and run changes "
                        "safely with minimal churn."
                    ),
                    allowed_tools=("read_file", "write_file", "run_terminal", "git_diff"),
                )
            ]
        )

    def resolve(self, active_skill: str | None) -> Skill:
        """Resolve a skill by name; fallback to default."""
        if active_skill and active_skill in self._skills:
            return self._skills[active_skill]
        return self._skills["default"]
