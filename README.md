# Minimal Assertional English (MAE)

A deterministic, stateless parser for a tiny, atomic subset of English, implemented from `PLAN.md` with Lark. It turns unstructured or LLM-generated text into validated subject–predicate–object triples and emits graph records, Datalog facts, canonical MAE, or sound inferences.

## What it parses

- Recipe ingredients and steps (`examples/culinary.mae`)
- A D&D scenario and playthrough, with story inferences (`examples/dnd.mae`)
- LLM guardrails/instructions as assertional facts (`examples/guardrails.mae`)

## Install / run

```sh
uv sync
echo 'John sees a dog. Every man walks.' | uv run minimal-assertional-english --domain default
uv run python examples/demo.py
uv run pytest -q
```

CLI options: `--domain {default,culinary,dnd,guardrails,all}`, `--json` (default), `--datalog`, `--mae`, `--infer`.

## Library API

```python
from minimal_assertional_english import (
    DOMAIN_VERBS,
    KnowledgeBase,
    emitter,
    parse_mae,
    run_agentic_extraction,
)

triples = parse_mae("Every goblin guards Door1.", extra_verbs=DOMAIN_VERBS["dnd"])
records = emitter.emit_triples(triples)  # Neo4j / vector DB
facts = emitter.emit_datalog(triples)  # Prolog / symbolic solvers
kb = KnowledgeBase(triples)
kb.ask(predicate="guard")  # pattern query
kb.infer()  # universal instantiation
```

`run_agentic_extraction(user_input, llm)` implements the Phase 4 retry loop: the LLM is injected as a callable, invalid MAE is fed back as an error, and parsing stays deterministic. `SYSTEM_PROMPT` contains the extraction contract from the plan.

## Rejection policy (no context-sensitive features)

MAE deliberately does **not** implement agreement features, anaphora resolution, or quantifier-scope tracking in the CFG. Ambiguous constructions fail with a specific `ValueError` subclass instead of being silently mis-parsed:

| Input                       | Error                                    | Meaning                                   |
| --------------------------- | ---------------------------------------- | ----------------------------------------- |
| `John wait.`                | `AgreementError`                         | finite verb must be third-person singular |
| `Every dogs are happy.`     | `NumberError`                            | nouns are atomic singular terms           |
| `John are happy.`           | `AgreementError`                         | the only copula is `is`                   |
| `A man waits. He is happy.` | `AnaphoraError`                          | no pronouns; use `X1`                     |
| `Every man sees some dog.`  | `ScopeAmbiguityError` / `FlatScopeError` | quantifier order is undefined             |

`validate_lexicon()` does pre-parse rejection; finite-verb agreement is checked in the transformer; scope is checked at the transitive rule. All are actionable errors with line/column where applicable. `wait`/`waits` was added to the closed dictionary so the agreement examples above are genuine lexicon cases. `extract_mae()` feeds these failures back to the LLM during agentic retries.

## Resolved spec inconsistencies

The plan's prose and its own examples disagree in four places. The implementation follows the examples, which are the acceptance criteria:

1. **Verb inflection.** The spec says "base-form" but all examples use third-person present (`sees`, `walks`, `likes`). Only third-person finite forms are accepted; base forms are rejected as `AgreementError`. Predicates are normalized to base form in the AST. Other inflections (`walked`, `sleeping`) are syntax errors.
1. **Sentence-initial quantifiers.** `Every man walks.` capitalizes `every`; quantifiers accept an initial capital.
1. **Identifiers.** The spec promises `Entity42`; the plan's regex `[A-Z][0-9]+` only accepts `X1`. Identifiers accept letters followed by digits, with priority over proper nouns.
1. **Copula attributes.** The system prompt emits `Fido is a dog.`; the plan's grammar allows only bare attributes. Copulas accept bare lowercase words **and** quantified nouns. This does not create nested quantifiers because a type assertion is not an SVO object.

`common_noun` and `adjective` share one open lowercase lexical class in MAE: nothing in the syntax distinguishes them, so separate rules would only introduce an LALR reduce/reduce conflict.

## Verification

```sh
uv run pytest -q                 # 55 tests: spec examples, rejections, domains, emitters, inference, agent retry, threading
uv run ruff format --check src tests examples
uv run ruff check src tests examples
uv run ty check
uv run python examples/demo.py   # end-to-end output for all three domains
```

Evidence is in the test suite and `examples/demo.py`; parsing, rejection of ambiguous terms, emitters, inferences and retry behavior are all asserted there.
