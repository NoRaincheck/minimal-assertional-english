"""Public Controlled English facade.

This is an incremental compatibility layer over the existing MAE parser.
It exposes the target API shape from SPEC.md while preserving current behavior.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .ast_renderer import render_node as render_ast_node
from .config import DEFAULT_CONFIG, ControlledEnglishConfig
from .errors import MAEError, ResourceLimitError, RoundTripError
from .extensions.registry import load_extensions
from .interpreter import interpret
from .parser import MAEParser
from .renderer import render_mae
from .validator import ValidationResult, validate_text


@dataclass
class ControlledEnglish:
    extensions: tuple[str, ...] = ()
    config: ControlledEnglishConfig = DEFAULT_CONFIG

    def __post_init__(self) -> None:
        self.registry = load_extensions(self.extensions)
        merged = tuple(self.config.extra_verbs)
        self._parser = MAEParser(extra_verbs=merged)

    def parse(self, text: str, *, root: str = "document"):
        self._check_limits(text)
        statements = self._parser.parse_statements(text)
        doc = interpret(statements)
        if root == "sentence" and len(doc.sentences) == 1:
            return doc.sentences[0]
        return doc

    def parse_statements(self, text: str):
        self._check_limits(text)
        return self._parser.parse_statements(text)

    def validate(self, text: str) -> ValidationResult:
        return validate_text(self.parse, text)

    def analyze(self, text: str) -> dict[str, Any]:
        result: dict[str, Any] = {"ok": False}
        try:
            statements = self.parse_statements(text)
            result["ok"] = True
            result["statement_count"] = len(statements)
            result["interpretations"] = 1
            result["ast"] = interpret(statements).to_dict()
        except MAEError as exc:  # structured diagnostics
            result["error"] = exc.to_dict()
        except ValueError as exc:
            result["error"] = {"error": type(exc).__name__, "message": str(exc)}
        return result

    def interpretations(self, text: str):
        # Current MAE core guarantees one parse/interpretation or error.
        return [self.parse(text)]

    def rewrite(self, text: str, *, mode: str = "explicit") -> str:
        statements = self.parse_statements(text)
        rendered = render_mae(statements, mode=mode)
        # round-trip verification
        if self.parse(rendered).to_dict() != self.parse(text).to_dict():
            raise RoundTripError("Rewrite changed semantic interpretation.")
        return rendered

    def render(self, ast: Any, *, mode: str = "canonical") -> str:
        # Accept MAE statement lists (legacy) or universal AST nodes.
        if isinstance(ast, list):
            return render_mae(ast, mode=mode)
        return render_ast_node(ast, mode=mode)

    def canonicalize(self, text: str) -> str:
        return self.rewrite(text, mode="canonical")

    def register_extension(self, extension: str | dict) -> None:
        self.registry.load(extension)
        if isinstance(extension, str):
            self.extensions = (*self.extensions, extension)

    def lookup(self, word: str, pos: str | None = None) -> dict[str, Any]:
        from .lexical import is_english_word, wordnet_pos

        return {
            "word": word,
            "pos": pos,
            "exists": is_english_word(word, part_of_speech=pos),
            "wordnet_pos": sorted(wordnet_pos(word)),
            "extension": self.registry.lexicon.get(word),
        }

    def _check_limits(self, text: str) -> None:
        limits = self.config.limits
        if len(text) > limits.max_input_chars:
            raise ResourceLimitError(
                f"Input exceeds max_input_chars ({limits.max_input_chars}).",
                text=text,
            )


# Convenience functional wrappers
_default = None


def _default_engine() -> ControlledEnglish:
    global _default
    if _default is None:
        _default = ControlledEnglish()
    return _default


def parse(text: str, **kwargs):
    return _default_engine().parse(text, **kwargs)


def validate(text: str, **kwargs):
    return _default_engine().validate(text, **kwargs)
