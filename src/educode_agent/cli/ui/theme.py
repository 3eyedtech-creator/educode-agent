"""Rich theme — named styles and icons for terminal UI."""

from __future__ import annotations

from rich.console import Console
from rich.theme import Theme

__all__ = [
    "ICONS",
    "STYLE_AGENT",
    "STYLE_AGENT_NAME",
    "STYLE_ERROR",
    "STYLE_MUTED",
    "STYLE_SUCCESS",
    "STYLE_WARNING",
    "THEME",
    "themed_console",
]

STYLE_AGENT = "agent"
STYLE_AGENT_NAME = "agent.name"
STYLE_SUCCESS = "success"
STYLE_WARNING = "warning"
STYLE_ERROR = "error"
STYLE_MUTED = "muted"

THEME = Theme(
    {
        STYLE_AGENT: "bold #14b8a6",
        STYLE_AGENT_NAME: "bold #14b8a6",
        STYLE_SUCCESS: "bold green",
        STYLE_WARNING: "bold yellow",
        STYLE_ERROR: "bold red",
        STYLE_MUTED: "dim",
    }
)

ICONS: dict[str, str] = {
    "thinking": "\u25c9",
    "done": "\u2713",
    "approval": "\u26a0",
    "error": "\u2717",
}


def themed_console(**kwargs: object) -> Console:
    """Return a Rich console using the EduCode theme."""
    return Console(theme=THEME, **kwargs)  # type: ignore[arg-type]
