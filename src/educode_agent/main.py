"""CLI entry point for EduCode Agent."""

from __future__ import annotations

from dotenv import load_dotenv

load_dotenv(override=True)

from educode_agent.cli.app import app

__all__ = ["app"]
