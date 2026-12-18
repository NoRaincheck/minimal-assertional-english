# Strict NCE Core Reference

This document describes the strict, assertion-oriented NCE dialect currently
used by the legacy parser and emitters. It is a practical reference for short
machine-readable assertions, not the complete language target.

The project’s broader goal is natural-looking English with deterministic
semantics. Read [`NATURAL_ENGLISH_SPEC.md`](../NATURAL_ENGLISH_SPEC.md) for that
normative target, and [`nce-implementation.md`](nce-implementation.md) for the
boundary between the target and the current runtime. The strict dialect below
is deliberately smaller: it favors a compact, predictable assertion form and
does not define all of the natural prose that the target will eventually cover.

## What “natural” means here

NCE is not a programming language disguised as English. Its sentences use
ordinary words and familiar English shapes, such as:

```text
John see Fido.
Fido is a dog.
Every dog bark.
```

The restrictions exist to protect meaning, not to make authors write formal
notation. When a short assertion would need a pronoun, a hidden variable, or an
ambiguous quantifier scope, repeat the named entity or rewrite the sentence so
that its meaning is explicit.

For example, this is clear and supported:

```text
John see Fido. Fido is a dog. Fido is happy.
```

This is not part of the strict dialect because `the dog` requires a discourse
reference that the core parser does not resolve:

```text
John see a dog. The dog is happy.
```

The broader natural-English target does allow discourse-aware constructions in
principle. That difference is intentional and is tracked in the implementation
status document.

## 1. Purpose

NCE is designed for machine-readable assertions with minimal ambiguity:

- **Stateless:** sentences do not depend on pronouns, variables, or implicit cross-sentence references.
- **Atomic:** each sentence expresses one fact and contains no nested or relative clauses.
- **Flat scope:** each sentence contains at most one quantifier, avoiding quantifier-scope ambiguity.
- **Deterministic:** parsing is grammar-driven and validates vocabulary against configured rules.
- **Closed verbs:** predicates come from an explicit base-form verb dictionary.

## 2. Core lexicon

### 2.1 Proper nouns (constants)

Proper nouns denote explicit named entities.

- Form: starts with an uppercase letter, followed by letters, and may end with digits.
- Examples: `John`, `Fido`, `Server1`, `Door2`.
- Semantics: parsed as `Constant(name)` where `name` is the lowercase canonical form (`Server1` -> `server1`).
- Proper nouns are exempt from Open English WordNet lookup.

Proper nouns are the mechanism for referring to the same entity across sentences:

```text
John see Fido.
Fido is a dog.
Fido is happy.
```

### 2.2 Variables (disallowed)

Variable-like identifiers are not part of NCE.

- Disallowed forms include `X1`, `X2`, `Entity42` (case-insensitive match for `X<number>` / `Entity<number>` tokens).
- Error: `VariableError`.
- Guidance: use a proper noun such as `Fido` or `Server1`.

### 2.3 Pronouns and definite references (disallowed)

NCE has no anaphora resolution.

- Pronouns and context-dependent references are rejected (`it`, `he`, `they`, `this`, etc.).
- The definite article `the` is rejected as syntax.
- Errors: `AnaphoraError` for pronouns; `NCESyntaxError` for `the`.
- Guidance: repeat the proper noun.

Invalid:

```text
John see a dog. The dog is happy.
John see it.
```

Valid:

```text
John see Fido. Fido is a dog. Fido is happy.
```

### 2.4 Common nouns and attributes

Common nouns and bare copula attributes are open-class lowercase words.

- Form: lowercase alphabetic token (`[a-z]+`).
- Must be present in Open English WordNet `oewn:2025+`.
- Plural forms are accepted when WordNet morphology recognizes them (`dogs`, `men`).
- NCE does **not** enforce grammatical number agreement.

Examples accepted by validation/grammar:

```text
Every dogs are happy.
Every men are happy.
John are happy.
```

Unknown common words fail with `InvalidWordError`.

### 2.5 Verbs

Verbs are closed-class and base-form only.

Default verbs:

```text
see, like, own, chase, know, feed, walk, wait, bark, sleep
```

Configured domain verbs extend the default list for a parse:

- `culinary`: `mix`, `add`, `chop`, `heat`, `stir`, `bake`, `measure`, `combine`, `serve`, `boil`
- `dnd`: `attack`, `hit`, `guard`, `open`, `enter`, `hide`, `find`, `take`, `kill`, `heal`, `cast`, `rescue`, `block`
- `guardrails`: `follow`, `avoid`, `refuse`, `answer`, `include`, `explain`, `protect`, `obey`, `mention`, `reveal`, `store`
- `all`: union of the domain lists above

Rules:

- A verb must be in the active configured NCE verb list.
- A configured verb must also be a base-form verb in Open English WordNet 2025+.
- Inflected or non-base forms are rejected (`sees`, `walked`, `waits`).

Error: `InvalidVerbError` for verbs outside the active list; `InvalidWordError` for configured verbs that are not valid base-form WordNet verbs.

### 2.6 Quantifiers

Quantifiers introduce a quantified noun phrase:

- Existential: `a`, `an`, `some`
- Universal: `every`

Quantified noun syntax:

```text
[quantifier] [common-noun]
```

Examples: `a dog`, `some cat`, `every man`.

A quantified noun is one-shot: it cannot be referred to by a later definite noun phrase. Use a proper noun for follow-up assertions.

### 2.7 Copulas

Copulas accepted by grammar:

- `is`
- `are`

NCE accepts both without subject/attribute agreement checks.

## 3. Core grammar

Every sentence ends with a period (`.`). The grammar accepts one or more sentences.

### 3.1 Sentence forms

1. **Transitive**
   ```text
   [Subject] [verb] [Object].
   ```
1. **Intransitive**
   ```text
   [Subject] [verb].
   ```
1. **Copula**
   ```text
   [Subject] is [Attribute].
   [Subject] are [Attribute].
   ```

### 3.2 Subjects, objects, and attributes

- `Subject`: proper noun or quantified noun.
- `Object`: proper noun or quantified noun.
- `Attribute`: lowercase common noun/attribute or quantified noun.

This allows copula noun attributes such as:

```text
Fido is a dog.
```

### 3.3 Abstract grammar

```ebnf
start            ::= sentence+
sentence         ::= transitive | intransitive | copula
transitive       ::= subject verb object "."
intransitive     ::= subject verb "."
copula           ::= subject ("is" | "are") attribute "."
subject          ::= proper_noun | quantified_noun
object           ::= proper_noun | quantified_noun
attribute        ::= common_noun | quantified_noun
quantified_noun  ::= quantifier common_noun
quantifier       ::= "a" | "an" | "some" | "every"
proper_noun      ::= [A-Z][a-zA-Z]+[0-9]*
common_noun      ::= [a-z]+
verb             ::= <configured base-form verb>
```

The implementation grammar is defined in `src/natural_controlled_english/nce.lark` and injected with the active verb list by `grammar.build_grammar()`.

### 3.4 ACE-inspired controlled forms (unique parse)

The grammar is an Attempto Controlled English-inspired subset with a
*structural* uniqueness guarantee. The parser uses Lark Earley with
`ambiguity="explicit"` and rejects any forest with more than one derivation
(`AmbiguityError`). The parse tree maps directly to the AST (no DRS/semantic
pass).

Accepted controlled forms:

- **Coordination:** `John walk and bark.` (shared-subject predicate
  coordination) and `John walk and Fido bark.` / `John walk or Fido bark.`
  (clause coordination). Mixed `and`/`or` in one chain is rejected.
- **Conditionals:** `If John walk then Fido bark.` (`then` is mandatory).
- **Negation/modality/adverbs:** `John not walk.`, `No dog bark.`,
  `Fido is not happy.`, `John can not walk quickly.` (closed modal and adverb
  sets; adverbs are WordNet `r`).
- **Complements:** `John know that Fido bark.` (the complement is a full
  controlled clause).
- **Relative clauses:** `A dog which chase Fido walk.` / `Fido is a dog which chase a cat.` (restrictive; `which`/`who`/`that`, attached before `of`/`with`).
- **Imperatives/items:** `Grab 3 karma tokens.`, `1 cup of rice and 2 boiled eggs.`

Still disallowed for ambiguity/statelessness: pronouns/definite `the`,
variables, noun-phrase coordination, PP attachment choices beyond the fixed
`of`/`with` slots, mixed connective precedence, and quantified subject+object
in one clause (flat scope).

## 4. Semantic constraints

### 4.1 Flat scope

A sentence must not contain a quantified subject and a quantified object/attribute.

Invalid:

```text
Every man see a dog.
Some dog see every man.
Every man is a dog.
```

Error: `FlatScopeError` (a `ScopeAmbiguityError` / `NCEError` / `ValueError`).

The error includes the original quantifiers and suggests rewriting with a proper noun:

```text
Every man see Fido.
Fido is a dog.
```

### 4.2 One fact per sentence

The grammar permits only one clause per sentence and no boolean/relative connectives. Each accepted sentence produces one triple.

### 4.3 Statelessness

The parser keeps no cross-sentence entity memory. It does not resolve pronouns, definite descriptions, or variables. Reuse requires repeating the same proper noun.

### 4.4 WordNet validation

Before parsing, input is scanned for pronouns and variable-like identifiers. During parsing/AST construction:

- common nouns in quantified noun phrases are checked as WordNet nouns (`pos="n"`);
- bare attributes are checked against WordNet;
- verbs are checked as WordNet verbs (`pos="v"`);
- configured verbs are checked at parser construction as base-form WordNet verb lemmas.

WordNet data is local-only at parse time. If `oewn:2025+` is not installed, parsing fails with `WordNetUnavailableError` and an instruction to download it.

## 5. Abstract syntax

The parser produces immutable dataclasses:

```python
Constant(name: str)
QuantifiedNoun(quantifier: "exists" | "forall", noun: str, source_quantifier: str | None)
Triple(subject: Constant | QuantifiedNoun, predicate: str, object: Constant | QuantifiedNoun | str | None)
```

Notes:

- `Constant.name` is lowercase.
- `QuantifiedNoun.quantifier` stores semantic kind (`exists` or `forall`); `source_quantifier` preserves the surface quantifier for diagnostics.
- Copula attributes that are bare lowercase words are represented as strings.
- Intransitive sentences use `object=None`.
- Copula predicates are preserved as `is` or `are`.

## 6. Errors

All NCE errors inherit from `NCEError`, which inherits from `ValueError`.

| Error                     | Meaning                                                                          |
| ------------------------- | -------------------------------------------------------------------------------- |
| `NCESyntaxError`          | Input does not conform to NCE grammar, or uses disallowed syntax such as `the`.  |
| `InvalidVerbError`        | Verb is not in the active base-form NCE verb list.                               |
| `InvalidWordError`        | Common word/configured verb is not valid for the required WordNet lexical class. |
| `AnaphoraError`           | Pronoun/context-dependent reference used.                                        |
| `VariableError`           | Variable-like identifier used (`X1`, `Entity42`).                                |
| `FlatScopeError`          | A sentence contains two quantifiers (subject and object/attribute).              |
| `ScopeAmbiguityError`     | Base class for flat-scope violations.                                            |
| `WordNetUnavailableError` | Local Open English WordNet `oewn:2025+` data is unavailable.                     |

## 7. Public API

Main exports are available from `natural_controlled_english`:

```python
from natural_controlled_english import (
    DOMAIN_VERBS,
    KnowledgeBase,
    emitter,
    parse_nce,
    run_agentic_extraction,
)
```

### 7.1 Parsing

```python
triples = parse_nce("Every goblin guard Door1.", extra_verbs=DOMAIN_VERBS["dnd"])
```

- `parse_nce(text, *, extra_verbs=()) -> list[Triple]`
- `NCEParser(extra_verbs=())` is the reusable parser for one closed verb lexicon.

### 7.2 Emitters

`NCEEmitter` / `emitter` provide deterministic outputs:

- `emit_triples(triples)` -> JSON-friendly SPO records (`const:`, `exists:`, `forall:`, `attr:` encodings).
- `emit_json(triples)` -> formatted JSON string.
- `emit_datalog(triples)` -> Datalog-style facts; quantified nouns become helper facts (`Q1`, `Q2`, ...).
- `emit_nce(triples)` -> canonical NCE text.
- `verify_nce_round_trip(text, extra_verbs=())` -> checks parse/emit/parse identity.

### 7.3 Queries and inference

`KnowledgeBase` stores parsed triples:

- `ask(subject=..., predicate=..., object=...)` filters by predicate and/or node name.
- `infer(max_rounds=10)` performs sound universal instantiation.

Inference rule:

- Given a universal rule `Every <noun> <pred> <obj/attr>.`
- and a fact `<Const> is/are <noun>.`
- derive `<Const> <pred> <obj/attr>.`

Existential facts are not invented.

### 7.4 Agentic extraction

`run_agentic_extraction(user_input, llm, *, extra_verbs=(), max_attempts=3)` implements a deterministic retry loop around an injected LLM callable.

- The LLM is called with `SYSTEM_PROMPT` plus prior parse errors.
- `extract_nce(...)` keeps parseable NCE-like sentences and actionable semantic failures from model output.
- Parse errors are fed back for retry.
- Success returns `AgentResult(triples, nce, attempts, errors)`.
- Exhaustion raises `NCEError`.

## 8. Command-line interface

The package exposes `minimal-assertional-english`:

```sh
echo 'John see a dog. Every man walk.' | uv run minimal-assertional-english --domain default
```

Options:

- `text` positional argument (optional; stdin is used when omitted)
- `--domain {default,culinary,dnd,guardrails,all}`
- output mode (mutually exclusive): `--json` (default), `--datalog`, `--nce`, `--infer`

## 9. Examples

Valid:

```text
John see a dog.
Every man walk.
Server1 is happy.
John see Fido. Fido is a dog. Fido is happy.
Every dogs are happy.
```

Invalid:

```text
John sees a dog.                 # InvalidVerbError (not base form)
John see it.                     # AnaphoraError
John see X1.                     # VariableError
Every man see some dog.          # FlatScopeError
John see a dog. The dog is happy. # NCESyntaxError (definite article)
John see a glorb.                # InvalidWordError (not in WordNet)
```

## 10. Setup and verification

NCE parsing requires the local Open English WordNet data:

```sh
uv sync
uv run python -m wn download oewn:2025+
```

Project verification commands:

```sh
uv run pytest -q
uv run ruff format --check src tests examples
uv run ruff check src tests examples
uv run ty check
uv run python examples/demo.py
```

## 11. Relationship to the natural-English target

The strict core is the foundation, not the ceiling. The target specification
organizes future work around the needs of natural authors: readable recursive
sentences, paragraphs, references, dialogue, time, modality, relationships,
and natural rendering. Those capabilities must still pass the same semantic
bar: one valid interpretation, or an explicit invalid/ambiguous result.

The implementation may temporarily preserve a literary sentence as a typed
surface node while richer semantic nodes are being added. Such preservation is
useful for round-tripping authored prose, but it is not evidence that every
clause has already been understood. See
[`nce-implementation.md`](nce-implementation.md) for the current guarantees.
