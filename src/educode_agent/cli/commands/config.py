"""`educode config` commands."""

from __future__ import annotations

from typing import Any

import click
from pydantic import ValidationError
from rich.console import Console
from rich.table import Table

from educode_agent.cli.context import CliContext
from educode_agent.config.loader import resolve_project_config
from educode_agent.config.project_config import (
    ProjectConfig,
    ProjectConfigError,
    load_project_config,
    save_project_config,
)

__all__ = ["config_group"]

_NULL_MARKERS = frozenset({"", "none", "null"})
_BOOL_KEYS = frozenset({"auto_approve", "strict_api_keys", "langsmith_tracing"})
_NULLABLE_KEYS = frozenset({"active_skill", "qdrant_path"})


def _format_config_value(value: object) -> str:
    if value is None:
        return "-"
    return str(value)


def _parse_config_value(key: str, raw: str) -> Any:
    if key not in ProjectConfig.model_fields:
        valid = ", ".join(sorted(ProjectConfig.model_fields))
        msg = f"Unknown config key {key!r}. Valid keys: {valid}"
        raise click.BadParameter(msg)

    normalized = raw.strip()
    if normalized.lower() in _NULL_MARKERS:
        if key not in _NULLABLE_KEYS:
            msg = f"{key} cannot be cleared; provide a value"
            raise click.BadParameter(msg)
        trial: dict[str, Any] = {key: None}
    elif key in _BOOL_KEYS:
        trial = {key: normalized.lower() in {"1", "true", "yes", "on"}}
    elif key == "token_budget":
        try:
            trial = {key: int(normalized)}
        except ValueError as exc:
            msg = "token_budget must be an integer"
            raise click.BadParameter(msg) from exc
    else:
        trial = {key: normalized}

    try:
        validated = ProjectConfig.model_validate(trial)
    except ValidationError as exc:
        msg = f"Invalid value for {key}: {exc.errors()[0]['msg']}"
        raise click.BadParameter(msg) from exc

    return validated.model_dump()[key]


def _parse_set_pair(pair: str) -> tuple[str, Any]:
    if "=" not in pair:
        msg = f"Expected key=value format, got {pair!r}"
        raise click.BadParameter(msg)

    key, _, raw_value = pair.partition("=")
    key = key.strip()
    if not key:
        msg = f"Missing config key in {pair!r}"
        raise click.BadParameter(msg)

    return key, _parse_config_value(key, raw_value)


def _effective_config(cli_ctx: CliContext) -> ProjectConfig:
    config = resolve_project_config(
        cli_ctx.repo_root,
        educode_home=cli_ctx.settings.educode_home,
    )
    if cli_ctx.model_override is not None:
        return config.model_copy(update={"model": cli_ctx.model_override})
    return config


@click.group(name="config")
def config_group() -> None:
    """Inspect and update project configuration."""


@config_group.command("show")
@click.pass_obj
def show_config(cli_ctx: CliContext) -> None:
    """Show resolved configuration (defaults -> user -> project)."""
    try:
        config = _effective_config(cli_ctx)
    except ProjectConfigError as exc:
        raise click.ClickException(str(exc)) from exc

    table = Table(title="EduCode Configuration", show_header=True, header_style="bold")
    table.add_column("Key", style="cyan", no_wrap=True)
    table.add_column("Value")

    for field_name in ProjectConfig.model_fields:
        table.add_row(field_name, _format_config_value(getattr(config, field_name)))

    Console().print(table)


@config_group.command("set")
@click.argument("pairs", nargs=-1, required=True)
@click.pass_obj
def set_config(cli_ctx: CliContext, pairs: tuple[str, ...]) -> None:
    """Set project config values (e.g. ``model=openai:gpt-4o-mini``)."""
    try:
        current = load_project_config(cli_ctx.repo_root, create_dirs=True)
    except ProjectConfigError as exc:
        raise click.ClickException(str(exc)) from exc

    updates: dict[str, Any] = {}
    for pair in pairs:
        key, value = _parse_set_pair(pair)
        updates[key] = value

    try:
        updated = current.model_copy(update=updates)
        path = save_project_config(cli_ctx.repo_root, updated)
    except ProjectConfigError as exc:
        raise click.ClickException(str(exc)) from exc

    click.echo(f"Updated {path}")
