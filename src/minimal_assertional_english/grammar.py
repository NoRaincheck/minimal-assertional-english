"""Build the Lark grammar from mae.lark, injecting a configurable verb lexicon."""

from __future__ import annotations

import re
from collections.abc import Iterable
from functools import lru_cache
from pathlib import Path

from .lexicon import DEFAULT_VERBS

_VERB_LINE = re.compile(r"^VERB\.2: /.*/$", re.MULTILINE)


def verb_pattern(verbs: Iterable[str]) -> str:
    """Regex alternation of the closed, base-form verbs, longest first."""
    forms = set(verbs)
    alternation = "|".join(
        re.escape(f) for f in sorted(forms, key=lambda s: (-len(s), s))
    )
    return f"(?:{alternation})(?![a-z])" if alternation else r"(?!)"


@lru_cache(maxsize=1)
def _base_grammar() -> str:
    return Path(__file__).with_name("mae.lark").read_text(encoding="utf-8")


@lru_cache(maxsize=32)
def build_grammar(extra_verbs: tuple[str, ...] = ()) -> str:
    """Return a Lark grammar accepting base verbs plus extra_verbs."""
    base = _base_grammar()
    verbs = sorted({*DEFAULT_VERBS, *extra_verbs})
    if not _VERB_LINE.search(base):
        msg = "mae.lark is missing the VERB.2 line that grammar.build_grammar replaces"
        raise RuntimeError(msg)
    return _VERB_LINE.sub(f"VERB.2: /{verb_pattern(verbs)}/", base, count=1)
