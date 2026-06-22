"""Shared CLI context propagated to subcommands."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from educode_agent.config.settings import Settings, load_settings

__all__ = ["CliContext", "build_cli_context"]


@dataclass(frozen=True, slots=True)
class CliContext:
    """Runtime context for EduCode CLI commands."""

    verbose: bool
    model_override: str | None
    repo_root: Path
    settings: Settings


def build_cli_context(
    *,
    verbose: bool = False,
    model_override: str | None = None,
    repo_root: Path | str = ".",
    settings: Settings | None = None,
) -> CliContext:
    """Construct CLI context; used by the root Click group and tests."""
    return CliContext(
        verbose=verbose,
        model_override=model_override,
        repo_root=Path(repo_root).resolve(),
        settings=settings or load_settings(strict_api_keys=False),
    )
