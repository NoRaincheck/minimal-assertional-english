import pytest

from minimal_assertional_english import ControlledEnglish
from minimal_assertional_english.config import ControlledEnglishConfig, Limits
from minimal_assertional_english.errors import ResourceLimitError


def test_max_input_chars_limit():
    ce = ControlledEnglish(
        config=ControlledEnglishConfig(limits=Limits(max_input_chars=10))
    )
    with pytest.raises(ResourceLimitError):
        ce.parse("John see a dog.")
