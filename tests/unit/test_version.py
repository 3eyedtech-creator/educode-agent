"""Smoke tests for package metadata."""

from __future__ import annotations

import educode_agent


def test_version_matches_package_metadata() -> None:
    assert educode_agent.__version__ == "0.1.1"
