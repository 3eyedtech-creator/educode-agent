"""Tests for cli.ui.theme."""

from __future__ import annotations

from io import StringIO

from rich.panel import Panel

from educode_agent.cli.ui.theme import (
    ICONS,
    STYLE_AGENT,
    STYLE_ERROR,
    STYLE_MUTED,
    STYLE_SUCCESS,
    STYLE_WARNING,
    THEME,
    themed_console,
)


def test_theme_defines_required_styles() -> None:
    for style in (STYLE_AGENT, STYLE_SUCCESS, STYLE_WARNING, STYLE_ERROR, STYLE_MUTED):
        assert style in THEME.styles


def test_icons_include_status_glyphs() -> None:
    assert ICONS["thinking"]
    assert ICONS["done"]
    assert ICONS["approval"]
    assert ICONS["error"]


def test_theme_used_by_panel_render() -> None:
    buffer = StringIO()
    console = themed_console(file=buffer, width=80, force_terminal=True, color_system="truecolor")

    panel = Panel(
        f"[{STYLE_SUCCESS}]{ICONS['done']} Complete[/{STYLE_SUCCESS}]\n"
        f"[{STYLE_MUTED}]Session finished[/{STYLE_MUTED}]",
        title=f"[{STYLE_AGENT}]EduCode Agent[/{STYLE_AGENT}]",
        border_style=STYLE_AGENT,
    )
    console.print(panel)

    output = buffer.getvalue()
    assert "EduCode Agent" in output
    assert "Complete" in output
    assert "Session finished" in output


def test_themed_console_applies_theme() -> None:
    buffer = StringIO()
    console = themed_console(file=buffer, width=40, force_terminal=True, color_system="truecolor")
    console.print("[agent]styled[/agent]")
    assert "styled" in buffer.getvalue()
