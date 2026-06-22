"""Canonical application defaults — single source of truth for unset config."""

from __future__ import annotations

from dataclasses import dataclass

__all__ = [
    "AppDefaults",
    "BudgetDefaults",
    "ContextBudgetDefaults",
    "DEFAULTS",
    "ModelDefaults",
    "RagDefaults",
    "SecurityDefaults",
]


@dataclass(frozen=True, slots=True)
class ModelDefaults:
    """LLM and embedding model identifiers for init_chat_model / init_embeddings."""

    default_model: str = "openai:gpt-4o"
    reviewer_model: str = "openai:gpt-4o-mini"
    embedding_model: str = "openai:text-embedding-3-small"


@dataclass(frozen=True, slots=True)
class BudgetDefaults:
    """Token and cost limits per session and long-running project."""

    session_cost_budget_usd: float = 0.50
    session_token_budget: int = 100_000
    project_token_budget: int = 500_000
    context_compression_threshold: float = 0.80


@dataclass(frozen=True, slots=True)
class ContextBudgetDefaults:
    """Context window allocation (must sum to 1.0)."""

    system: float = 0.20
    rag: float = 0.30
    history: float = 0.30
    output: float = 0.20


@dataclass(frozen=True, slots=True)
class RagDefaults:
    """RAG indexing and retrieval parameters."""

    retrieval_top_k: int = 20
    rerank_top_k: int = 5
    hnsw_m: int = 16
    hnsw_ef_construct: int = 100
    hnsw_search_ef: int = 128
    drift_threshold_percent: float = 5.0
    drift_check_interval_minutes: int = 30


@dataclass(frozen=True, slots=True)
class SecurityDefaults:
    """Sandbox, rate limiting, and revision guard defaults."""

    sandbox_timeout_seconds: int = 30
    tool_calls_per_minute: int = 10
    max_revision_cycles: int = 2


@dataclass(frozen=True, slots=True)
class AppDefaults:
    """Root defaults container exported to settings and runtime modules."""

    models: ModelDefaults
    budget: BudgetDefaults
    context_budget: ContextBudgetDefaults
    rag: RagDefaults
    security: SecurityDefaults


DEFAULTS = AppDefaults(
    models=ModelDefaults(),
    budget=BudgetDefaults(),
    context_budget=ContextBudgetDefaults(),
    rag=RagDefaults(),
    security=SecurityDefaults(),
)
