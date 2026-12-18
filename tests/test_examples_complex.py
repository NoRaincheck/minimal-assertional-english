from pathlib import Path

from natural_controlled_english import parse_statements

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def test_complex_example_contains_twelve_parseable_assertions():
    text = (EXAMPLES / "complex.nce").read_text()

    assert len(parse_statements(text)) == 12
