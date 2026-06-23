"""`educode init` command (stub)."""

from __future__ import annotations

import click

__all__ = ["init"]


@click.command()
def init() -> None:
    """Initialize EduCode in the current repository."""
    click.echo("not implemented")
