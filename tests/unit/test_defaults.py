"""Tests for config.defaults."""

from __future__ import annotations

from educode_agent.config.defaults import DEFAULTS


def test_model_defaults_match_architecture() -> None:
    assert DEFAULTS.models.default_model == "openai:gpt-4o"
    assert DEFAULTS.models.reviewer_model == "openai:gpt-4o-mini"
    assert DEFAULTS.models.embedding_model == "openai:text-embedding-3-small"


def test_budget_defaults_match_architecture() -> None:
    assert DEFAULTS.budget.session_cost_budget_usd == 0.50
    assert DEFAULTS.budget.project_token_budget == 500_000
    assert DEFAULTS.budget.context_compression_threshold == 0.80


def test_context_budget_allocations_sum_to_one() -> None:
    parts = DEFAULTS.context_budget
    total = parts.system + parts.rag + parts.history + parts.output
    assert total == 1.0


def test_rag_defaults_match_architecture() -> None:
    assert DEFAULTS.rag.retrieval_top_k == 20
    assert DEFAULTS.rag.rerank_top_k == 5
    assert DEFAULTS.rag.drift_threshold_percent == 5.0


def test_security_defaults_match_architecture() -> None:
    assert DEFAULTS.security.sandbox_timeout_seconds == 30
    assert DEFAULTS.security.tool_calls_per_minute == 10
    assert DEFAULTS.security.max_revision_cycles == 2
