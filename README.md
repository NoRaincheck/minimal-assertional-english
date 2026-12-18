# Natural Controlled English (NCE)

A deterministic, stateless parser for a small, atomic subset of English. It turns NCE into subject–predicate–object triples and can emit graph records, Datalog facts, canonical NCE, or sound inferences.

## Language rules

- Use only base-form verbs from the closed dictionary. For example, write `John wait.`, not `John waits.`
- Nouns can be singular or plural. There is no number-agreement check: `Every dogs are happy.` is valid.
- Do not use pronouns or variables. Use a proper noun such as `Fido` or `Server1` when the same named entity appears in another sentence.
- A quantified noun such as `a dog` is one-shot. It cannot be referred to later with `the dog`.
- A sentence can contain at most one quantifier. A quantified subject and object together are rejected as flat-scope ambiguous.
- Sentences use transitive, intransitive, or copula forms and end with a period. The copula accepts `is` and `are` without agreement checks.
- ACE-inspired controlled forms are supported with **one parse tree per accepted input** (no semantic disambiguation pass): clause/predicate coordination (`and`/`or`, but never mixed in one chain), `if ... then ...`, negation (`not`/`no`), modals (`can/must/may/should`), `-ly` adverbs, `that`-complements, and restrictive relative clauses (`which`/`who`/`that`). Ambiguous forms (e.g. mixed `and`/`or`) are rejected with `AmbiguityError`.

Examples:

```text
John wait.
Every dogs are happy.
John see Fido. Fido is a dog. Fido is happy.
```

## Install and run

```sh
uv sync
uv run python -m wn download oewn:2025+
echo 'John see a dog. Every man walk.' | uv run minimal-assertional-english --domain default
uv run python examples/demo.py
uv run pytest -q
```

CLI options: `--domain {default,culinary,dnd,guardrails,all}`, `--json` (default), `--datalog`, `--nce`, `--infer`.

## Library API

```python
from natural_controlled_english import (
    DOMAIN_VERBS,
    KnowledgeBase,
    emitter,
    parse_nce,
    run_agentic_extraction,
)

triples = parse_nce("Every goblin guard Door1.", extra_verbs=DOMAIN_VERBS["dnd"])
records = emitter.emit_triples(triples)  # Neo4j / vector DB
facts = emitter.emit_datalog(triples)  # Prolog / symbolic solvers
kb = KnowledgeBase(triples)
kb.ask(predicate="guard")  # pattern query
kb.infer()  # universal instantiation
```

`run_agentic_extraction(user_input, llm)` implements the Phase 4 retry loop: the LLM is injected as a callable, invalid NCE is fed back as an error, and parsing stays deterministic. `SYSTEM_PROMPT` contains the extraction contract from the plan.

## Rejection examples

| Input                               | Result             | Reason                                                                 |
| ----------------------------------- | ------------------ | ---------------------------------------------------------------------- |
| `John waits.`                       | `InvalidVerbError` | Verbs must be base-form members of the closed dictionary.              |
| `John see it.`                      | `AnaphoraError`    | Pronouns are not allowed; use a proper noun such as `Fido`.            |
| `John see X1.`                      | `VariableError`    | Variables are not allowed; use a proper noun such as `Fido`.           |
| `Every man see some dog.`           | `FlatScopeError`   | A sentence cannot contain both a quantified subject and object.        |
| `John see a dog. The dog is happy.` | `NCESyntaxError`   | A quantified noun is one-shot; `the dog` is not a valid reference.     |
| `John see a glorb.`                 | `InvalidWordError` | Common nouns and attributes must appear in Open English WordNet 2025+. |

Plural nouns and `are` are accepted without number checks. Proper nouns are exempt from WordNet lookup. Parsing requires the local `oewn:2025+` data; the setup command above downloads it once, and parsing never downloads data itself. `extract_nce()` feeds actionable verb, vocabulary, variable, pronoun, and flat-scope errors back to the LLM during agentic retries.

## Documentation

- [docs/README.md](docs/README.md) — documentation map and reading order.
- [NATURAL_ENGLISH_SPEC.md](NATURAL_ENGLISH_SPEC.md) — normative natural-English language target.
- [docs/nce-implementation.md](docs/nce-implementation.md) — current runtime boundary and implementation roadmap.
- [docs/spec.md](docs/spec.md) — strict assertion-oriented NCE core reference.

## Verification

```sh
uv run python -m wn download oewn:2025+
uv run pytest -q
uv run ruff format --check src tests examples
uv run ruff check src tests examples
uv run ty check
uv run python examples/demo.py
```

The test suite covers spec examples, rejections, domains, emitters, inference, agent retries, and parser thread-safety.
