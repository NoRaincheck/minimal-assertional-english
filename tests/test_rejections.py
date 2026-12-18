"""NCE rejects pronouns, variables and flat-scope violations."""

from __future__ import annotations

import pytest

from natural_controlled_english import (
    AnaphoraError,
    FlatScopeError,
    InvalidVerbError,
    InvalidWordError,
    NCESyntaxError,
    VariableError,
    parse_nce,
)


def test_base_form_verbs_are_accepted() -> None:
    assert parse_nce("John wait.")
    assert parse_nce("Every man walk.")


@pytest.mark.parametrize("verb", ["waits", "walks", "walked"])
def test_non_base_or_unknown_verbs_are_rejected(verb: str) -> None:
    with pytest.raises(InvalidVerbError, match="Must be base-form from"):
        parse_nce(f"John {verb}.")


def test_plural_nouns_and_copula_have_no_number_agreement_check() -> None:
    assert parse_nce("Every dogs are happy.")
    assert parse_nce("Every men are happy.")
    assert parse_nce("John are happy.")


class TestNoAnaphora:
    def test_pronoun_in_second_sentence_is_rejected(self) -> None:
        with pytest.raises(AnaphoraError, match="Use a Proper Noun like Fido"):
            parse_nce("A man wait. He is happy.")

    @pytest.mark.parametrize("pronoun", ["it", "she", "they", "him", "this"])
    def test_all_pronouns_are_rejected(self, pronoun: str) -> None:
        with pytest.raises(AnaphoraError):
            parse_nce(f"John see {pronoun}.")

    def test_proper_noun_replaces_a_pronoun_or_variable(self) -> None:
        triples = parse_nce("A man wait. Fido is happy.")
        assert len(triples) == 2


class TestNoVariables:
    @pytest.mark.parametrize("name", ["X1", "X2", "Entity42"])
    def test_variable_names_are_rejected(self, name: str) -> None:
        with pytest.raises(VariableError, match="Variables are not allowed"):
            parse_nce(f"John see {name}.")

    def test_proper_names_can_end_in_digits(self) -> None:
        assert parse_nce("Server1 see Door2.")


class TestNoScopeTracking:
    @pytest.mark.parametrize(
        ("text", "subject_quantifier", "object_quantifier"),
        [
            ("Every man see some dog.", "every", "some"),
            ("Some dog see every man.", "some", "every"),
            ("Every man see a dog.", "every", "a"),
            ("Every man is a dog.", "every", "a"),
        ],
    )
    def test_either_quantifier_order_is_rejected(
        self, text: str, subject_quantifier: str, object_quantifier: str
    ) -> None:
        with pytest.raises(FlatScopeError) as exc:
            parse_nce(text)
        assert (
            f"Cannot have both '{subject_quantifier}' and '{object_quantifier}'"
            in str(exc.value)
        )
        assert "Proper Noun like Fido" in str(exc.value)

    def test_rewrite_with_proper_noun_is_accepted(self) -> None:
        assert len(parse_nce("Every man see Fido. Fido is a dog.")) == 2


def test_quantified_nouns_cannot_be_referenced_with_definite_article() -> None:
    with pytest.raises(NCESyntaxError, match="definite article 'the' is not allowed"):
        parse_nce("John see a dog. The dog is happy.")


def test_wordnet_accepts_plural_common_nouns_without_agreement_checks() -> None:
    assert parse_nce("Every dogs are happy.")
    assert parse_nce("Every men are happy.")


def test_unknown_common_nouns_are_rejected_by_wordnet() -> None:
    with pytest.raises(InvalidWordError, match="not in Open English WordNet"):
        parse_nce("Every glorb wait.")
