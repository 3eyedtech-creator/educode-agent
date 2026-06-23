"""Tests for config.settings."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from educode_agent.config.defaults import DEFAULTS
from educode_agent.config.settings import clear_settings_cache, load_settings


@pytest.fixture(autouse=True)
def _clear_settings_cache() -> None:
    clear_settings_cache()
    yield
    clear_settings_cache()


def test_settings_load_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-key")
    monkeypatch.setenv("LANGCHAIN_API_KEY", "ls-test-key")
    monkeypatch.setenv("TAVILY_API_KEY", "tv-test-key")
    monkeypatch.setenv("QDRANT_URL", "http://localhost:6333")
    monkeypatch.setenv("DEFAULT_MODEL", "openai:gpt-4o-mini")

    settings = load_settings(_env_file=None)

    assert settings.openai_api_key is not None
    assert settings.openai_api_key.get_secret_value() == "sk-test-key"
    assert settings.langchain_api_key is not None
    assert settings.langchain_api_key.get_secret_value() == "ls-test-key"
    assert settings.tavily_api_key is not None
    assert settings.tavily_api_key.get_secret_value() == "tv-test-key"
    assert settings.qdrant_url == "http://localhost:6333"
    assert settings.default_model == "openai:gpt-4o-mini"
    assert settings.langsmith_tracing is True


def test_settings_use_defaults_when_env_not_set(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-key")
    monkeypatch.delenv("DEFAULT_MODEL", raising=False)

    settings = load_settings(strict_api_keys=False, _env_file=None)

    assert settings.default_model == DEFAULTS.models.default_model
    assert settings.session_token_budget == DEFAULTS.budget.session_token_budget
    assert settings.project_token_budget == DEFAULTS.budget.project_token_budget


def test_strict_mode_requires_openai_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with pytest.raises(ValidationError) as exc_info:
        load_settings(strict_api_keys=True, _env_file=None)

    assert "OPENAI_API_KEY is required" in str(exc_info.value)


def test_non_strict_mode_allows_missing_openai_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    settings = load_settings(strict_api_keys=False, _env_file=None)

    assert settings.openai_api_key is None


def test_educode_home_expands_user_path(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-key")
    monkeypatch.setenv("EDUCODE_HOME", "~/custom-educode")

    settings = load_settings(_env_file=None)

    assert settings.educode_home.name == "custom-educode"
    assert settings.educode_home.is_absolute()
