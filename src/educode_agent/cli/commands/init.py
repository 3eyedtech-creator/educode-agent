"""`educode init` command."""

from __future__ import annotations

import click
from rich.progress import Progress

from educode_agent.cli.bootstrap import ensure_project_initialized, is_project_initialized
from educode_agent.cli.context import CliContext
from educode_agent.cli.ui.panels import print_agent_header
from educode_agent.config.paths import get_rag_manifest_path

__all__ = ["init"]


@click.command()
@click.option(
    "--skip-index",
    is_flag=True,
    default=False,
    help="Create project config without indexing the repository.",
)
@click.option(
    "--mock-index",
    is_flag=True,
    default=False,
    help="Index with deterministic offline embeddings (for tests).",
)
@click.pass_obj
def init(cli_ctx: CliContext, skip_index: bool, mock_index: bool) -> None:
    """Initialize EduCode in the current repository."""
    already_initialized = is_project_initialized(cli_ctx.repo_root)

    try:
        with Progress() as progress:
            task_id = progress.add_task("Indexing repository...", total=None)

            def _on_progress(current: int, total: int, file_path: str) -> None:
                progress.update(task_id, total=total, completed=current, description=file_path)

            config = ensure_project_initialized(
                cli_ctx.repo_root,
                strict_api_keys=not mock_index,
                index_repo=not skip_index,
                mock_index=mock_index,
                progress_callback=None if skip_index else _on_progress,
            )
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc

    manifest = get_rag_manifest_path(cli_ctx.repo_root, create=False)
    indexed_files = 0
    if manifest.exists():
        import json

        raw = json.loads(manifest.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            indexed_files = len(raw)

    if already_initialized:
        click.echo("EduCode is already initialized for this repository.")
    else:
        click.echo("Initialized EduCode for this repository.")

    print_agent_header(
        model=cli_ctx.model_override or config.model,
        thread_id="(new session)",
        repo_root=str(cli_ctx.repo_root),
        indexed_files=indexed_files if not skip_index else None,
    )
    click.echo("Ready. Run: educode chat")
