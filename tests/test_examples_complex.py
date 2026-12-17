from pathlib import Path

import pytest

from minimal_assertional_english import parse_statements
from minimal_assertional_english.errors import MAEError

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def test_complex_example_parses():
    text = (EXAMPLES / "complex.mae").read_text()
    statements = parse_statements(text)
    assert len(statements) == 12


def test_acceptance_fixtures_document_present():
    text = (EXAMPLES / "acceptance-fixtures.md").read_text()
    # Sanity checks that the requested fixtures are captured.
    for needle in [
        "A ceramic bowl containing two cups of cooked rice",
        "An abandoned fortress containing a hidden chamber",
        "If the sauce is too thick, add one tablespoon of warm water",
        "After washing and draining the rice, transfer the rice",
        "Combine all the ingredients except the butter",
        "Use either two tablespoons of melted butter",
        "Reduce the temperature of the oven in order to prevent the bread from burning",
        "Divide the dough into four equal portions",
        "While the rice is simmering in a covered saucepan",
        "Discard any tomatoes that contain visible mould",
        "If the temperature of the oil is greater than 180 degrees Celsius",
        "Add rice and lentils with butter.",
        "The heroes attack a merchant with a sword.",
        "After rinsing and draining two cups of uncooked brown rice",
        "After investigating a disturbing warning delivered by a frightened merchant",
    ]:
        assert needle in text


@pytest.mark.parametrize(
    "text",
    [
        "A ceramic bowl containing two cups of cooked rice combined with half a cup of lentils and topped with three tablespoons of toasted sesame seeds.",
        "If the sauce is too thick, add one tablespoon of warm water at a time until the sauce reaches the desired consistency.",
        "The heroes must recover three ancient artifacts hidden within separate temples before the next full moon in order to prevent the resurrection of a creature imprisoned beneath the capital city.",
    ],
)
def test_target_spec_examples_are_not_yet_supported(text):
    # These are acceptance fixtures for the target SPEC, not current MAE syntax.
    with pytest.raises((MAEError, ValueError)):
        parse_statements(text)
