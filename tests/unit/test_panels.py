"""Tests for cli.ui.panels."""

from __future__ import annotations

from io import StringIO

from educode_agent.cli.ui.panels import agent_header_panel, completion_panel
from educode_agent.cli.ui.theme import STYLE_AGENT, THEME, themed_console


def test_agent_header_panel_uses_theme() -> None:
    panel = agent_header_panel(
        model="openai:gpt-4o",
        thread_id="thread-1",
        repo_root="/tmp/repo",
        indexed_files=12,
    )
    buffer = StringIO()
    console = themed_console(file=buffer, width=100, force_terminal=True)
    console.print(panel)
    output = buffer.getvalue()
    assert "EduCode Agent" in output
    assert "openai:gpt-4o" in output
    assert STYLE_AGENT in THEME.styles


def test_completion_panel_renders_summary() -> None:
    panel = completion_panel(summary="All tests passed.", thread_id="thread-1")
    buffer = StringIO()
    themed_console(file=buffer, width=100, force_terminal=True).print(panel)
    assert "All tests passed." in buffer.getvalue()
