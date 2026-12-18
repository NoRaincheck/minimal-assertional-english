"""Render semantic/MAE AST nodes to controlled English."""

from __future__ import annotations

from .emitters import MAEEmitter, emitter
from .nodes import Statement


def render_mae(statements: list[Statement], *, mode: str = "canonical") -> str:
    # MAE emitter already produces canonical-ish text; mode hook for future.
    if mode not in {"natural", "explicit", "canonical"}:
        raise ValueError(f"Unknown render mode: {mode}")
    return emitter.emit_mae(statements)


__all__ = ["MAEEmitter", "emitter", "render_mae"]
