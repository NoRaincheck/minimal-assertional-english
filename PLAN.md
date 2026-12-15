# Minimal Assertional English (MAE)

This document defines MAE and the implementation contract for its parser. MAE is a small, stateless subset of English for deterministic extraction of atomic assertions.

## 1. Goals

- **Stateless:** no pronouns or implicit references between sentences.
- **Explicit references:** reuse a proper noun such as `Fido` or `Server1` when an entity needs assertions in multiple sentences. Variables are not part of MAE.
- **Atomic:** no nested clauses or relative clauses.
- **Flat scope:** a sentence contains at most one quantifier.
- **Closed verbs:** verbs come from a predefined dictionary and use base forms.
- **English vocabulary:** lowercase nouns and attributes must be present in Open English WordNet 2025+.

## 2. Vocabulary

1. **Proper nouns:** start with an uppercase letter and may end in digits, such as `John`, `Fido`, and `Server1`. They represent explicit constants and are exempt from WordNet lookup.
1. **Variables:** not allowed. In particular, `X1`, `X2`, and `Entity42` are not MAE terms.
1. **Common nouns and attributes:** lowercase and present in Open English WordNet 2025+. Plural forms are allowed; WordNet morphology resolves them without imposing grammatical number agreement.
1. **Verbs:** base-form members of the closed dictionary, including `see`, `like`, `own`, `chase`, `know`, `feed`, `walk`, `bark`, `sleep`, and `wait`. Configured domain verbs must also be WordNet verbs.
1. **Quantifiers:** `a`, `an`, `some` (existential) and `every` (universal).
1. **Copulas:** `is` and `are` are accepted without number-agreement checks.

The parser uses only the `oewn:2025+` lexicon. Install the Python package and data with:

```sh
uv add wn
uv run python -m wn download oewn:2025+
```

Proper nouns and reserved grammar words are not looked up as lowercase vocabulary. Unknown lowercase words fail with an MAE lexicon error. If the WordNet data is not installed, parsing fails with an instruction to download it.

## 3. Grammar

Every sentence ends with a period and uses one of these forms:

1. **Transitive:** `[Subject] [base-form verb] [Object].`
1. **Intransitive:** `[Subject] [base-form verb].`
1. **Copula:** `[Subject] is/are [Attribute].`

Subjects and objects are proper nouns or quantified nouns. Copula attributes are lowercase WordNet words or quantified nouns. A quantified noun is one-shot; a later assertion about the same entity uses its proper name.

Valid examples:

- `John see a dog.`
- `Every man walk.`
- `Server1 is happy.`
- `John see Fido. Fido is a dog. Fido is happy.`
- `Every dogs are happy.`

Invalid examples:

- `John sees a dog.` (the verb is not in base form)
- `John see it.` (pronouns are not allowed)
- `John see X1.` (variables are not allowed)
- `Every man see some dog.` (the sentence has two quantifiers)
- `John see a dog. The dog is happy.` (a quantified noun cannot be referred to later)
- `John see glorb.` (the noun is not in Open English WordNet)

## 4. Flat scope

A sentence cannot have both a quantified subject and quantified object, including a quantified copula attribute. This avoids ambiguity between `forall-exists` and `exists-forall` readings. The parser raises `FlatScopeError` with the source quantifier words and suggests using a proper name across separate sentences:

```text
Every man see Fido. Fido is a dog.
```

The parser does not decide whether a proper name refers to the entity in an earlier sentence. The MAE producer supplies that explicit name; the parser keeps no cross-sentence entity state.

## 5. Parser and AST

The parser follows a compiler pipeline:

```text
MAE text -> Lark grammar -> AST -> WordNet checks -> flat-scope validation -> triples
```

The AST uses `Constant`, `QuantifiedNoun`, and `Triple` dataclasses. There is no `Variable` node. A quantified noun stores its semantic kind (`exists` or `forall`), lowercase noun, and original quantifier for error messages. Transitive, intransitive, and copula sentences emit one triple each.

The grammar accepts only base forms from the configured closed verb list. Unknown verb candidates raise an error such as `Invalid verb 'waits'. Must be base-form from: ...`. Lowercase nouns are checked as WordNet nouns, bare attributes are checked against the English WordNet, and proper names are treated as constants.

## 6. WordNet interface

The lexical validator uses `wn.Wordnet("oewn:2025+", lemmatizer=Morphy())`. This supports regular and irregular noun forms such as `dogs` and `men`. It checks terms locally against the downloaded lexicon and does not download data during parsing.

The MAE lexicon is closed independently of WordNet: WordNet membership does not authorize arbitrary verbs. A verb must both appear in the configured MAE verb list and exist as a WordNet verb. Domain-specific lists extend that configuration explicitly.

## 7. Emitters and queries

Emitters consume triples and produce graph records, Datalog facts, or canonical MAE. Canonical MAE preserves base-form verbs. Proper nouns emit as constants; quantified nouns retain existential or universal meaning. `KnowledgeBase` supports pattern queries and universal instantiation without anaphora or variable resolution.

## 8. LLM extraction

The extraction prompt follows these rules:

```text
1. Use only base-form verbs from the supplied closed dictionary.
2. Use lowercase vocabulary found in Open English WordNet 2025+.
3. Do not use pronouns or variables.
4. Give an entity a Proper Noun if it needs another assertion. Quantified nouns are one-shot.
5. Use no more than one quantifier in a sentence.
6. End every sentence with a period.
```

If parsing fails, the agentic retry loop returns the error to the model. Actionable errors identify unknown WordNet vocabulary, invalid verbs, pronouns, variables, and flat-scope violations.
