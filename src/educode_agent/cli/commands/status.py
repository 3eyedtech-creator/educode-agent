"""`educode status` command (stub)."""

from __future__ import annotations

import click

__all__ = ["status"]


@click.command()
def status() -> None:
    """Show agent session and project status."""
    click.echo("not implemented")
