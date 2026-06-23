"""`educode chat` command (stub)."""

from __future__ import annotations

import click

__all__ = ["chat"]


@click.command()
def chat() -> None:
    """Start an interactive chat session with the coding agent."""
    click.echo("not implemented")
