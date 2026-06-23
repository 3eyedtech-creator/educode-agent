"""`educode run` command."""

from __future__ import annotations

import click

from educode_agent.cli.bootstrap import (
    ensure_project_initialized,
    is_project_initialized,
    open_project_session,
)
from educode_agent.cli.context import CliContext
from educode_agent.cli.ui.panels import (
    print_agent_header,
    print_completion,
    print_markdown_response,
)

__all__ = ["run"]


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
@click.argument("task", nargs=-1, required=True)
@click.pass_obj
def run(
    cli_ctx: CliContext,
    thread_id: str | None,
    auto_init: bool,
    task: tuple[str, ...],
) -> None:
    """Run a single autonomous coding task."""
    task_text = " ".join(task).strip()
    if not task_text:
        raise click.ClickException("Task text cannot be empty")

    if auto_init and not is_project_initialized(cli_ctx.repo_root):
        ensure_project_initialized(
            cli_ctx.repo_root,
            strict_api_keys=False,
            index_repo=True,
            mock_index=bool(cli_ctx.model_override and cli_ctx.model_override.startswith("mock:")),
        )

    model = cli_ctx.model_override or _resolved_model(cli_ctx)

    def _approve(prompt: str) -> bool:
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
        response = session.invoke(task_text)
        print_markdown_response(response)
        print_completion(summary=response, thread_id=session.session.thread_id)
    finally:
        session.close()


def _resolved_model(cli_ctx: CliContext) -> str:
    from educode_agent.config.loader import resolve_project_config

    return resolve_project_config(
        cli_ctx.repo_root,
        educode_home=cli_ctx.settings.educode_home,
    ).model
