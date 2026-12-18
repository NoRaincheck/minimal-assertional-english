import pytest

from minimal_assertional_english import ControlledEnglish
from minimal_assertional_english.config import ControlledEnglishConfig
from minimal_assertional_english.lexicon import DOMAIN_VERBS


@pytest.mark.parametrize(
    "text",
    [
        "Hero1 enter Castle1.",
        "Hero1 see Merchant1.",
        "Merchant1 carry Sword1.",
        "1 cup of rice and 2 boiled eggs.",
    ],
)
def test_spec_style_simple_examples_parse(text):
    # "carry" is not in the built-in domain verbs; include it explicitly.
    ce = ControlledEnglish(
        config=ControlledEnglishConfig(
            extra_verbs=tuple(DOMAIN_VERBS["dnd"]) + ("carry",)
        )
    )
    doc = ce.parse(text)
    assert doc.type == "document"
    assert ce.validate(text).ok is True
