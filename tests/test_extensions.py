import pytest

from natural_controlled_english.errors import ExtensionConflictError
from natural_controlled_english.extensions.registry import ExtensionRegistry


def test_extension_conflict_detected():
    reg = ExtensionRegistry()
    reg.load({"name": "a", "lexicon": {"dragon": {"lemma": "dragon", "pos": "noun"}}})
    with pytest.raises(ExtensionConflictError):
        reg.load(
            {"name": "b", "lexicon": {"dragon": {"lemma": "dragon", "pos": "verb"}}}
        )
