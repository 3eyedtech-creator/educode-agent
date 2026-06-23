"""Root Click application and global options."""

from __future__ import annotations

from pathlib import Path

import click

from educode_agent import __version__
from educode_agent.cli.commands.chat import chat
from educode_agent.cli.commands.config import config_group
from educode_agent.cli.commands.init import init
from educode_agent.cli.commands.run import run
from educode_agent.cli.commands.status import status
from educode_agent.cli.context import build_cli_context
from educode_agent.cli.logging_setup import configure_logging

__all__ = ["app"]


@click.group(invoke_without_command=True)
@click.version_option(__version__, prog_name="educode")
@click.option(
    "-v",
    "--verbose",
    is_flag=True,
    default=False,
    help="Enable verbose (DEBUG) output.",
)
@click.option(
    "--model",
    "model_override",
    default=None,
    help="Override the default LLM model for this invocation.",
)
@click.option(
    "--repo",
    type=click.Path(exists=True, file_okay=False, dir_okay=True, path_type=Path),
    default=".",
    show_default=True,
    help="Repository root (project `.educode/` directory).",
)
@click.pass_context
def app(
    ctx: click.Context,
    verbose: bool,
    model_override: str | None,
    repo: Path,
) -> None:
    """Autonomous coding agent — local-first, RAG-aware multi-agent CLI."""
    configure_logging(verbose=verbose)
    ctx.obj = build_cli_context(
        verbose=verbose,
        model_override=model_override,
        repo_root=repo,
    )
    if ctx.invoked_subcommand is None:
        ctx.invoke(chat)


app.add_command(config_group)
app.add_command(init)
app.add_command(chat)
app.add_command(run)
app.add_command(status)
