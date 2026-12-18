"""Build the Lark grammar from mae.lark, injecting closed lexical sets."""

from __future__ import annotations

import re
from collections.abc import Iterable
from functools import lru_cache
from pathlib import Path

from .lexicon import DEFAULT_ADVERBS, DEFAULT_VERBS

_VERB_LINE = re.compile(r"^VERB\.\d+: /.*/$", re.MULTILINE)
_ADVERB_LINE = re.compile(r"^ADVERB\.\d+: /.*/$", re.MULTILINE)
_WORD_LINE = re.compile(r"^WORD: /.*/$", re.MULTILINE)
_RESERVED_WORDS = (
    "is",
    "are",
    "every",
    "a",
    "an",
    "some",
    "no",
    "of",
    "with",
    "and",
    "or",
    "not",
    "if",
    "then",
    "that",
    "which",
    "who",
    "can",
    "must",
    "may",
    "should",
    "up",
)


def _alternation(forms: Iterable[str], *, case_insensitive: bool = False) -> str:
    unique = {form.lower() for form in forms}
    ordered = sorted(unique, key=lambda form: (-len(form), form))
    body = "|".join(re.escape(form) for form in ordered)
    return f"(?i:{body})" if case_insensitive and body else body


def verb_pattern(verbs: Iterable[str]) -> str:
    """Regex alternation of the closed, base-form verbs, longest first.

    Case-insensitive to support imperative sentence-initial capitalization while
    keeping the lexicon closed (reserved words cannot be proper nouns).
    """
    body = _alternation(verbs, case_insensitive=True)
    return f"{body}(?![A-Za-z-])" if body else r"(?!)"


def adverb_pattern(adverbs: Iterable[str]) -> str:
    """Regex alternation of the closed, WordNet-validated adverb set."""
    body = _alternation(adverbs)
    return f"{body}(?![a-z-])" if body else r"(?!)"


def word_pattern(adverbs: Iterable[str] = ()) -> str:
    r"""Open-class word regex with reserved words and adverbs excluded.

    Excluding the closed adverb set here is what makes ``John walk quickly.``
    unambiguous: ``quickly`` can only be ADVERB, never an object noun.
    """
    reserved = (*_RESERVED_WORDS, *adverbs)
    body = _alternation(reserved)
    return rf"(?!{body}\b)[a-z][a-z-]*" if body else r"[a-z][a-z-]*"


@lru_cache(maxsize=1)
def _base_grammar() -> str:
    return Path(__file__).with_name("mae.lark").read_text(encoding="utf-8")


@lru_cache(maxsize=64)
def build_grammar(
    extra_verbs: tuple[str, ...] = (), *, allow_open_verbs: bool = False
) -> str:
    """Return a Lark grammar accepting base verbs plus extra_verbs."""
    base = _base_grammar()
    verbs = sorted({*DEFAULT_VERBS, *extra_verbs})
    verb_term = (
        r"VERB.4: /(?!is\b|are\b|can\b|must\b|may\b|should\b)[A-Za-z][A-Za-z-]*(?![A-Za-z-])/"
        if allow_open_verbs
        else f"VERB.4: /{verb_pattern(verbs)}/"
    )
    replacements = (
        (_VERB_LINE, verb_term),
        (_ADVERB_LINE, f"ADVERB.3: /{adverb_pattern(DEFAULT_ADVERBS)}/"),
        (_WORD_LINE, f"WORD: /{word_pattern(DEFAULT_ADVERBS)}/"),
    )
    for pattern, replacement in replacements:
        if not pattern.search(base):
            message = "mae.lark is missing a terminal line that build_grammar replaces"
            raise RuntimeError(message)
        # Use a callable to avoid re.sub backslash-escape processing.
        base = pattern.sub(
            lambda _m, replacement=replacement: replacement, base, count=1
        )
    return base
