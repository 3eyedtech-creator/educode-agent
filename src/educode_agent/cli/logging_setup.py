"""CLI logging configuration."""

from __future__ import annotations

import logging
from typing import TextIO

__all__ = ["configure_logging", "get_cli_log_level"]

_DEFAULT_FORMAT = "%(asctime)s level=%(levelname)s logger=%(name)s msg=%(message)s"
_DEFAULT_DATE_FORMAT = "%Y-%m-%dT%H:%M:%S"


def get_cli_log_level(*, verbose: bool) -> int:
    """Return the process log level for CLI execution."""
    return logging.DEBUG if verbose else logging.WARNING


def configure_logging(*, verbose: bool, stream: TextIO | None = None) -> int:
    """Configure root logging for CLI commands and return the active level."""
    level = get_cli_log_level(verbose=verbose)
    logging.basicConfig(
        level=level,
        format=_DEFAULT_FORMAT,
        datefmt=_DEFAULT_DATE_FORMAT,
        stream=stream,
        force=True,
    )
    return level
