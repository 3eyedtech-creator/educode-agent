"""Environment-backed application settings."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any, Self

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from educode_agent.config.defaults import DEFAULTS

__all__ = ["Settings", "get_settings", "load_settings"]


class Settings(BaseSettings):
    """Load configuration from environment variables and optional `.env` file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
        case_sensitive=False,
    )

    # API keys
    openai_api_key: SecretStr | None = None
    langchain_api_key: SecretStr | None = None
    tavily_api_key: SecretStr | None = None

    # Vector store
    qdrant_url: str | None = None
    qdrant_path: Path | None = None

    # Paths
    educode_home: Path = Field(
        default_factory=lambda: Path.home() / ".educode",
        description="User-level EduCode config and cache directory",
    )

    # Model overrides (init_chat_model / init_embeddings identifiers)
    default_model: str = Field(default_factory=lambda: DEFAULTS.models.default_model)
    reviewer_model: str = Field(default_factory=lambda: DEFAULTS.models.reviewer_model)
    embedding_model: str = Field(default_factory=lambda: DEFAULTS.models.embedding_model)

    # Budget overrides
    session_cost_budget_usd: float = Field(
        default_factory=lambda: DEFAULTS.budget.session_cost_budget_usd
    )
    session_token_budget: int = Field(default_factory=lambda: DEFAULTS.budget.session_token_budget)
    project_token_budget: int = Field(default_factory=lambda: DEFAULTS.budget.project_token_budget)

    # Feature flags
    strict_api_keys: bool = True
    auto_approve: bool = False
    langsmith_tracing: bool = False

    @field_validator("educode_home", "qdrant_path", mode="before")
    @classmethod
    def expand_user_path(cls, value: str | Path | None) -> Path | None:
        if value is None or value == "":
            return None
        return Path(value).expanduser()

    @model_validator(mode="after")
    def validate_required_api_keys(self) -> Self:
        if not self.strict_api_keys:
            return self

        key = self.openai_api_key
        if key is None or not key.get_secret_value().strip():
            msg = (
                "OPENAI_API_KEY is required when strict_api_keys is enabled. "
                "Set the environment variable or add it to .env, "
                "or pass strict_api_keys=False for local/testing use."
            )
            raise ValueError(msg)

        return self

    @model_validator(mode="after")
    def enable_langsmith_when_configured(self) -> Self:
        if self.langchain_api_key is not None and self.langchain_api_key.get_secret_value().strip():
            self.langsmith_tracing = True
        return self


def load_settings(**overrides: Any) -> Settings:
    """Construct settings, applying explicit overrides (useful in tests)."""
    return Settings(**overrides)


@lru_cache
def get_settings() -> Settings:
    """Return cached settings loaded from the environment."""
    return load_settings()


def clear_settings_cache() -> None:
    """Clear cached settings — call in tests after changing environment."""
    get_settings.cache_clear()
