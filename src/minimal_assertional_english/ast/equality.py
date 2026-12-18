"""Semantic equality for AST nodes (ignores source spans/metadata)."""

from __future__ import annotations

from typing import Any

from .normalization import normalize


def semantic_equal(a: Any, b: Any) -> bool:
    return normalize(a) == normalize(b)
