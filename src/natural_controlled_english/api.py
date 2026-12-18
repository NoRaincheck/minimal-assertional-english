"""Public Controlled English facade.

This is an incremental compatibility layer over the existing NCE parser.
It exposes the target API shape from NATURAL_ENGLISH_SPEC.md while preserving
current behavior.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .config import DEFAULT_CONFIG, ControlledEnglishConfig
from .emitters import emitter
from .errors import NCEError, ResourceLimitError, RoundTripError
from .extensions.registry import load_extensions
from .narrative import looks_like_literary_nce, parse_narrative
from .parser import NCEParser
from .semantic_interpreter import interpret
from .semantic_renderer import render_node as render_semantic_node
from .validator import ValidationResult, validate_text


@dataclass
class ControlledEnglish:
    extensions: tuple[str, ...] = ()
    config: ControlledEnglishConfig = DEFAULT_CONFIG

    def __post_init__(self) -> None:
        # Keep the legacy top-level argument and the config seam equivalent.
        # Config objects are commonly built once and passed through several
        # layers, so ignoring ``config.extensions`` would silently discard
        # part of the caller's configuration.  Preserve declaration order
        # while making repeated names idempotent.
        extension_names = tuple(
            dict.fromkeys((*self.config.extensions, *self.extensions))
        )
        self.extensions = extension_names
        self.registry = load_extensions(extension_names)
        merged = tuple(self.config.extra_verbs)
        allow_pronouns = self.config.allow_pronouns or self.config.mode == "literary"
        allow_definite_article = (
            self.config.allow_definite_article or self.config.mode == "literary"
        )
        allow_open_verbs = (
            self.config.allow_open_verbs or self.config.mode == "literary"
        )
        self._parser = NCEParser(
            extra_verbs=merged,
            allow_pronouns=allow_pronouns,
            allow_definite_article=allow_definite_article,
            allow_open_verbs=allow_open_verbs,
        )

    def parse(self, text: str, *, root: str = "document"):
        self._check_limits(text)
        if self.config.mode in {"nce", "literary"} and looks_like_literary_nce(text):
            return parse_narrative(text)
        normalized = self.normalize_text(text)
        statements = self._parser.parse_statements(normalized)
        doc = interpret(statements)
        if root == "sentence" and len(doc.sentences) == 1:
            return doc.sentences[0]
        return doc

    def normalize_text(self, text: str) -> str:
        """Normalize literary punctuation/quotes into parser-friendly controlled text.

        This is a deterministic preprocessing step for NCE-style inputs (quotes,
        em dashes, curly quotes). It does not guess meaning.
        """
        if self.config.mode not in {"nce", "literary"}:
            return text
        import re

        s = text.strip()
        replacements = {
            "\u201c": '"',
            "\u201d": '"',
            "\u2018": "'",
            "\u2019": "'",
            "\u2014": ", ",
            "\u2013": ", ",
            ";": ",",
            ":": ",",
        }
        for a, b in replacements.items():
            s = s.replace(a, b)
        # remove dialogue quotes
        s = s.replace('"', "")
        # normalize honorifics and join multiword proper names
        s = s.replace("Mr.", "Mr").replace("Mrs.", "Mrs")
        s = re.sub(r"\bMr\s+([A-Z][a-zA-Z]+)\b", r"Mr\1", s)
        s = re.sub(r"\bMrs\s+([A-Z][a-zA-Z]+)\b", r"Mrs\1", s)
        # join simple two-word proper names like Netherfield Park / Lady Lucas
        s = re.sub(
            r"\b([A-Z][a-z]+)\s+([A-Z][a-z]+)\b",
            lambda m: (
                m.group(1) + m.group(2)
                if m.group(1)
                not in {
                    "The",
                    "A",
                    "An",
                    "If",
                    "When",
                    "Whenever",
                    "But",
                    "And",
                    "Or",
                    "After",
                    "Before",
                    "Although",
                    "Though",
                    "Every",
                    "Some",
                    "No",
                    "This",
                    "That",
                    "These",
                    "Those",
                }
                else m.group(0)
            ),
            s,
        )
        # normalize common contracted negation/modal forms for parseability
        s = re.sub(r"\bdo not\b", "not", s, flags=re.IGNORECASE)
        s = re.sub(r"\bdoes not\b", "not", s, flags=re.IGNORECASE)
        s = re.sub(r"\bdid not\b", "not", s, flags=re.IGNORECASE)
        s = re.sub(r"\bcan not\b", "can not", s, flags=re.IGNORECASE)
        # drop commas for current CFG friendliness
        s = s.replace(",", " ")
        s = " ".join(s.split())
        # ensure terminal punctuation for parser
        if s and s[-1] not in ".!?":
            s += "."
        return s

    def parse_statements(self, text: str):
        self._check_limits(text)
        return self._parser.parse_statements(text)

    def validate(self, text: str) -> ValidationResult:
        return validate_text(self.parse, text)

    def analyze(self, text: str) -> dict[str, Any]:
        result: dict[str, Any] = {"ok": False}
        try:
            document = self.parse(text)
            result["ok"] = True
            result["statement_count"] = len(document.sentences)
            result["interpretations"] = 1
            result["ast"] = document.to_dict()
        except NCEError as exc:  # structured diagnostics
            result["error"] = exc.to_dict()
        except ValueError as exc:
            result["error"] = {"error": type(exc).__name__, "message": str(exc)}
        return result

    def interpretations(self, text: str):
        # Current NCE core guarantees one parse/interpretation or error.
        return [self.parse(text)]

    def rewrite(self, text: str, *, mode: str = "explicit") -> str:
        statements = self.parse_statements(text)
        rendered = emitter.emit_nce(statements)
        # round-trip verification
        if self.parse(rendered).to_dict() != self.parse(text).to_dict():
            raise RoundTripError("Rewrite changed semantic interpretation.")
        return rendered

    def render(self, ast: Any, *, mode: str = "canonical") -> str:
        # Accept NCE statement lists (legacy) or universal AST nodes.
        if isinstance(ast, list):
            return emitter.emit_nce(ast)
        return render_semantic_node(ast, mode=mode)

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
