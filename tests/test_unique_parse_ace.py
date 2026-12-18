"""ACE-inspired controlled forms with a hard uniqueness guarantee.

Every accepted sentence must have exactly one Lark parse tree and a direct
syntax->AST mapping (no semantic/disambiguation pass).
"""

from __future__ import annotations

import pytest

from natural_controlled_english import (
    AmbiguityError,
    Conditional,
    Connective,
    Constant,
    InvalidWordError,
    QuantifiedNoun,
    Triple,
    assert_unambiguous,
    count_parses,
    emitter,
    parse_statements,
    verify_nce_round_trip,
)

UNAMBIGUOUS = [
    "John see a dog.",
    "Every man walk.",
    "No dog bark.",
    "John not walk.",
    "Fido is not happy.",
    "John can walk.",
    "John can not walk.",
    "John walk quickly.",
    "John walk and bark.",
    "John walk and Fido bark.",
    "John walk or Fido bark.",
    "If John walk then Fido bark.",
    "If John walk and Fido bark then Goblin1 sleep.",
    "John know that Fido bark.",
    "A dog which chase Fido walk.",
    "Fido is a dog which chase a cat.",
    "John see a dog with a tail.",
    "1 cup of rice and 2 boiled eggs.",
]


@pytest.mark.parametrize("text", UNAMBIGUOUS)
def test_controlled_forms_have_one_parse(text: str) -> None:
    assert count_parses(text) == 1
    assert_unambiguous(text)
    statements = parse_statements(text)
    assert statements
    # direct syntax->meaning: round trip preserves the same AST
    assert parse_statements(emitter.emit_nce(statements)) == statements


def test_predicate_coordination_distributes_subject() -> None:
    stmt = parse_statements("John walk and bark.")[0]
    assert stmt == Connective(
        "and",
        (
            Triple(Constant("john"), "walk", None),
            Triple(Constant("john"), "bark", None),
        ),
    )


def test_clause_coordination_keeps_distinct_subjects() -> None:
    stmt = parse_statements("John walk and Fido bark.")[0]
    assert stmt == Connective(
        "and",
        (
            Triple(Constant("john"), "walk", None),
            Triple(Constant("fido"), "bark", None),
        ),
    )


def test_conditional_ast() -> None:
    stmt = parse_statements("If John walk then Fido bark.")[0]
    assert stmt == Conditional(
        antecedent=Triple(Constant("john"), "walk", None),
        consequent=Triple(Constant("fido"), "bark", None),
    )


def test_negation_modal_and_adverb_are_syntactic() -> None:
    assert parse_statements("John not walk.")[0] == Triple(
        Constant("john"), "walk", None, negated=True
    )
    assert parse_statements("Fido is not happy.")[0] == Triple(
        Constant("fido"), "is", "happy", negated=True
    )
    assert parse_statements("John can not walk quickly.")[0] == Triple(
        Constant("john"), "walk", None, negated=True, modal="can", adverb="quickly"
    )


def test_relative_clause_attaches_in_noun_phrase() -> None:
    stmt = parse_statements("A dog which chase Fido walk.")[0]
    assert isinstance(stmt, Triple)
    assert isinstance(stmt.subject, QuantifiedNoun)
    assert stmt.subject.relative[0].pronoun == "which"
    assert stmt.subject.relative[0].clause.predicate == "chase"
    assert stmt.subject.relative[0].clause.object == Constant("fido")


def test_that_complement() -> None:
    stmt = parse_statements("John know that Fido bark.")[0]
    assert isinstance(stmt, Triple)
    assert stmt.complement == Triple(Constant("fido"), "bark", None)


def test_mixed_connective_is_rejected_as_ambiguous() -> None:
    with pytest.raises(AmbiguityError, match="mixed 'and'/'or'"):
        parse_statements("John walk and Fido bark or Goblin1 sleep.")


def test_wordnet_gates_unknown_common_words() -> None:
    with pytest.raises(InvalidWordError, match="glorb"):
        parse_statements("John see a glorb.")


def test_imperative_is_unambiguous() -> None:
    assert count_parses("Grab karma tokens.", extra_verbs=("grab",)) == 1
    nce = emitter.emit_nce(
        parse_statements("Grab karma tokens.", extra_verbs=("grab",))
    )
    assert nce == "Grab karma tokens."


def test_round_trip_examples() -> None:
    for text in UNAMBIGUOUS:
        assert verify_nce_round_trip(text)
