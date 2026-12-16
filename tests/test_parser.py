"""Spec conformance: grammar, AST, flat scope and closed-class verbs."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pytest

from minimal_assertional_english import (
    AnaphoraError,
    Constant,
    FlatScopeError,
    InvalidVerbError,
    InvalidWordError,
    MAESyntaxError,
    NounPhrase,
    QuantifiedNoun,
    Triple,
    VariableError,
    parse_mae,
)
from minimal_assertional_english.grammar import verb_pattern


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "John see a dog.",
            [Triple(Constant("john"), "see", QuantifiedNoun("exists", "dog"))],
        ),
        (
            "Every man walk.",
            [Triple(QuantifiedNoun("forall", "man"), "walk", None)],
        ),
        (
            "Server1 is happy.",
            [Triple(Constant("server1"), "is", "happy")],
        ),
        (
            "John like Fido.",
            [Triple(Constant("john"), "like", Constant("fido"))],
        ),
        (
            "Fido is a dog.",
            [Triple(Constant("fido"), "is", QuantifiedNoun("exists", "dog"))],
        ),
        (
            "Server42 own Door1.",
            [Triple(Constant("server42"), "own", Constant("door1"))],
        ),
        (
            "Some dog bark. An engineer know Professor1.",
            [
                Triple(QuantifiedNoun("exists", "dog"), "bark", None),
                Triple(
                    QuantifiedNoun("exists", "engineer"),
                    "know",
                    Constant("professor1"),
                ),
            ],
        ),
        (
            "Every dogs are happy.",
            [Triple(QuantifiedNoun("forall", "dogs"), "are", "happy")],
        ),
    ],
)
def test_valid_mae(text: str, expected: list[Triple]) -> None:
    assert parse_mae(text) == expected


@pytest.mark.parametrize(
    ("text", "error"),
    [
        ("John see it.", AnaphoraError),
        ("A man who is happy walk.", AnaphoraError),
        ("John walked.", InvalidVerbError),
        ("John sees.", InvalidVerbError),
        ("John see the dog.", MAESyntaxError),
        ("Every man see a dog.", FlatScopeError),
        ("John see X1.", VariableError),
    ],
)
def test_invalid_mae(text: str, error: type[Exception]) -> None:
    with pytest.raises(error) as exc:
        parse_mae(text)
    assert isinstance(exc.value, ValueError), "all MAE errors are ValueErrors"


def test_flat_scope_error_is_actionable() -> None:
    with pytest.raises(
        FlatScopeError,
        match="MAE Flat Scope Violation: Cannot have both 'every' and 'a'.*Proper Noun",
    ):
        parse_mae("Every man see a dog.")


def test_closed_verb_dictionary_accepts_base_forms_only() -> None:
    with pytest.raises(InvalidVerbError, match="Invalid verb 'mix'"):
        parse_mae("Chef mix Ingredient1.")
    assert (
        parse_mae("Chef mix Ingredient1.", extra_verbs=("mix",))[0].predicate == "mix"
    )
    with pytest.raises(InvalidVerbError, match="Invalid verb 'mixes'"):
        parse_mae("Chef mixes Ingredient1.", extra_verbs=("mix",))
    with pytest.raises(InvalidVerbError, match="Invalid verb 'devour'"):
        parse_mae("Chef devour Ingredient1.", extra_verbs=("mix",))


def test_wordnet_rejects_unknown_common_words() -> None:
    with pytest.raises(InvalidWordError, match="'glorb'"):
        parse_mae("John see a glorb.")
    with pytest.raises(InvalidWordError, match="'glorb'"):
        parse_mae("Fido is glorb.")


def test_wordnet_checks_configured_domain_verbs() -> None:
    with pytest.raises(InvalidWordError, match="configured verb 'glorb'"):
        parse_mae("Chef glorb Flour1.", extra_verbs=("glorb",))
    with pytest.raises(InvalidWordError, match="configured verb 'mixes'"):
        parse_mae("Chef mixes Flour1.", extra_verbs=("mixes",))


def test_syntax_error_has_position() -> None:
    with pytest.raises(MAESyntaxError, match="MAE syntax error"):
        parse_mae("John see a.")


def test_prose_noun_phrase_items() -> None:
    assert parse_mae("1 cup of rice") == [
        Triple(NounPhrase("cup", quantity=1, of=NounPhrase("rice")), "is", "item")
    ]
    assert parse_mae("1 black tea with skim milk") == [
        Triple(
            NounPhrase(
                "tea",
                quantity=1,
                adjectives=("black",),
                with_=(NounPhrase("milk", adjectives=("skim",)),),
            ),
            "is",
            "item",
        )
    ]
    assert parse_mae("1 cup of fried rice and 2 boiled eggs") == [
        Triple(
            NounPhrase("cup", quantity=1, of=NounPhrase("rice", adjectives=("fried",))),
            "is",
            "item",
        ),
        Triple(NounPhrase("eggs", quantity=2, adjectives=("boiled",)), "is", "item"),
    ]


def test_stateless_parser_is_thread_safe() -> None:
    texts = ["John see a dog.", "Every man walk.", "Server1 is happy."] * 20
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(parse_mae, texts))
    expected = [parse_mae(text) for text in texts]
    assert results == expected


def test_verb_pattern_contains_only_base_forms() -> None:
    pattern = verb_pattern(["pass", "walk"])
    assert "pass" in pattern and "walk" in pattern
    assert "passes" not in pattern and "walks" not in pattern
