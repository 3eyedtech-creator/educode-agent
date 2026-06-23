"""Reusable Rich terminal panels."""

from __future__ import annotations

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from educode_agent import __version__
from educode_agent.cli.ui.theme import STYLE_AGENT, STYLE_MUTED, STYLE_SUCCESS, themed_console

__all__ = [
    "agent_header_panel",
    "completion_panel",
    "print_agent_header",
    "print_completion",
    "print_markdown_response",
]


def agent_header_panel(
    *,
    model: str,
    thread_id: str,
    repo_root: str,
    indexed_files: int | None = None,
) -> Panel:
    if indexed_files is not None:
        indexed = f"{indexed_files} files indexed"
    else:
        indexed = "index status unknown"
    body = (
        f"[{STYLE_MUTED}]Repo:[/{STYLE_MUTED}] {repo_root}\n"
        f"[{STYLE_MUTED}]Model:[/{STYLE_MUTED}] {model}\n"
        f"[{STYLE_MUTED}]Thread:[/{STYLE_MUTED}] {thread_id}\n"
        f"[{STYLE_MUTED}]Index:[/{STYLE_MUTED}] {indexed}"
    )
    return Panel(
        body,
        title=f"[{STYLE_AGENT}]EduCode Agent v{__version__}[/{STYLE_AGENT}]",
        border_style=STYLE_AGENT,
    )


def completion_panel(*, summary: str, thread_id: str) -> Panel:
    body = (
        f"[{STYLE_SUCCESS}]Complete[/{STYLE_SUCCESS}]\n"
        f"[{STYLE_MUTED}]thread_id={thread_id}[/{STYLE_MUTED}]\n\n"
        f"{summary}"
    )
    return Panel(body, title="Session", border_style=STYLE_SUCCESS)


def print_agent_header(
    *,
    model: str,
    thread_id: str,
    repo_root: str,
    indexed_files: int | None = None,
    console: Console | None = None,
) -> None:
    target = console or themed_console()
    target.print(
        agent_header_panel(
            model=model,
            thread_id=thread_id,
            repo_root=repo_root,
            indexed_files=indexed_files,
        )
    )


def print_completion(
    *,
    summary: str,
    thread_id: str,
    console: Console | None = None,
) -> None:
    target = console or themed_console()
    target.print(completion_panel(summary=summary, thread_id=thread_id))


def print_markdown_response(text: str, *, console: Console | None = None) -> None:
    target = console or themed_console()
    target.print(Markdown(text))
