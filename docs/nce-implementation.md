# Natural Controlled English implementation

[`NATURAL_ENGLISH_SPEC.md`](../NATURAL_ENGLISH_SPEC.md) describes the intended
natural-English language. This page records what the current
`ControlledEnglish` interface actually guarantees, so the target is not
mistaken for already-implemented behavior.

The target is natural English in its authoring experience, not unrestricted
English and not a programming-language syntax. The parser must preserve the
meaning of readable prose when it can establish that meaning uniquely; it must
report unsupported or ambiguous constructions when it cannot. The strict
assertion dialect documented in [`spec.md`](spec.md) is one implemented
foundation for that goal.

## Public interface

Use the existing facade for all NCE work:

```python
from natural_controlled_english import ControlledEnglish
from natural_controlled_english.config import ControlledEnglishConfig

ce = ControlledEnglish(config=ControlledEnglishConfig(mode="nce"))
document = ce.parse(text)
rendered = ce.render(document, mode="natural")
report = ce.analyze(text)
```

Ordinary short NCE assertions use the NCE-compatible Lark grammar and
interpreter. Multi-paragraph natural-looking literary input is recognized by
the facade and parsed by the discourse-preserving literary front end. Both
paths return the same universal `Document` AST shape and can be rendered
through the same interface, but they provide different levels of semantic
interpretation.

## Current guarantees

| Capability              | Current behavior                                                                             | Evidence                                                      |
| ----------------------- | -------------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| Basic assertions        | Parsed into `Action`, `Entity`, `Condition`, and related nodes                               | Existing parser/API tests                                     |
| Unique NCE parse        | Existing ambiguity and lexical guardrails remain active                                      | `tests/test_unique_parse_ace.py`                              |
| Literary chapter input  | Complete proposed Chapter 1 is accepted as 36 discourse paragraphs                           | `tests/integration/literary/pride-and-prejudice-chapter1.nce` |
| Surface preservation    | Natural rendering reproduces the chapter fixture exactly                                     | `tests/test_natural_english_spec_integration.py`              |
| Dialogue classification | Dialogue, questions, and exclamations are retained as discourse kinds                        | `NarrativeSentence.kind`                                      |
| Recoverable sources     | Named speakers and sources such as Mrs. Long are recorded                                    | `NarrativeSentence.speaker/sources`                           |
| Reference mentions      | Pronouns and deictic words are retained; uniquely grounded `I`/`you` references are resolved | `NarrativeSentence.references/resolved_references`            |
| Feature inventory       | Attribution, purpose, temporal, modal, causal, degree, and related markers are recorded      | `NarrativeSentence.features`                                  |
| Diagnostics             | `analyze()` returns a structured AST or error report                                         | `ControlledEnglish.analyze()`                                 |

The literary path is lossless at the surface level. It is not permission to
silently treat every arbitrary paragraph as a fully resolved proposition.
Metadata that cannot be recovered uniquely is left absent rather than guessed.
This is the key boundary between natural surface preservation and full natural
language semantics: preserving words is useful, but it is not the same as
claiming that every relationship, reference, or clause has been resolved.

## Next vertical slices

Implement these in order. Each slice should add a public-interface test before
changing the implementation.

1. **Sentence and clause structure**

   Split literary paragraphs into sentence units while retaining paragraph and
   turn boundaries. Introduce first-class proposition nodes for coordinated,
   subordinate, and reported clauses.

1. **Discourse context**

   Add a document context containing participants, speaker/addressee turns,
   discourse entities, and prior propositions. Resolve `I`, `you`, `he`, `she`,
   `this proposition`, and similar references only when the context produces a
   unique result; otherwise return `ReferenceAmbiguityError`.

1. **Speech acts and attribution**

   Add typed nodes for questions, replies, promises, beliefs, reports, and
   nested sources. Preserve the difference between a person asserting a fact
   and a person reporting that somebody else asserted it.

1. **Tense, aspect, modality, and time**

   Populate the existing action fields and add temporal anchors for expressions
   such as `on Monday`, `before Michaelmas`, and `before the end of next week`.

1. **Comparison and degree-result semantics**

   Represent qualitative comparison, preference, `so ... that`, `such ... that`,
   and counterfactual concession without reducing subjective judgments to
   physical measurements.

1. **Natural realization**

   Extend the renderer only after the semantic nodes exist. `natural` mode may
   preserve authored surface text when available, while generated output must
   honor tense, agreement, reference choices, and dialogue context.

## Change discipline

- Keep NCE behavior backwards compatible unless a test explicitly changes the
  NCE contract.
- Prefer a vertical slice through `parse`, `analyze`, `render`, and the public
  AST rather than a private parser-only feature.
- Do not use a raw-text fallback to claim semantic support for a construction.
  A discourse-preserving surface node is acceptable as an intermediate stage
  only when its limitations are documented here and covered by tests.
- Keep the complete chapter fixture as the primary literary regression test.
- Run `uv run pytest -q`, the repository hooks, and `git diff --check` before
  committing.
