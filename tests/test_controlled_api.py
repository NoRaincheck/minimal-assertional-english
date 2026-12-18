from natural_controlled_english import ControlledEnglish
from natural_controlled_english.config import ControlledEnglishConfig


def test_controlled_english_parse_and_render_round_trip():
    ce = ControlledEnglish()
    ast = ce.parse("John see a dog.")
    assert ast.type == "document"
    assert ce.validate("John see a dog.").ok is True
    assert ce.canonicalize("John see a dog.") == "John see a dog."


def test_controlled_english_lookup():
    ce = ControlledEnglish()
    info = ce.lookup("dog", pos="n")
    assert info["exists"] is True
    assert "n" in info["wordnet_pos"]


def test_controlled_english_analyze_invalid():
    ce = ControlledEnglish()
    report = ce.analyze("John see a glorb.")
    assert report["ok"] is False
    assert report["error"]["error"] in {"InvalidWordError", "UnknownWordError"}


def test_controlled_english_loads_extensions_from_config():
    ce = ControlledEnglish(
        config=ControlledEnglishConfig(extensions=("cooking", "cooking"))
    )

    assert ce.extensions == ("cooking",)
    assert ce.registry.loaded == ["cooking"]
    assert ce.registry.lexicon["broth"]["semantic_types"] == ["food"]


def test_controlled_english_merges_legacy_and_config_extensions():
    ce = ControlledEnglish(
        extensions=("fantasy",),
        config=ControlledEnglishConfig(extensions=("cooking",)),
    )

    assert ce.extensions == ("cooking", "fantasy")
    assert ce.registry.loaded == ["cooking", "fantasy"]
