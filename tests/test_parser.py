"""Spec conformance: grammar, AST, flat scope and closed-class verbs."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pytest

from minimal_assertional_english import (
    AnaphoraError,
    Constant,
    FlatScopeError,
    MAESyntaxError,
    QuantifiedNoun,
    Triple,
    Variable,
    parse_mae,
)
from minimal_assertional_english.grammar import third_person, verb_pattern


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "John sees a dog.",
            [Triple(Constant("john"), "see", QuantifiedNoun("exists", "dog"))],
        ),
        (
            "Every man walks.",
            [Triple(QuantifiedNoun("forall", "man"), "walk", None)],
        ),
        (
            "Entity1 is happy.",
            [Triple(Variable("Entity1"), "is", "happy")],
        ),
        (
            "John likes Fido.",
            [Triple(Constant("john"), "like", Constant("fido"))],
        ),
        (
            "Fido is a dog.",
            [Triple(Constant("fido"), "is", QuantifiedNoun("exists", "dog"))],
        ),
        (
            "Entity42 owns X1.",
            [Triple(Variable("Entity42"), "own", Variable("X1"))],
        ),
        (
            "Some dog barks. An engineer knows X1.",
            [
                Triple(QuantifiedNoun("exists", "dog"), "bark", None),
                Triple(QuantifiedNoun("exists", "engineer"), "know", Variable("X1")),
            ],
        ),
    ],
)
def test_valid_mae(text: str, expected: list[Triple]) -> None:
    assert parse_mae(text) == expected


@pytest.mark.parametrize(
    ("text", "error"),
    [
        ("John sees it.", AnaphoraError),  # pronoun / stateless violation
        ("The man who is happy walks.", AnaphoraError),  # "who" needs anaphora
        ("John walked.", MAESyntaxError),  # verb conjugation
        ("John sleeping.", MAESyntaxError),  # verb conjugation
        ("John sees the dog.", MAESyntaxError),  # no definite article
        ("Every man sees a dog.", FlatScopeError),  # nested quantifiers
        ("Some man owns every dog.", FlatScopeError),
    ],
)
def test_invalid_mae(text: str, error: type[Exception]) -> None:
    with pytest.raises(error) as exc:
        parse_mae(text)
    assert isinstance(exc.value, ValueError), "all MAE errors are ValueErrors"


def test_flat_scope_error_is_actionable() -> None:
    with pytest.raises(FlatScopeError, match="Identifier"):
        parse_mae("Every man sees a dog.")


def test_closed_verb_dictionary() -> None:
    with pytest.raises(MAESyntaxError):
        parse_mae("Chef mix I1.")
    assert parse_mae("Chef mixes I1.", extra_verbs=("mix",))[0].predicate == "mix"
    # Domain extension does not open the dictionary to arbitrary words.
    with pytest.raises(MAESyntaxError):
        parse_mae("Chef devour I1.", extra_verbs=("mix",))


def test_syntax_error_has_position() -> None:
    with pytest.raises(MAESyntaxError, match="line 1, column 11"):
        parse_mae("John sees the dog.")


def test_stateless_parser_is_thread_safe() -> None:
    texts = ["John sees a dog.", "Every man walks.", "Entity1 is happy."] * 20
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(parse_mae, texts))
    expected = [parse_mae(text) for text in texts]
    assert results == expected


def test_third_person_and_verb_pattern() -> None:
    assert third_person("pass") == "passes"
    assert third_person("chase") == "chases"
    assert third_person("walk") == "walks"
    pattern = verb_pattern(["pass", "walk"])
    assert "pass(?:es|)" not in pattern  # forms are explicit, not guessed
    assert "passes" in pattern and "walks" in pattern
