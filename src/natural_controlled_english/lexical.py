"""NCE lexical validation against Open English WordNet."""

from __future__ import annotations

import re
from functools import lru_cache
from threading import RLock

import wn
from wn.morphy import Morphy

from .errors import (
    AnaphoraError,
    InvalidWordError,
    NCESyntaxError,
    VariableError,
    WordNetUnavailableError,
)
from .lexicon import PRONOUNS

_WORD = re.compile(r"[A-Za-z][A-Za-z0-9]*")
_VARIABLE = re.compile(
    r"(?<![A-Za-z0-9])(?:X|Entity)[0-9]+(?![A-Za-z0-9])", re.IGNORECASE
)
WORDNET_LEXICON = "oewn:2025+"
_WORDNET_LOCK = RLock()


@lru_cache(maxsize=1)
def _english_wordnet() -> wn.Wordnet:
    try:
        if not wn.lexicons(lexicon=WORDNET_LEXICON):
            raise WordNetUnavailableError(_wordnet_install_message())
        return wn.Wordnet(WORDNET_LEXICON, lemmatizer=Morphy())
    except wn.Error as exc:
        raise WordNetUnavailableError(_wordnet_install_message()) from exc


def _wordnet_install_message() -> str:
    return (
        f"Open English WordNet {WORDNET_LEXICON} is not installed. "
        "Run 'uv run python -m wn download oewn:2025+'."
    )


@lru_cache(maxsize=8192)
def _has_word(form: str, part_of_speech: str | None) -> bool:
    with _WORDNET_LOCK:
        return bool(_english_wordnet().words(form, pos=part_of_speech))


def is_english_word(form: str, *, part_of_speech: str | None = None) -> bool:
    """Check a word or inflected form against the selected English lexicon."""
    return _has_word(form.casefold(), part_of_speech)


@lru_cache(maxsize=8192)
def _wordnet_pos(form: str) -> frozenset[str]:
    with _WORDNET_LOCK:
        return frozenset(word.pos for word in _english_wordnet().words(form))


def wordnet_pos(form: str) -> frozenset[str]:
    """WordNet POS tags for a surface form (noun=n, verb=v, adjective=a/s, adverb=r).

    Used to gate open-class words. When a form has several POS tags the CFG
    slot decides its category, so POS information never creates a second parse.
    """
    return _wordnet_pos(form.casefold())


def require_wordnet_pos(form: str, *parts_of_speech: str) -> None:
    """Require that WordNet gives ``form`` at least one of ``parts_of_speech``."""
    tags = wordnet_pos(form)
    if not tags.intersection(parts_of_speech):
        raise InvalidWordError(
            f"Invalid WordNet category for '{form}': expected "
            f"{'/'.join(parts_of_speech)}, found {sorted(tags) or 'none'}."
        )


def is_english_verb_lemma(form: str) -> bool:
    """Check that a configured NCE verb is a base-form English verb."""
    with _WORDNET_LOCK:
        return any(
            word.lemma().casefold() == form.casefold()
            for word in _english_wordnet().words(form, pos="v")
        )


def require_english_word(form: str, *, part_of_speech: str | None = None) -> None:
    if not is_english_word(form, part_of_speech=part_of_speech):
        msg = f"Invalid English word '{form}'. It is not in Open English WordNet 2025+."
        raise InvalidWordError(msg)


def validate_verbs(verbs: tuple[str, ...]) -> None:
    """Ensure configured closed-class verbs are valid base-form English verbs."""
    for verb in verbs:
        if not is_english_verb_lemma(verb):
            msg = (
                f"Invalid configured verb '{verb}'. It must be a base-form verb "
                "in Open English WordNet 2025+."
            )
            raise InvalidWordError(msg)


def validate_adverbs(adverbs: tuple[str, ...]) -> None:
    """Ensure the closed adverb set contains only WordNet adverbs."""
    for adverb in adverbs:
        if not is_english_word(adverb, part_of_speech="r"):
            msg = (
                f"Invalid configured adverb '{adverb}'. It must be an adverb "
                "in Open English WordNet 2025+."
            )
            raise InvalidWordError(msg)


def validate_lexicon(
    text: str,
    *,
    allow_pronouns: bool = False,
    allow_definite_article: bool = False,
    allow_variables: bool = False,
) -> None:
    """Reject pronouns and variable-like identifiers before parsing."""
    if not allow_variables:
        variable = _VARIABLE.search(text)
        if variable:
            name = variable.group()
            msg = (
                f"NCE Variable Violation: '{name}' is a variable. "
                "Variables are not allowed; use a Proper Noun like Fido."
            )
            raise VariableError(msg)

    for match in _WORD.finditer(text):
        word = match.group()
        low = word.lower()

        if not allow_definite_article and low == "the":
            raise NCESyntaxError(
                "NCE syntax violation: the definite article 'the' is not allowed. "
                "Use a Proper Noun like Fido for a later reference."
            )

        if not allow_pronouns and low in PRONOUNS:
            msg = f"NCE Stateless Violation: '{word}' is a pronoun. Use a Proper Noun like Fido."
            raise AnaphoraError(msg)
