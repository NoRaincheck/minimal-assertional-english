import pytest

from minimal_assertional_english.errors import ExtensionConflictError
from minimal_assertional_english.extensions.registry import ExtensionRegistry


def test_extension_conflict_detected():
    reg = ExtensionRegistry()
    reg.load({"name": "a", "lexicon": {"dragon": {"lemma": "dragon", "pos": "noun"}}})
    with pytest.raises(ExtensionConflictError):
        reg.load(
            {"name": "b", "lexicon": {"dragon": {"lemma": "dragon", "pos": "verb"}}}
        )
