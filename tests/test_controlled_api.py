from minimal_assertional_english import ControlledEnglish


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
