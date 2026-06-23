"""`educode run` command (stub)."""

from __future__ import annotations

import click

__all__ = ["run"]


@click.command()
def run() -> None:
    """Run a single autonomous coding task."""
    click.echo("not implemented")
