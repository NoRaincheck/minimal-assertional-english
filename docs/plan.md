# Plan: a unique-parse, ACE-inspired controlled English core

> This is the historical design and implementation roadmap for the strict
> grammar. The project’s user-facing language goal is documented in
> [`NATURAL_ENGLISH_SPEC.md`](../NATURAL_ENGLISH_SPEC.md); the current runtime
> boundary is documented in [`nce-implementation.md`](nce-implementation.md).

## Goal

Extend Natural Controlled English (NCE) into a *constrained Attempto Controlled
English (ACE)*: keep the prose-like sentence forms that make ACE useful
(quantifiers, negation, coordination, conditionals, complement and relative
clauses, modals, adverbs, imperatives, item lists) while guaranteeing that

1. parsing is a plain Lark CFG parse,
1. **every accepted text has exactly one parse tree** (no ambiguity, no semantic
   disambiguation pass), and
1. the parse tree maps directly to the assertion AST — the syntax *is* the
   meaning, so no DRS/conceptual-graph pass is needed.

Open-class vocabulary (nouns, modifiers, adverbs) is gated by Open English
WordNet `oewn:2025+`. WordNet POS tags may be used to decide which syntactic
category a word may occupy; they never introduce a second parse.

Research notes: [`docs/research/attempto-controlled-english.md`](research/attempto-controlled-english.md).

## Design decisions

### 1. Uniqueness over coverage

ACE deliberately tolerates several readings and uses a semantic/DRS pass to
choose one. We drop that freedom. Concretely, the grammar forbids the classic
ACE ambiguity hotspots:

- **No noun-phrase coordination.** `and`/`or` may only join whole clauses
  (`John walk and Fido bark.`) or predicates of one subject
  (`John walk and bark.`). The presence or absence of a subject after the
  connective decides the reading structurally.
- **No PP/attachment choice.** Only right-branching `of` genitives and a
  fixed `with` modifier slot are allowed, with the relative clause placed
  *before* them, so the head noun is always the last bare word.
- **Conditionals require `then`** and do not nest; no dangling `else` scope.
- **Mixed `and`/`or` in one coordination chain is rejected**: since there are
  no brackets, precedence would be a semantic decision.
- **No pronouns, variables, or definite article** (existing NCE rule): repeated
  proper nouns replace anaphora. `that`/`which`/`who` are reserved function
  words, not pronouns here.
- A sentence-initial imperative verb is normalised to lowercase using the
  closed verb lexicon, so `Grab 3 tokens.` cannot also be a proper-noun subject.

Uniqueness is enforced at runtime: the Lark Earley parser uses
`ambiguity="explicit"`, and a forest with more than one derivation raises
`AmbiguityError`. A public `count_parses()`/`assert_unambiguous()` API and a
corpus test make the guarantee observable.

### 2. Controlled grammar (Lark CFG)

```
start          ::= (sentence PUNCT)+
sentence       ::= conditional | declarative_coordination | imperative
conditional    ::= "if" declarative_coordination "then" declarative_coordination
declarative    ::= atomic_clause (CONJ atomic_clause)*
atomic_clause  ::= simple_clause | vp_coordination
vp_coordination::= subject predicate (CONJ predicate)+
predicate      ::= verb_chain | MODAL verb_chain | NOT verb_chain
                 | MODAL NOT verb_chain | COPULA copula_attribute
                 | COPULA NOT copula_attribute
verb_chain     ::= verb ADVERB? object? complement?
complement     ::= "that" declarative_coordination
relative_clause::= ("which" | "who" | "that") verb_chain
noun_phrase    ::= NUMBER? word+ relative_clause? of_phrase? with_phrase?
```

Kept from NCE: SVO/intransitive/copula declaratives, `a/an/some/every/no`,
proper nouns, bare items such as `1 cup of rice`, closed base-form verbs,
imperatives. Added relative to ACE: negation (`not`, `no`), `if … then`,
clause and predicate coordination, `that`-complements, restrictive relative
clauses, modals (`can/must/may/should`), post-verbal adverbs (`-ly`), `with`
modifiers, quantified `with` objects.

### 3. Lexicon and WordNet

- Reserved words (`is`, `are`, quantifiers, `of`, `with`, `and`, `or`, `not`,
  `if`, `then`, `that`, `which`, `who`, modals, particles) are CFG terminals and
  cannot be used as open-class words.
- Verbs remain a closed, domain-configurable list; every configured verb must be
  a base-form WordNet verb lemma.
- Common nouns, modifiers and adverbs must exist in WordNet; adverbs are
  additionally checked for POS `r`. Where a form has several POS entries, the
  syntactic slot decides its category — no new parse is created.
- Proper nouns stay WordNet-exempt.

### 4. Direct syntax → semantics

The transformer emits immutable nodes with no discourse state:

- `Triple(subject, predicate, object, negated, modal, adverb)` — one atomic
  assertion; quantifier/negation/modality are carried as fields.
- `Connective(op, parts)` — `and`/`or` over clauses; predicate coordination is
  lowered by distributing the shared subject into triples.
- `Conditional(antecedent, consequent)`.
- `NounPhrase` / `QuantifiedNoun` carry `relative` clauses; relative clauses use
  a `RelativeRef` subject that denotes the attaching noun phrase.
- `Item`, `Imperative` as before.

Emitters render these nodes directly (canonical NCE, SPO JSON, Datalog) and
`to_triples()` flattens compound nodes without inventing facts.

### 5. Work plan

| Phase | Work                                                                                                                 | Verification                                            |
| ----- | -------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| 0     | Research ACE primary sources                                                                                         | `docs/research/attempto-controlled-english.md`          |
| 1     | Rewrite `nce.lark` with the controlled CFG; keep verb injection                                                      | Lark builds; prototype corpus parses with one tree each |
| 2     | Add AST nodes and transformer rules for connectives, conditionals, negation, modals, adverbs, relatives, complements | unit tests on exact ASTs                                |
| 3     | Add `AmbiguityError`, explicit-forest parse check, `count_parses`/`assert_unambiguous`, capitalization normalization | ambiguity corpus test; rejection tests                  |
| 4     | Extend WordNet helpers with POS lookup and use them in validation                                                    | POS tests (adverb vs noun, unknown words)               |
| 5     | Update emitters, knowledge-base lowering, public API, README and spec                                                | round-trip and emitter tests                            |
| 6     | Full verification                                                                                                    | `pytest`, `ruff format/check`, `ty check`, demo, CLI    |

### 6. Non-goals (deferred)

- Wh-questions and yes/no questions (ACE has them; NCE is assertional).
- Passive voice, ditransitive/prepositional verbs, number agreement,
  superlatives/comparatives, discourse anaphora, nested conditionals.
- Bracketed mixed connectives (would need punctuation or parentheses).

These are documented as deliberate constraints, not parser bugs.
