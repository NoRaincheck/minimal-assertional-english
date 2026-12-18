"""Validation API."""

from __future__ import annotations

from dataclasses import dataclass

from .errors import ControlledEnglishError


@dataclass(frozen=True, slots=True)
class ValidationResult:
    ok: bool
    errors: tuple[dict, ...] = ()

    def to_dict(self) -> dict:
        return {"ok": self.ok, "errors": list(self.errors)}


def validate_text(parse_fn, text: str, **kwargs) -> ValidationResult:
    try:
        parse_fn(text, **kwargs)
    except ControlledEnglishError as exc:
        return ValidationResult(False, (exc.to_dict(),))
    except ValueError as exc:  # backward compat
        return ValidationResult(
            False, ({"error": type(exc).__name__, "message": str(exc)},)
        )
    return ValidationResult(True, ())
