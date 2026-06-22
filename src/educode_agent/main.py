"""CLI entry point for EduCode Agent."""

from __future__ import annotations

import click

from educode_agent import __version__

__all__ = ["app"]


@click.group()
@click.version_option(__version__, prog_name="educode")
def app() -> None:
    """Autonomous coding agent — local-first, RAG-aware multi-agent CLI."""
