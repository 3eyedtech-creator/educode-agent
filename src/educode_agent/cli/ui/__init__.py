"""Rich and Textual UI components."""

from educode_agent.cli.ui.panels import (
    agent_header_panel,
    completion_panel,
    print_agent_header,
    print_completion,
    print_markdown_response,
)
from educode_agent.cli.ui.theme import ICONS, THEME, themed_console

__all__ = [
    "ICONS",
    "THEME",
    "agent_header_panel",
    "completion_panel",
    "print_agent_header",
    "print_completion",
    "print_markdown_response",
    "themed_console",
]
