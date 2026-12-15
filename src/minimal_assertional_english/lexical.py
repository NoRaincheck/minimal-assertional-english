"""Pre-parse rejection of ambiguous terms.

MAE deliberately avoids context-sensitive agreement, anaphora and scope
features. Instead of silently mis-interpreting such input, it fails with a
precise, actionable error before the CFG is invoked.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

from .errors import AgreementError, AnaphoraError, NumberError
from .grammar import verb_forms
from .lexicon import (
    IRREGULAR_PLURALS,
    NON_MAE_COPULAS,
    PRONOUNS,
    SINGULAR_S_NOUNS,
)

_WORD = re.compile(r"[A-Za-z][A-Za-z0-9]*")
_QUANTIFIERS = frozenset({"a", "an", "some", "every"})


def _where(text: str, start: int) -> str:
    line = text.count("\n", 0, start) + 1
    column = start - (text.rfind("\n", 0, start) + 1) + 1
    return f"line {line}, column {column}"


def validate_lexicon(text: str, *, extra_verbs: Iterable[str] = ()) -> None:
    """Reject pronouns, non-MAE copulas and ambiguous number before parsing."""
    known_verbs = set(verb_forms(extra_verbs))
    for match in _WORD.finditer(text):
        word = match.group()
        low = word.lower()
        where = _where(text, match.start())

        if low in PRONOUNS:
            msg = (
                f"MAE Statelessness Violation at {where}: {word!r} is a pronoun. "
                "MAE has no anaphora resolution; use an Identifier (X1, X2)."
            )
            raise AnaphoraError(msg)

        if low in NON_MAE_COPULAS:
            msg = (
                f"MAE Agreement Violation at {where}: {word!r} is not a copula. "
                "MAE uses only singular 'is'."
            )
            raise AgreementError(msg)

        if low in known_verbs or low == "is" or low in _QUANTIFIERS:
            continue

        if low in IRREGULAR_PLURALS:
            msg = (
                f"MAE Number Violation at {where}: {word!r} is plural. "
                "MAE nouns are atomic singular terms."
            )
            raise NumberError(msg)

        if low.endswith(("s", "es")) and low not in SINGULAR_S_NOUNS:
            msg = (
                f"MAE Number Violation at {where}: {word!r} looks plural. "
                "Use a singular noun or an Identifier to avoid number ambiguity."
            )
            raise NumberError(msg)
