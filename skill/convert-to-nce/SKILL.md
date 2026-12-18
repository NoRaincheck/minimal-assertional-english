---
name: convert-to-nce
description: Convert prose, notes, examples, or game-log notation into parser-compatible Natural Controlled English while preserving meaning and readable Markdown structure.
---

# Convert to NCE

Use this skill when the user asks to convert source material into NCE, make an
example NCE-compatible, or repair NCE wording without changing the source's
meaning.

## Choose the target deliberately

Unless the user specifies otherwise, interpret “NCE-compatible” as the strict,
parser-compatible dialect described in [`docs/spec.md`](../../../docs/spec.md)
and summarized in the repository README. Do not silently claim that fluent
natural prose is strict-parser compatible.

There are two useful targets:

- **Strict NCE:** use atomic, stateless assertions that the current parser can
  validate. This is the default for conversion and compatibility requests.
- **Natural NCE:** preserve more natural prose when the user explicitly asks
  for the broader natural-English target. Follow
  [`NATURAL_ENGLISH_SPEC.md`](../../../NATURAL_ENGLISH_SPEC.md), and disclose
  when a passage is only surface-preserved or is not verified by the strict
  parser.

## Conversion workflow

1. Read the source as meaning, not as a template. Identify named entities,
   facts, actions, checks, results, consequences, dialogue, and scene or
   session boundaries. Preserve source order and do not invent facts.
1. Replace source control notation with explicit English assertions. For a
   check or game-log event, state the action, relevant inputs, result, and
   consequence as separate sentences. Remove markers such as `@(...)`, `d:`,
   `=>`, arrows, and inline result syntax unless the user explicitly wants to
   retain them as prose.
1. Make every strict-NCE sentence express one atomic fact. Split coordinated
   facts when needed, but do not fragment merely for visual effect.
1. Make references explicit. Replace pronouns, variables, and definite
   references such as “the merchant” with the proper name of the entity. Use
   the same capitalized proper noun consistently across sentences.
1. Normalize grammar: use a base-form verb from the active domain, lowercase
   common nouns and attributes, valid proper nouns for constants, and a final
   period on every sentence.
1. Check quantifier scope. A quantified noun is one-shot; do not refer to it
   later with “the ...”. Keep at most one quantifier in a strict sentence and
   do not put quantified subject and object together when that creates flat
   scope ambiguity.
1. Preserve readable Markdown. A sentence remains an NCE sentence regardless
   of its line wrapping. Group related sentences into normal paragraphs, with
   blank lines between distinct beats, scenes, speakers, or topics. Do not put
   every sentence on its own line merely to make the assertions separate.
1. Validate the converted NCE text when possible. Use the repository's public
   parser and the relevant domain configuration; use `uv` for commands. If
   validation is unavailable because required lexical data is missing, say so
   instead of calling the result verified.

## Strict-NCE rules that commonly affect rewrites

- Sentences use transitive, intransitive, or copula forms and end with `.`.
- Verbs are base-form and must be in the active verb dictionary: write
  `Kael ask Barkeep.`, not `Kael asked Barkeep.` or `Kael asks Barkeep.`
- Do not use pronouns or variables. Write `Barkeep lean toward Kael.` rather
  than `He lean toward Kael.`
- Do not use a definite article as a hidden reference. Write `Merchant is missing.` rather than `The merchant is missing.`
- Use a proper noun for a stable entity: `Merchant`, `Barkeep`, and `Kael`.
- Use one fact per sentence. For example, write `Kael roll 16. Kael roll against a difficulty of 12.` rather than combining both facts in one
  assertion.
- Preserve the distinction between an action, its inputs, its result, and its
  fiction. A successful check does not by itself justify inventing the
  consequence.
- Keep dialogue content explicit. If a strict parser cannot represent the
  quotation directly, convert the meaningful proposition into a supported
  assertion and retain the speaker or question context in surrounding prose
  only when that context is not being claimed as a strict assertion.

## Example conversion

Source notation:

```text
@(Kael) Ask the barkeep about the missing merchant
d: Persuasion d20+3=16 vs DC 12 -> Success
=> He leans in and whispers about strange lights at the old mill.
```

Readable NCE-oriented Markdown keeps the related sentences together:

```markdown
Kael asked Barkeep, "What did Barkeep know about Merchant?" Merchant was missing.

Kael made a Persuasion check. Kael rolled a d20. Kael used a plus-three
Persuasion bonus. Kael rolled 16. Kael rolled against a difficulty of 12. The
Persuasion check succeeded.

Barkeep leaned toward Kael. Barkeep whispered about strange Lights at the old
Mill.
```

If strict parser compatibility is required, additionally normalize unsupported
inflections and vocabulary for the configured domain. Do not label the prose
example above strict-parser verified without actually parsing it.

## Verification

For a short strict-NCE block, validate with the public API and the relevant
domain verbs, for example:

```sh
uv run python - <<'PY'
from natural_controlled_english import ControlledEnglish

text = "Kael roll 16. Merchant is missing."
result = ControlledEnglish().validate(text)
if not result.ok:
    raise SystemExit(result)
print("NCE valid")
PY
```

For a repository change, also run `uv run pytest -q` when practical and always
run `git diff --check`. Report three states separately: converted, parser
verified, and unable to verify.

## Final review checklist

- Meaning and source order are preserved.
- No source control markers remain unless intentionally retained.
- Every strict assertion is atomic and ends with a period.
- Pronouns, variables, and hidden definite references are removed or clearly
  kept only in non-assertional surrounding prose.
- Verbs and vocabulary match the selected domain.
- Related sentences are colocated in readable paragraphs.
- Validation status is reported accurately.
