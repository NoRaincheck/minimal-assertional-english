# Literary parsing walkthrough

This executable walkthrough shows how the public facade handles a longer
literary input. It demonstrates the boundary between surface-preserving
literary parsing and strict assertion parsing:

1. load an authored chapter fixture;
1. parse it in literary/NCE mode into a discourse document;
1. inspect recovered sentence kinds and discourse metadata; and
1. render the document back to its original natural-language surface.

The fixture is intentionally kept beside this README so the example exercises
the same authored input that the literary integration tests use. The parser
does not claim to resolve every sentence into a fully formal proposition; it
preserves the text and exposes metadata where the structure can be recovered.

This README is collected by `pytest-codeblock` as an opt-in integration test:

```sh
uv run pytest -m integration tests/integration/literary/README.md -q
```

<!-- pytestmark: integration -->

```python name=test_literary_parsing_walkthrough
from pathlib import Path

from natural_controlled_english import ControlledEnglish
from natural_controlled_english.config import ControlledEnglishConfig


chapter_path = Path("tests/integration/literary/pride-and-prejudice-chapter1.nce")
source = chapter_path.read_text(encoding="utf-8").strip()

# Literary/NCE mode selects the discourse-preserving front end for this
# multi-paragraph input while retaining one shared public facade.
engine = ControlledEnglish(config=ControlledEnglishConfig(mode="nce"))
document = engine.parse(source)

assert document.type == "document"
assert len(document.sentences) == 36
assert all(sentence.type == "narrative_sentence" for sentence in document.sentences)

# The parser recovers useful structure without pretending that all prose is a
# completely resolved proposition.
features = {feature for sentence in document.sentences for feature in sentence.features}
assert {"attribution", "purpose", "counterfactual", "obligation"} <= features
assert any(sentence.kind == "question" for sentence in document.sentences)
assert any(sentence.speaker == "Mrs. Bennet" for sentence in document.sentences)
assert any("Mrs. Long" in sentence.sources for sentence in document.sentences)

# Natural rendering is lossless for this fixture: the authored surface text
# survives the parse/render round trip.
rendered = engine.render(document, mode="natural")
assert rendered == source
assert "It is universally acknowledged as true" in rendered
assert "Mr. Bennet possessed such an unusual combination" in rendered
```
