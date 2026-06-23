"""`educode run` command."""

from __future__ import annotations

import click

from educode_agent.agents import LoopEscalationRequired, build_supervisor_runtime
from educode_agent.cli.context import CliContext
from educode_agent.config.loader import resolve_project_config
from educode_agent.mcp import McpManager
from educode_agent.memory import SessionManager
from educode_agent.skills import SkillManager
from educode_agent.tools import ToolRegistry, register_default_tools

__all__ = ["run"]


@click.command()
@click.option(
    "--thread-id",
    default=None,
    help="Existing session thread_id to resume.",
)
@click.option(
    "--max-revisions",
    type=int,
    default=2,
    show_default=True,
    help="Maximum coder-reviewer revision cycles before escalation.",
)
@click.argument("task", nargs=-1, required=True)
@click.pass_obj
def run(
    cli_ctx: CliContext,
    thread_id: str | None,
    max_revisions: int,
    task: tuple[str, ...],
) -> None:
    """Run a single autonomous coding task."""
    task_text = " ".join(task).strip()
    if not task_text:
        raise click.ClickException("Task text cannot be empty")

    resolved_config = resolve_project_config(
        cli_ctx.repo_root,
        educode_home=cli_ctx.settings.educode_home,
    )
    selected_model = cli_ctx.model_override or resolved_config.model

    session_manager = SessionManager(cli_ctx.repo_root)
    session = session_manager.load_or_create(thread_id)
    checkpointer = session_manager.get_checkpointer(session)

    registry = ToolRegistry()
    register_default_tools(registry)

    mcp_manager = McpManager(cli_ctx.repo_root)
    mcp_manager.bootstrap()
    mcp_manager.register_tools(registry)

    skill_manager = SkillManager.with_defaults()
    skill_manager.resolve(resolved_config.active_skill)

    def _approve(prompt: str) -> bool:
        response = click.prompt(prompt, type=str, default="n")
        return response.strip().lower() in {"y", "yes"}

    runtime = build_supervisor_runtime(
        model=selected_model,
        session=session,
        registry=registry,
        repo_root=str(cli_ctx.repo_root),
        auto_approve=resolved_config.auto_approve,
        checkpointer=checkpointer,
        approve_callback=_approve,
        debug=cli_ctx.verbose,
    )

    try:
        result = runtime.loop.run(
            task=task_text,
            thread_id=session.thread_id,
            max_revisions=max_revisions,
        )
    except LoopEscalationRequired as exc:
        raise click.ClickException(str(exc)) from exc
    finally:
        session_manager.close()

    click.echo(f"thread_id={result.thread_id}")
    click.echo(f"approved={result.approved}")
    click.echo(f"revisions={result.revisions}")
    click.echo(f"summary={result.summary}")
