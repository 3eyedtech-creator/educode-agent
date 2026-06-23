"""Tests for cli.logging_setup."""

from __future__ import annotations

import logging
from io import StringIO

from educode_agent.cli.logging_setup import configure_logging, get_cli_log_level


def test_get_cli_log_level_respects_verbose_flag() -> None:
    assert get_cli_log_level(verbose=False) == logging.WARNING
    assert get_cli_log_level(verbose=True) == logging.DEBUG


def test_configure_logging_sets_root_level_default_quiet() -> None:
    stream = StringIO()
    configure_logging(verbose=False, stream=stream)
    logger = logging.getLogger("educode_agent.test.quiet")

    logger.debug("debug message")
    logger.info("info message")
    logger.warning("warning message")

    output = stream.getvalue()
    assert "debug message" not in output
    assert "info message" not in output
    assert "warning message" in output


def test_configure_logging_sets_root_level_verbose_debug() -> None:
    stream = StringIO()
    configure_logging(verbose=True, stream=stream)
    logger = logging.getLogger("educode_agent.test.verbose")

    logger.debug("debug message")
    logger.info("info message")

    output = stream.getvalue()
    assert "debug message" in output
    assert "info message" in output
