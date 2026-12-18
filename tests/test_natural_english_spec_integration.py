from __future__ import annotations

from pathlib import Path

from natural_controlled_english import ControlledEnglish
from natural_controlled_english.config import ControlledEnglishConfig

CHAPTER_NCE = (
    Path(__file__).resolve().parents[1]
    / "tests"
    / "integration"
    / "literary"
    / "pride-and-prejudice-chapter1.nce"
)
FULL_EXAMPLE = (
    Path(__file__).resolve().parents[1]
    / "tests"
    / "integration"
    / "literary"
    / "pride-and-prejudice.md"
)


def test_literary_chapter_is_preserved_and_classified():
    ce = ControlledEnglish(config=ControlledEnglishConfig(mode="nce"))
    source = CHAPTER_NCE.read_text(encoding="utf-8").strip()
    doc = ce.parse(source)

    assert doc.type == "document"
    assert len(doc.sentences) == 36
    assert all(sentence.type == "narrative_sentence" for sentence in doc.sentences)

    rendered = ce.render(doc, mode="natural")
    assert rendered == source
    assert "It is universally acknowledged as true" in rendered
    assert "Mr. Bennet possessed such an unusual combination" in rendered
    assert "Even if twenty such young men" in rendered

    features = {feature for sentence in doc.sentences for feature in sentence.features}
    assert {
        "attribution",
        "purpose",
        "temporal_deadline",
        "counterfactual",
        "commitment",
        "obligation",
    } <= features

    dialogue = [
        sentence
        for sentence in doc.sentences
        if sentence.kind in {"dialogue", "question", "exclamation"}
    ]
    assert len(dialogue) >= 20
    assert any(sentence.speaker == "Mrs. Bennet" for sentence in dialogue)
    assert any("Mrs. Long" in sentence.sources for sentence in doc.sentences)
    assert any("you" in sentence.references for sentence in doc.sentences)
    assert any(
        ("i", "Mrs. Bennet") in sentence.resolved_references
        for sentence in doc.sentences
    )

    # Serialization preserves the complete discourse document.
    reparsed = ce.parse(ce.render(doc, mode="canonical"))
    assert reparsed.to_dict() == doc.to_dict()


def test_literary_chapter_analysis_returns_structured_diagnostics():
    ce = ControlledEnglish(config=ControlledEnglishConfig(mode="nce"))
    full_example = FULL_EXAMPLE.read_text(encoding="utf-8")
    assert len(full_example.splitlines()) >= 60

    # Apply the NCE fixture workflow to the authored example itself, not only
    # to the normalized companion translation. Literary NCE preserves source
    # paragraphs while exposing typed discourse metadata.
    doc = ce.parse(full_example)
    assert doc.type == "document"
    assert len(doc.sentences) == 34
    assert all(sentence.type == "narrative_sentence" for sentence in doc.sentences)
    assert ce.render(doc, mode="natural") == full_example.strip()
    assert any(sentence.kind == "question" for sentence in doc.sentences)
    assert any("Mr. Bennet" in sentence.sources for sentence in doc.sentences)

    # The raw literary chapter is the integration target. The parser should
    # analyze it without crashing and return structured diagnostics for
    # unsupported/ambiguous constructions.
    report = ce.analyze(full_example)
    assert isinstance(report, dict)
    assert "ok" in report
    assert "error" in report or "ast" in report

    # At least some normalized key sentences from the chapter parse in NCE mode.
    key_sentences = [
        "Bingley is unmarried.",
        "MrsBennet know that Bingley is unmarried.",
        "If Bingley arrive then MrBennet visit Bingley.",
        "MrBennet like Lizzy.",
        "MrsBennet is nervous.",
    ]
    for sentence in key_sentences:
        ast = ce.parse(sentence)
        assert ce.validate(sentence).ok is True
        assert len(ce.interpretations(sentence)) == 1
        assert ast.type == "document"
