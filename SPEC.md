# Controlled English Parser, Validator and Canonical Rewriter

## 1. Project objective

Evolve the existing `minimal_assertional_english` package into a general-purpose Controlled Natural Language (CNL) framework for English that supports deterministic syntactic and semantic interpretation, structured data extraction, text generation and canonical rewriting.

The framework must be domain-independent and capable of representing content including:

- Recipes and cookbooks.
- Tabletop role-playing games and procedural narratives.
- Instructions and tutorials.
- Technical documentation.
- Descriptions of entities, objects and environments.
- Rules, conditions and specifications.
- Quantities, measurements and compositions.
- Sequences of actions and events.

The system must not attempt to understand unrestricted natural English. It must define a formally supported subset of English that is sufficiently expressive to produce natural-looking, complex sentences.

Every accepted input must have exactly one distinct, valid semantic interpretation under the configured grammar, lexicon and semantic rules. This extends MAE's existing "one parse tree per accepted input" guarantee to a "one valid semantic interpretation per accepted input" guarantee.

## 2. Technology constraints

Use:

- Python 3.13 or later.
- Lark for context-free grammar parsing.
- Princeton WordNet for lexical and semantic information, accessed through the `wn` package (or an equivalent local WordNet reader).
- Python standard library for all remaining functionality aside from Lark and the WordNet reader.

Do not use:

- VerbNet.
- FrameNet.
- PropBank.
- spaCy.
- NLTK.
- Large language models in the core parser, validator, interpreter, or rewriter.
- External AI services.
- Statistical or probabilistic parsers.
- Embedding models.
- External ontology services.
- Paid APIs.
- Machine-learning-based disambiguation.

The core language system must operate entirely offline after installation of its dependencies and WordNet data. Existing optional agent-integration helpers (for example, LLM-assisted MAE extraction retries) may accept a caller-supplied LLM, but they must remain outside the deterministic parse/validate/rewrite path and must not influence accepted interpretations.

## 3. Fundamental principles

1. Use a single reusable core English grammar across all supported domains.
1. Separate syntax, lexical knowledge, semantic interpretation and text rendering.
1. Prefer explicit semantic relationships over implicit relationships.
1. Permit implicit relationships only when their interpretation is uniquely determined by formal rules.
1. Reject unresolved ambiguity rather than guessing.
1. Support recursive grammatical constructions.
1. Support arbitrarily complex sentences within configurable resource limits.
1. Allow domain-specific vocabulary and phrases through declarative extensions.
1. Preserve semantic information during parsing, rewriting and generation.
1. Never silently discard unsupported or unrecognised content.
1. Do not silently select the first or most frequent WordNet sense.
1. Do not require domain-specific Python implementations for ordinary vocabulary extensions.
1. Preserve MAE's deterministic, offline, no-guessing posture as the system grows in expressiveness.

## 4. System architecture

Implement the following processing pipeline:

```text
English input
    |
    v
Lexical normalisation
    |
    v
Lark CFG parser
    |
    v
Syntactic parse forest
    |
    v
WordNet and custom lexicon lookup
    |
    v
Semantic interpretation
    |
    v
Constraint validation
    |
    v
Canonical AST normalisation
    |
    v
Semantic AST deduplication
    |
    +-- Zero valid interpretations: error
    |
    +-- Multiple distinct interpretations: ambiguity error
    |
    +-- One valid interpretation: success
            |
            +-- Structured data
            +-- Canonical English
            +-- Explicit English
            +-- Natural controlled English
```

The parser, semantic validator and renderer must be independently usable.

## 5. Core grammar

Implement the core grammar using modular Lark grammar files.

The grammar must support the following grammatical constructs.

### 5.1 Noun phrases

Support:

- Singular and plural nouns.
- Countable and uncountable nouns.
- Proper nouns.
- Compound nouns.
- Multiword lexical expressions.
- Determiners.
- Articles.
- Adjectives.
- Quantifiers.
- Possessives.
- Coordinated noun phrases.
- Relative clauses.
- Participial modifiers.
- Prepositional modifiers.
- Nested noun phrases.

Examples:

```text
rice
raw rice
a merchant
three frightened merchants
a cup of beef broth
two cups of cooked brown rice
a group of experienced hunters
a merchant carrying a sword
a castle containing a chamber guarded by two dragons
```

### 5.2 Quantities and measurements

Support:

- Integers.
- Decimal numbers.
- Fractions.
- Mixed fractions.
- Unicode fractions.
- Written numbers.
- Ranges.
- Approximate quantities.
- Minimum and maximum quantities.
- Measurement units.
- Collective quantities.
- Multiplicative quantities.
- Percentages.
- Temperatures.

Examples:

```text
1 cup of rice
1/2 cup of lentils
1 1/2 cups of water
1½ cups of water
two tablespoons of olive oil
three to five minutes
at least four guards
approximately 200 grams of flour
no more than six players
two groups of three hunters
180 degrees Celsius
```

Represent numeric quantities exactly where possible using integers, Decimal or Fraction rather than binary floating-point values.

Measurement units and dimensional categories must be extensible through configuration.

### 5.3 Verb phrases

Support:

- Transitive verbs.
- Intransitive verbs.
- Copular constructions.
- Imperative verbs.
- Infinitives.
- Auxiliary verbs.
- Modal verbs.
- Negation.
- Active voice.
- Restricted passive voice.
- Coordinated actions.
- Present and past participles.
- Verb complements.

Examples:

```text
Add the rice.
The merchant carries a sword.
The heroes must investigate the castle.
The rice is tender.
The chamber is guarded by two hunters.
Wash and drain the rice.
The heroes attempt to escape.
```

Verb argument structures must be defined through grammatical productions and optional declarative lexical constraints, not through VerbNet.

### 5.4 Clauses and sentence structures

Support:

- Declarative sentences.
- Imperative sentences.
- Conditional sentences.
- Restricted interrogative sentences.
- Relative clauses.
- Subordinate clauses.
- Coordinated clauses.
- Temporal clauses.
- Purpose clauses.
- Causal clauses.
- Contrast clauses.
- Exception clauses.
- Alternative clauses.

Examples:

```text
If the rice is tender, drain the water.

After adding the broth, cover the pot.

The heroes enter a castle that contains a hidden chamber.

The heroes investigate a missing person, but they must also deal with professional hunters.

If the door is locked, then use a key; otherwise, open the door.
```

### 5.5 Recursion

Grammatical structures must support recursion.

For example:

```text
a castle
a castle containing a chamber
a castle containing a chamber guarded by a hunter
a castle containing a chamber guarded by a hunter carrying a sword
```

Do not impose arbitrary grammatical nesting limits. Operational depth and complexity limits may be configured to prevent excessive resource consumption.

### 5.6 Fragments

Support standalone grammatical fragments as valid inputs.

Examples:

```text
1 cup of raw rice
a disturbing warning
a mysterious building near a forest
professional hunters carrying silver weapons
```

The caller must be able to specify the expected root grammatical category, such as:

- Document.
- Sentence.
- Clause.
- Noun phrase.
- Verb phrase.
- Quantity.
- Entity list.
- Action list.

## 6. Semantic intermediate representation

Implement a universal, domain-independent Abstract Syntax Tree.

Use typed Python dataclasses or equivalent standard-library structures.

The AST must support at least:

```text
Document
Sentence
Entity
Quantity
Measurement
Attribute
Action
Relationship
Condition
Negation
Conjunction
Disjunction
Sequence
Alternative
Reference
Comparison
Constraint
```

Domain-specific concepts must be represented using these general structures rather than hardcoded recipe-specific or TTRPG-specific AST classes.

For example:

```json
{
  "type": "entity",
  "noun": "rice",
  "attributes": ["raw"],
  "quantity": {
    "value": "1",
    "unit": "cup"
  }
}
```

An action:

```json
{
  "type": "action",
  "verb": "cut",
  "object": {
    "type": "entity",
    "noun": "chicken"
  },
  "relationships": [
    {
      "type": "instrument",
      "target": {
        "type": "entity",
        "noun": "knife"
      }
    }
  ]
}
```

The AST must preserve:

- Quantities.
- Units.
- Attributes.
- Negation.
- Modality.
- Tense where semantically relevant.
- Relationship direction.
- Relationship attachment.
- Operator scope.
- Coordination.
- Conditions.
- Temporal ordering.
- References between entities.
- Semantically relevant lexical senses.

Source text and character offsets should be retained as optional metadata but excluded from semantic equality comparisons.

## 7. WordNet integration

Use Open English WordNet (`oewn:2025+`) as the default lexical and semantic knowledge source, accessed through the `wn` package.

WordNet integration must support:

- Lemma lookup.
- Part-of-speech lookup.
- Synset lookup.
- Hypernym traversal.
- Hyponym traversal.
- Instance hypernyms.
- Synonyms.
- Meronyms and holonyms where applicable.
- Morphological normalisation.
- Multiword expressions.
- Lexical sense enumeration.

Provide an API similar to:

```python
lookup(word, pos=None)
get_senses(word, pos=None)
get_hypernyms(sense)
get_hyponyms(sense)
is_a(sense, category)
get_synonyms(sense)
lemmatize(word, pos=None)
```

WordNet lookups must be cached.

The runtime must not download WordNet data automatically. Setup commands may download `oewn:2025+` explicitly (for example, `uv run python -m wn download oewn:2025+`).

WordNet must not be treated as a complete source of grammatical valency, world knowledge or semantic relationships.

Do not infer a semantic relationship merely because two words are related in WordNet.

### 7.1 Lexical ambiguity

When a word has multiple senses:

1. Enumerate applicable senses.
1. Filter by grammatical part of speech.
1. Filter by explicitly configured semantic constraints.
1. Filter by applicable relationship constraints.
1. Filter by applicable extension definitions.
1. Retain all remaining semantically distinct interpretations.

Do not use WordNet sense frequency as a tie-breaker.

If multiple senses remain but are equivalent under an explicitly defined semantic projection, they may be collapsed into one interpretation.

Otherwise, raise an ambiguity error.

## 8. Explicit semantic relationships

Define a registry of semantic relationships and their permitted English surface forms.

The initial registry should include:

| Relationship  | Preferred explicit construction |
| ------------- | ------------------------------- |
| Instrument    | using                           |
| Possession    | carrying                        |
| Ownership     | owned by                        |
| Contents      | containing                      |
| Composition   | consisting of                   |
| Combination   | combined with                   |
| Accompaniment | accompanied by                  |
| Material      | made of                         |
| Origin        | originating from                |
| Source        | obtained from                   |
| Destination   | travelling to                   |
| Location      | located at                      |
| Containment   | located within                  |
| Protection    | guarded by                      |
| Cause         | because of                      |
| Purpose       | in order to                     |
| Duration      | for a duration of               |
| Termination   | until                           |
| Precedence    | before                          |
| Succession    | after                           |
| Sequence      | followed by                     |
| Exclusion     | excluding                       |
| Exception     | except                          |
| Comparison    | greater than / less than        |
| Alternative   | either ... or                   |
| Conjunction   | both ... and                    |

These are initial relationship definitions, not an exhaustive ontology.

Each relationship must define:

- Unique identifier.
- Permitted source types.
- Permitted target types.
- Direction.
- Grammatical attachment rules.
- Explicit surface forms.
- Optional implicit surface forms.
- Canonical rendering rules.
- Optional inverse relationship.
- Optional cardinality constraints.
- Optional lexical or grammatical restrictions.

Explicit constructions must have formally defined meanings within the language.

For example:

```text
Cut the chicken using a knife.
```

Must represent an instrument relationship attached to the cutting action.

```text
The merchant carrying a sword enters the castle.
```

Must represent a possession relationship attached to the merchant.

Explicit relationship markers must not automatically be assumed to resolve every possible attachment or scope ambiguity. Their grammatical productions must also enforce attachment boundaries.

## 9. Implicit semantic relationships

Support common implicit English constructions, including:

```text
with
of
in
on
at
by
for
from
to
through
under
over
```

An implicit construction may map to multiple semantic relationships.

For example, `with` may represent:

```text
instrument
possession
accompaniment
combination
contents
material
manner
```

For every implicit construction:

1. Enumerate all registered relationship candidates.
1. Enumerate applicable syntactic attachment points.
1. Apply grammatical restrictions.
1. Apply WordNet-based semantic type constraints.
1. Apply declarative extension constraints.
1. Eliminate invalid candidates.
1. Canonicalise and deduplicate the resulting ASTs.
1. Accept only if exactly one distinct semantic AST remains.

Do not choose an interpretation based on plausibility, frequency or an undocumented heuristic.

### 9.1 Example relationship definition

Use declarative definitions similar to:

```json
{
  "id": "instrument",
  "source_types": ["action"],
  "target_types": ["instrumentality.n.03"],
  "explicit_forms": [
    "using",
    "by means of"
  ],
  "implicit_forms": [
    "with"
  ],
  "attachment": "action",
  "canonical_form": "using {target}"
}
```

The exact configuration schema may differ, provided it supports the required functionality.

WordNet identifiers must be validated against the installed WordNet version.

### 9.2 Semantic restrictions

The framework may use general semantic restrictions such as:

```text
A duration relationship requires a temporal quantity.

A contents relationship requires a source capable of containing something.

An instrument relationship requires an action and a compatible instrument.

A location relationship requires a compatible spatial target.

An accompaniment relationship requires compatible participants.
```

These restrictions must be configurable and must not be presented as exhaustive facts supplied by WordNet.

Where WordNet and the configured constraints are insufficient to establish a unique interpretation, reject the input.

## 10. Explicit relationship rewriting

Implement a semantic-preserving rewriting system that converts implicit relationships into their explicit equivalents.

Expose an API similar to:

```python
rewrite(text, mode="explicit", extensions=None)
```

The rewriting process must:

1. Parse the original text.
1. Enumerate all supported interpretations.
1. Resolve interpretations using formal constraints.
1. Reject unresolved ambiguity.
1. Construct the unique canonical AST.
1. Render the AST using explicit relationship constructions.
1. Parse the rewritten output.
1. Verify that its semantic AST equals the original AST.
1. Return the rewritten text only if verification succeeds.

Rewriting must operate on the AST, not through regular-expression substitution or string replacement.

### 10.1 Example transformations

The following transformations are permitted only when the original relationship has been uniquely resolved:

```text
Cut the chicken with a knife.
    =>
Cut the chicken using a knife.
```

```text
Mix the rice with the lentils.
    =>
Mix the rice together with the lentils.
```

```text
A merchant with a sword.
    =>
A merchant carrying a sword.
```

```text
A chest with three gold coins.
    =>
A chest containing three gold coins.
```

```text
The heroes travel with two hunters.
    =>
The heroes travel accompanied by two hunters.
```

```text
Cook the rice for 20 minutes.
    =>
Cook the rice for a duration of 20 minutes.
```

```text
A castle in a forest.
    =>
A castle located within a forest.
```

These examples are illustrative. Their acceptance depends on the configured relationship constraints.

### 10.2 Ambiguous input

If the original input is ambiguous, do not automatically rewrite it into a single interpretation.

For example:

```text
The heroes encounter a merchant with a sword.
```

The system may produce an error containing candidate rewrites:

```text
Interpretation 1:
The heroes encounter a merchant carrying a sword.

Interpretation 2:
The heroes encounter a merchant using a sword.
```

Candidate rewrites must correspond to the actual competing ASTs and must themselves be validated. If a proposed rewrite remains ambiguous, use stronger grammatical boundaries or report that no unambiguous rendering is available.

The caller may explicitly select an interpretation and request its canonical rendering.

### 10.3 Missing explicit equivalents

If a valid relationship has no registered explicit equivalent:

- Preserve it in ordinary canonical mode.
- Raise an explicit-rendering error in strict explicit mode.
- Never invent an unregistered relationship phrase.

## 11. Rendering modes

Implement at least three rendering modes.

### Natural mode

Produce readable controlled English using implicit constructions where their interpretation remains unique.

### Explicit mode

Prefer explicit relationship markers and clear grammatical attachment.

### Canonical mode

Produce a deterministic representation using standardised:

- Relationship markers.
- Numeric formatting.
- Whitespace.
- Punctuation.
- Grammatical boundaries.
- Lexical forms.
- Coordination.
- Operator precedence.

Canonical mode must not unnecessarily reorder semantically ordered actions or entities.

All rendering modes must preserve the input AST.

Natural mode must not sacrifice semantic correctness for stylistic fluency.

## 12. Ambiguity handling

The system must detect and report:

- Lexical ambiguity.
- Part-of-speech ambiguity.
- Compound noun segmentation ambiguity.
- Syntactic ambiguity.
- Modifier attachment ambiguity.
- Relationship ambiguity.
- Coordination ambiguity.
- Quantifier scope ambiguity.
- Negation scope ambiguity.
- Pronoun and reference ambiguity.
- Measurement unit ambiguity.
- Extension conflicts.

Use Lark Earley parsing with ambiguity preservation.

For example:

```python
Lark(grammar, parser="earley", ambiguity="explicit")
```

For complex inputs, support packed parse forests where practical.

Do not immediately reject every ambiguous syntactic parse.

Multiple syntactic parse trees may represent the same semantic meaning. Reject only when multiple distinct valid canonical semantic ASTs remain.

The acceptance criterion is:

```python
len(unique_valid_semantic_asts) == 1
```

Zero valid ASTs must produce an appropriate validation error.

Multiple valid ASTs must produce an ambiguity error.

If processing limits prevent complete interpretation enumeration, return a resource-limit error rather than accepting an incompletely evaluated interpretation.

## 13. Extension system

Provide a declarative extension mechanism using JSON or TOML.

Extensions must support:

- Custom nouns.
- Custom verbs.
- Custom adjectives.
- Custom adverbs.
- Proper names.
- Compound nouns.
- Idiomatic phrases.
- Fixed expressions.
- Multiword lexical entries.
- Measurement units.
- Semantic categories.
- Semantic relationships.
- Explicit relationship markers.
- Implicit relationship markers.
- Lexical sense mappings.
- Grammatical productions.
- Semantic constraints.
- Canonical rendering templates.
- Synonyms.
- Irregular inflections.

Extensions must be loadable without modifying the core grammar source files.

### 13.1 Custom vocabulary

Example:

```json
{
  "lexicon": [
    {
      "lemma": "air fryer",
      "pos": "noun",
      "plural": "air fryers",
      "semantic_types": ["cooking_appliance"],
      "hypernyms": ["appliance.n.02"]
    },
    {
      "lemma": "mithril",
      "pos": "noun",
      "countability": "mass",
      "semantic_types": ["fictional_metal"],
      "hypernyms": ["metal.n.01"]
    }
  ]
}
```

Custom semantic categories must be capable of extending WordNet categories without modifying WordNet itself.

### 13.2 Custom phrases

Support both fixed and parameterised phrases.

Fixed phrases:

```text
extra virgin olive oil
cast iron skillet
professional hunters
call for help
armor class
```

Parameterised phrases:

```text
a pinch of {ingredient}
a group of {entity}
a cry for {assistance}
a weapon made of {material}
```

Each parameterised phrase must declare:

- Its grammatical category.
- Typed parameter slots.
- Semantic representation.
- Permitted inflections.
- Canonical rendering.
- Applicable constraints.

For example:

```json
{
  "id": "pinch_quantity",
  "pattern": "a pinch of {ingredient}",
  "category": "noun_phrase",
  "slots": {
    "ingredient": {
      "category": "noun_phrase",
      "semantic_types": ["food.n.01"]
    }
  },
  "semantics": {
    "type": "measurement",
    "value": "1",
    "unit": "pinch",
    "target": "$ingredient"
  },
  "canonical_form": "1 pinch of {ingredient}"
}
```

Phrase templates must compile into validated grammar productions or equivalent formally defined lexical structures.

Do not implement unrestricted wildcard matching.

### 13.3 Extension precedence

Define deterministic extension precedence.

Recommended behaviour:

1. Explicitly configured lexical overrides.
1. Registered custom lexical entries.
1. WordNet lexical entries.

A custom entry must not silently override an unrelated existing sense unless explicitly configured to do so.

Conflicting extension definitions must raise an extension conflict error.

Overlapping multiword expressions must preserve competing interpretations unless a formally declared precedence rule resolves them.

### 13.4 Extension isolation

Support independently loadable extension packages.

Example:

```text
core
cooking
fantasy
technical
scientific
```

Multiple extension packages may be active simultaneously.

The cooking and fantasy extensions must not require different parser implementations.

## 14. Coordination and operator scope

Define formal rules for:

```text
and
or
either ... or
both ... and
not
except
unless
if ... then
before
after
while
until
```

Do not silently assume that ordinary English conjunctions have a particular attachment or scope.

For example:

```text
Add rice and lentils with butter.
```

Potential interpretations include:

- Butter accompanies the entire combination.
- Butter accompanies only the lentils.
- Butter modifies the addition action.

If more than one interpretation is valid, raise an ambiguity error.

Support explicit grammatical boundaries, including parentheses and other documented controlled constructions, to resolve scope.

Examples:

```text
Add both rice and lentils using butter.

Add rice and lentils combined with butter.

Add (rice and lentils) combined with butter.
```

Each construction must be accepted only when its formal attachment and scope are unique.

## 15. Reference resolution

Support explicit references to previously introduced entities.

Examples:

```text
Add the rice to a bowl.
Cover the bowl.
```

```text
The heroes encounter a merchant.
The merchant carries a sword.
```

Pronouns may be supported when exactly one compatible antecedent exists.

If multiple compatible antecedents exist, raise a reference ambiguity error.

Do not implement probabilistic coreference resolution.

Document-level references must be resolved using explicit identifiers, grammatical agreement and configured semantic constraints.

## 16. Public Python API

Provide a clean public API similar to:

```python
from minimal_assertional_english import ControlledEnglish

language = ControlledEnglish(extensions=["cooking", "fantasy"])

ast = language.parse(text)
result = language.validate(text)
report = language.analyze(text)
candidates = language.interpretations(text)

explicit = language.rewrite(text, mode="explicit")

rendered = language.render(ast, mode="canonical")

canonical = language.canonicalize(text)

language.register_extension(extension)
entry = language.lookup("rice")
```

### Required behaviour

`parse()` returns a unique validated semantic AST or raises an error.

`validate()` returns a structured validation result and must not raise for invalid input unless the caller requests an exception-raising mode.

`analyze()` returns lexical, syntactic and semantic diagnostics.

`interpretations()` returns distinct valid semantic interpretations, subject to configured resource limits.

`rewrite()` parses and renders semantically equivalent English.

`render()` generates English from an AST.

`canonicalize()` produces deterministic canonical English.

`register_extension()` validates and registers an extension.

`lookup()` exposes lexical and semantic information.

## 17. Error reporting

Implement structured exception types. Existing MAE errors should be retained where compatible and mapped into this hierarchy:

```text
ControlledEnglishError (base; compatible with existing MAEError/ValueError contract)
  LexicalError
    UnknownWordError        (existing InvalidWordError)
    UnknownPhraseError
  SyntaxError               (existing MAESyntaxError)
  SemanticError
    InvalidQuantityError
    InvalidUnitError
  AmbiguityError            (existing AmbiguityError)
    LexicalAmbiguityError
    RelationshipAmbiguityError
    AttachmentAmbiguityError
    ReferenceAmbiguityError
    ScopeAmbiguityError     (existing FlatScopeError/ScopeAmbiguityError)
  ValidationError
    AnaphoraError           (existing)
    InvalidVerbError        (existing)
    VariableError           (existing)
  ExtensionError
    ExtensionConflictError
  ExplicitRenderingError
  RoundTripError
  ResourceLimitError
  WordNetUnavailableError   (existing)
```

Errors should include, where applicable:

- Original input.
- Character offsets.
- Problematic expression.
- Error category.
- Human-readable explanation.
- Candidate interpretations.
- Candidate explicit rewrites.
- Expected grammatical categories.
- Failed semantic constraints.

Example:

```json
{
  "error": "RelationshipAmbiguityError",
  "text": "a merchant with a sword",
  "expression": "with a sword",
  "candidates": [
    {
      "relationship": "possession",
      "rewrite": "a merchant carrying a sword"
    },
    {
      "relationship": "ownership",
      "rewrite": "a merchant owning a sword"
    }
  ]
}
```

Candidate suggestions must not be presented as verified unless they successfully parse to the corresponding candidate AST.

## 18. Required use cases

### 18.1 Recipe fragment

Input:

```text
1 cup of raw rice with 1/2 cup of lentils and a cup of beef broth
```

The system must support representation of:

- Rice.
- Raw attribute.
- One cup.
- Lentils.
- Half a cup.
- Beef broth.
- One cup.
- Coordination.
- The relationship between the ingredients.

If `with` is uniquely defined as a combination relationship in the applicable grammatical and semantic context, the explicit rewrite may be:

```text
1 cup of raw rice combined with both 1/2 cup of lentils and 1 cup of beef broth
```

If multiple relationship interpretations remain, return an ambiguity error with valid explicit alternatives.

### 18.2 Recipe instructions

```text
Combine 1 cup of raw rice with 1/2 cup of lentils and 1 cup of beef broth.

After adding the broth, cover the pot.

Simmer the mixture for 20 minutes.

If the rice is not tender, add 1/2 cup of water.
```

### 18.3 TTRPG narrative

```text
The heroes respond to a disturbing warning, which leads them to a mysterious building, but they must also deal with professional hunters.
```

### 18.4 Complex recursive narrative

```text
The heroes investigate a castle containing a hidden chamber guarded by two hunters carrying silver swords.
```

### 18.5 Cross-domain grammatical equivalence

The same grammatical structures must support:

```text
A bowl containing two cups of rice.

A chest containing three gold coins.

Cut the chicken using a knife.

Cut the rope using a sword.

Cook the rice for a duration of 20 minutes.

Guard the castle for a duration of three hours.
```

These examples must not require separate domain-specific grammars.

## 19. Project structure

Target structure (within the existing `src/` package layout):

```text
src/minimal_assertional_english/
    __init__.py
    api.py                  # ControlledEnglish facade
    parser.py
    lexer.py                # optional; Lark lexer/tokens may live in grammar
    interpreter.py
    validator.py
    resolver.py
    canonicalizer.py
    renderer.py
    rewriter.py
    errors.py
    config.py

    grammar/
        core.lark           # may evolve from existing mae.lark
        lexical.lark
        quantities.lark
        noun_phrases.lark
        verb_phrases.lark
        clauses.lark
        relationships.lark
        coordination.lark
        documents.lark

    ast/
        nodes.py
        normalization.py
        serialization.py
        equality.py

    lexicon/
        wordnet.py          # may evolve from existing lexical.py
        custom.py
        morphology.py
        lookup.py

    semantics/
        relationships.py
        constraints.py
        categories.py
        references.py
        ambiguity.py

    extensions/
        loader.py
        schema.py
        compiler.py
        registry.py

        builtin/
            core.json
            cooking.json
            fantasy.json

tests/
    test_grammar.py
    test_wordnet.py
    test_quantities.py
    test_relationships.py
    test_ambiguity.py
    test_extensions.py
    test_rewriting.py
    test_roundtrip.py
    test_recipes.py
    test_fantasy.py
    test_cross_domain.py
    test_resource_limits.py

examples/
    recipes.py
    adventures.py
    custom_extensions.py

pyproject.toml
README.md
SPEC.md
```

The implementation may adjust the internal module structure where justified, but it should preserve the existing package name, public import path, and CLI entry point unless a deliberate migration is documented. Existing modules such as `agent.py`, `emitters.py`, `query.py`, `lexicon.py`, and `mae.lark` may be retained, adapted, or superseded as part of the migration.

## 20. Formal correctness requirements

### 20.1 Unique interpretation

Every accepted input must have exactly one distinct valid semantic interpretation under the configured language.

```python
assert len(language.interpretations(text)) == 1
```

### 20.2 Round-trip correctness

Every renderable valid AST must survive rendering and reparsing.

```python
assert language.parse(language.render(ast)) == ast
```

### 20.3 Semantic-preserving rewriting

```python
rewritten = language.rewrite(text, mode="explicit")

assert language.parse(rewritten) == language.parse(text)
```

### 20.4 Canonicalisation idempotence

```python
canonical = language.canonicalize(text)

assert language.canonicalize(canonical) == canonical
```

### 20.5 Explicit rewriting idempotence

```python
explicit = language.rewrite(text, mode="explicit")

assert language.rewrite(explicit, mode="explicit") == explicit
```

### 20.6 Ambiguity rejection

Inputs with multiple distinct valid semantic ASTs must never silently produce one AST.

### 20.7 Extension compatibility

Adding an unrelated extension must not alter the interpretation of existing valid input.

If an extension introduces a genuinely competing interpretation, the system must report ambiguity or an explicitly configured conflict.

### 20.8 Determinism

Given identical:

- Input.
- Grammar version.
- WordNet version.
- Extension configuration.
- Semantic rules.

The system must produce identical results across repeated executions.

## 21. Performance and operational safeguards

Implement:

- Cached WordNet lookups.
- Cached semantic category traversal.
- Cached compiled grammars.
- Configurable maximum input length.
- Configurable maximum parse complexity.
- Configurable maximum interpretation count.
- Configurable recursion safeguards.
- Early elimination of invalid interpretations.
- Incremental semantic AST deduplication where practical.
- Packed parse forest processing where appropriate.

Never silently truncate interpretations and accept the first remaining result.

If complete validation cannot be performed within the configured limits, raise a resource-limit error.

## 22. Testing requirements

Use `pytest` (the existing project test harness) or another standard-library-based test harness.

Include positive and negative tests for:

- Simple grammatical constructions.
- Long and recursively nested sentences.
- WordNet sense filtering.
- Unknown words.
- Custom lexical entries.
- Custom phrases.
- Multiword expressions.
- Quantity parsing.
- Measurement units.
- Relationship attachment.
- Coordination and scope.
- Lexical ambiguity.
- Syntactic ambiguity.
- Semantic ambiguity.
- Cross-sentence references.
- Extension conflicts.
- Explicit rewriting.
- Canonical rendering.
- Round-trip correctness.
- Resource-limit handling.
- Cross-domain grammar reuse.

Include deterministic generative tests that construct valid ASTs, render them, parse them and verify semantic equality.

Do not consider an implementation complete merely because the supplied example sentences parse successfully.

## 23. Implementation milestones

### Milestone 1: Core grammar and AST

Implement noun phrases, quantities, basic actions, attributes, coordination and semantic AST construction.

### Milestone 2: WordNet integration

Implement lexical lookup, sense enumeration, morphological normalisation, semantic categories and custom lexical overrides.

### Milestone 3: Relationships and ambiguity

Implement explicit relationships, implicit relationship candidates, attachment analysis, semantic constraints and ambiguity rejection.

### Milestone 4: Canonical rendering and rewriting

Implement natural, explicit and canonical renderers with mandatory round-trip verification.

### Milestone 5: Extensions

Implement declarative vocabulary, phrases, grammar additions, semantic categories, relationship definitions and conflict detection.

### Milestone 6: Complex language

Implement recursion, subordinate clauses, relative clauses, conditions, temporal relationships, references and document parsing.

### Milestone 7: Quality assurance

Implement comprehensive tests, documentation, performance safeguards and cross-domain demonstrations.

## 24. Deliverables

Deliver:

1. A complete installable Python package.
1. Modular Lark grammar files.
1. WordNet integration.
1. Universal semantic AST implementation.
1. Declarative extension schema and loader.
1. Explicit and implicit relationship registry.
1. Strict ambiguity detection.
1. Semantic-preserving rewriting.
1. Canonical English generation.
1. Structured diagnostic errors.
1. Example cooking and fantasy extensions.
1. Comprehensive automated tests.
1. API documentation.
1. A formal description of the supported English subset.
1. A documented procedure for adding custom vocabulary, phrases and relationships.
1. A command-line interface for parsing, validation, analysis and rewriting.

### 24.1 Backward compatibility and migration

- Preserve existing MAE-compatible parsing behavior for inputs currently accepted by the package where they remain unambiguous under the expanded language.
- Existing command-line workflows should continue to work, with new subcommands/flags added for validation, analysis, and rewriting.
- The `minimal-assertional-english` package name and console script may remain for compatibility during the migration, even if the internal API adds a `ControlledEnglish` facade.

## 25. Definition of done

The implementation is complete when it can parse and generate natural-looking controlled English across multiple unrelated domains using the same core grammar, reject unresolved ambiguities, support declarative extensions and rewrite uniquely interpreted implicit relationships into explicit equivalents without changing their semantic meaning.

The implementation must not claim to understand unrestricted English.

Its correctness guarantees apply only to the formally defined language, registered lexical knowledge, semantic constraints and supported interpretations.

When meaning cannot be established uniquely, the system must fail explicitly rather than guess.
