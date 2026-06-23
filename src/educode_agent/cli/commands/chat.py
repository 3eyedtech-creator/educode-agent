"""`educode chat` command."""

from __future__ import annotations

import click

from educode_agent.cli.bootstrap import (
    ensure_project_initialized,
    is_project_initialized,
    open_project_session,
)
from educode_agent.cli.context import CliContext
from educode_agent.cli.ui.panels import print_agent_header, print_markdown_response

__all__ = ["chat"]


@click.command()
@click.option(
    "--thread-id",
    default=None,
    help="Existing session thread_id to resume.",
)
@click.option(
    "--auto-init/--no-auto-init",
    default=True,
    help="Initialize project automatically when `.educode/` is missing.",
)
@click.pass_obj
def chat(cli_ctx: CliContext, thread_id: str | None, auto_init: bool) -> None:
    """Start an interactive chat session with the coding agent."""
    if auto_init and not is_project_initialized(cli_ctx.repo_root):
        ensure_project_initialized(
            cli_ctx.repo_root,
            strict_api_keys=False,
            index_repo=True,
            mock_index=bool(cli_ctx.model_override and cli_ctx.model_override.startswith("mock:")),
        )

    model = cli_ctx.model_override or _resolved_model(cli_ctx)

    def _approve(prompt: str) -> bool:
        if "diff" in prompt.lower():
            click.echo(prompt)
            response = click.prompt("Approve changes? [y/n]", type=str, default="n")
            return response.strip().lower() in {"y", "yes"}
        response = click.prompt(prompt, type=str, default="n")
        return response.strip().lower() in {"y", "yes"}

    session = open_project_session(
        repo_root=cli_ctx.repo_root,
        model=model,
        educode_home=cli_ctx.settings.educode_home,
        thread_id=thread_id,
        approve_callback=_approve,
        debug=cli_ctx.verbose,
    )

    try:
        print_agent_header(
            model=session.model,
            thread_id=session.session.thread_id,
            repo_root=str(session.repo_root),
        )
        click.echo("Enter your request. Type /exit to quit, /status for session info.")

        while True:
            try:
                user_input = click.prompt("you", prompt_suffix="> ")
            except (EOFError, KeyboardInterrupt):
                click.echo("\nSession paused. Resume with:")
                click.echo(
                    "  educode chat "
                    f"--thread-id {session.session.thread_id} "
                    f"--repo {session.repo_root}"
                )
                break

            command = user_input.strip()
            if not command:
                continue
            if command in {"/exit", "/quit"}:
                break
            if command == "/status":
                click.echo(f"thread_id={session.session.thread_id} model={session.model}")
                continue

            response = session.invoke(command)
            print_markdown_response(response)
    finally:
        session.close()


def _resolved_model(cli_ctx: CliContext) -> str:
    from educode_agent.config.loader import resolve_project_config

    return resolve_project_config(
        cli_ctx.repo_root,
        educode_home=cli_ctx.settings.educode_home,
    ).model
