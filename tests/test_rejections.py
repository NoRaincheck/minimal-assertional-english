"""Ambiguous constructions are rejected, not silently mis-parsed."""

from __future__ import annotations

import pytest

from minimal_assertional_english import (
    AgreementError,
    AnaphoraError,
    FlatScopeError,
    NumberError,
    ScopeAmbiguityError,
    parse_mae,
)


class TestNoAgreementFeatures:
    """MAE has one singular subject type, so base/plural forms simply fail."""

    def test_base_form_fails_with_actionable_error(self) -> None:
        with pytest.raises(AgreementError, match="third-person|waits"):
            parse_mae("John wait.")

    def test_base_form_with_quantified_subject_fails(self) -> None:
        with pytest.raises(AgreementError, match="walks"):
            parse_mae("Every man walk.")

    def test_plural_noun_and_plural_copula_fail(self) -> None:
        with pytest.raises(NumberError, match="plural|dogs"):
            parse_mae("Every dogs are happy.")

    def test_non_mae_copula_fails(self) -> None:
        with pytest.raises(AgreementError, match="only singular 'is'"):
            parse_mae("John are happy.")

    def test_irregular_plural_fails(self) -> None:
        with pytest.raises(NumberError):
            parse_mae("Every men walks.")

    def test_singular_s_noun_is_allowed(self) -> None:
        assert parse_mae("John sees a glass.")

    def test_correct_agreement_is_accepted(self) -> None:
        assert parse_mae("John waits. Every man is happy.")


class TestNoAnaphora:
    def test_pronoun_in_second_sentence_is_rejected(self) -> None:
        with pytest.raises(AnaphoraError, match="X1"):
            parse_mae("A man waits. He is happy.")

    @pytest.mark.parametrize("pronoun", ["it", "she", "they", "him", "this"])
    def test_all_pronouns_are_rejected(self, pronoun: str) -> None:
        with pytest.raises(AnaphoraError):
            parse_mae(f"John sees {pronoun}.")

    def test_identifier_replaces_the_pronoun(self) -> None:
        triples = parse_mae("A man waits. X1 is happy.")
        assert len(triples) == 2


class TestNoScopeTracking:
    @pytest.mark.parametrize(
        "text",
        [
            "Every man sees some dog.",
            "Some dog sees every man.",
            "Every man sees a dog.",
            "Every man owns some cat.",
        ],
    )
    def test_either_quantifier_order_is_rejected(self, text: str) -> None:
        with pytest.raises(ScopeAmbiguityError) as exc:
            parse_mae(text)
        assert isinstance(exc.value, FlatScopeError)
        assert "quantifier order is undefined" in str(exc.value)

    def test_rewrite_with_identifier_is_accepted(self) -> None:
        assert len(parse_mae("Every man sees X1. X1 is a dog.")) == 2
