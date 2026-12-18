# Natural Controlled English (NCE)

## Formal Language, Parser, Semantic Interpreter and Rewriter Specification

Version: 1.0

## Implementation status

This document is the language target. The repository currently implements the
NCE-compatible assertion grammar plus a discourse-preserving literary NCE
front end. The latter accepts the complete Chapter 1 fixture, retains each
paragraph as a typed `narrative_sentence`, records recoverable dialogue/source/
reference metadata, and renders the authored prose losslessly.

The literary front end is intentionally not presented as full semantic
coverage. It does not yet claim compositional ASTs for every subordinate
clause, complete pronoun resolution, tense/aspect inference, or dedicated
speech-act and degree-result nodes. Those are implementation milestones, not
guarantees that the current runtime silently provides.

The executable status and remaining work are tracked in
[`docs/nce-implementation.md`](docs/nce-implementation.md). New language
features must add a public-interface test and update that status table.

## 1. Objective

Implement a formally defined subset of English called Natural Controlled English (NCE).

NCE must be sufficiently expressive to represent complex natural-language content across unrelated domains, including:

- Literary fiction and narrative prose.
- Historical and philosophical writing.
- Tabletop role-playing games.
- Procedural narrative generation.
- Recipes and cookbooks.
- Instructions and tutorials.
- Technical documentation.
- Descriptions of entities, environments and relationships.
- Rules, constraints and conditional logic.
- Dialogue, beliefs, opinions and subjective experiences.

NCE must prioritise natural, readable English rather than programming-language syntax.

The language must support long, recursively structured sentences, paragraphs and documents without requiring authors to use artificial identifiers, mandatory parentheses, indentation-based scope or formal logical notation in ordinary prose.

Every accepted input must have exactly one distinct valid semantic interpretation under the configured grammar, lexical knowledge and semantic constraints.

Where an interpretation cannot be established uniquely, the system must raise an error rather than guess.

## 2. Technology constraints

The implementation must use:

- Python 3.11 or later.
- Lark for context-free grammar parsing.
- Princeton WordNet as the sole external linguistic knowledge resource.
- NLTK exclusively as a WordNet access mechanism, if required.
- Python standard library for all other functionality.

Do not use:

- VerbNet.
- FrameNet.
- PropBank.
- spaCy.
- Statistical NLP parsers.
- Machine learning.
- Large language models.
- Embedding models.
- External ontology services.
- External linguistic APIs.

The complete runtime must operate offline.

Custom declarative lexical knowledge, grammatical rules and semantic constraints are permitted and required where WordNet is insufficient.

## 3. Design philosophy

### 3.1 Natural English first

Prefer constructions that an ordinary English-speaking author would recognise and use.

Preferred:

```text
The merchant believed that the heroes had already entered the castle.
```

Not preferred:

```text
BELIEF(merchant, PAST_PERFECT(ENTER(heroes, castle)))
```

Preferred:

```text
The families believed this proposition so firmly that they regarded the man as the rightful property of one of their daughters.
```

Not preferred:

```text
DEFINE P1.
DEFINE GROUP F.
ASSERT BELIEF(F, P1).
```

Formal identifiers and explicit scope delimiters may be supported as optional fallback mechanisms, but must not be mandatory for ordinary authoring.

### 3.2 Semantic expressiveness over surface coverage

The language does not need to accept every possible grammatical construction in unrestricted English.

It must instead provide natural-looking constructions capable of representing a broad range of meanings.

For example, it need not initially support:

```text
Never had Elizabeth been so astonished.
```

Provided it can represent the meaning through:

```text
Elizabeth had never previously been so astonished.
```

### 3.3 Strict ambiguity rejection

Natural-looking English must not imply permissive or probabilistic interpretation.

The system must reject unresolved:

- Lexical ambiguity.
- Syntactic ambiguity.
- Semantic ambiguity.
- Relationship ambiguity.
- Modifier attachment ambiguity.
- Reference ambiguity.
- Quantifier ambiguity.
- Logical scope ambiguity.
- Temporal ambiguity.

Ambiguity is an error condition, not an invitation to select the most probable meaning.

### 3.4 Explicit relationships where useful

Prefer explicit relationships when they improve clarity without unnecessarily degrading natural prose.

Examples:

```text
using
carrying
containing
accompanied by
combined with
consisting of
made of
located within
originating from
in order to
because of
```

Implicit relationships remain permissible when uniquely resolvable.

## 4. Formal acceptance criteria

For an input text T, define:

```text
I(T) = all distinct valid semantic interpretations of T
```

The parser must behave as follows:

```text
|I(T)| = 0     Invalid or unsupported input
|I(T)| = 1     Accept input
|I(T)| > 1     Ambiguity error
```

Distinct syntactic derivations that produce equivalent semantic ASTs must not constitute ambiguity.

The implementation must distinguish:

1. Multiple syntactic derivations.
1. Multiple lexical senses.
1. Multiple semantic interpretations.

Only semantically meaningful differences should cause ambiguity errors.

Equivalence must be determined by documented AST normalisation and explicitly registered sense equivalences.

The implementation must not silently collapse genuinely different meanings.

If resource limits prevent complete enumeration of interpretations, the system must return a resource-limit error.

## 5. Processing architecture

```text
Natural Controlled English
           |
           v
Lexical normalisation
           |
           v
Lark context-free grammar
           |
           v
Syntactic parse forest
           |
           v
WordNet sense enumeration
           |
           v
Custom lexical extensions
           |
           v
Semantic interpretation
           |
           v
Document-level reference resolution
           |
           v
Semantic constraint validation
           |
           v
AST normalisation and deduplication
           |
           +-- No valid interpretation: error
           |
           +-- Multiple interpretations: ambiguity error
           |
           +-- Unique interpretation: semantic AST
                         |
                         +-- Natural English renderer
                         +-- Explicit relationship rewriter
                         +-- Structured data serializer
                         +-- Semantic analysis
```

All stages must be independently testable.

## 6. Language coverage

### 6.1 Lexical categories

Support:

- Nouns.
- Proper nouns.
- Pronouns.
- Verbs.
- Adjectives.
- Adverbs.
- Determiners.
- Articles.
- Quantifiers.
- Prepositions.
- Conjunctions.
- Auxiliary verbs.
- Modal verbs.
- Participles.
- Infinitives.
- Gerunds.
- Multiword lexical expressions.
- Discourse markers.

The grammar must not assume that a word has only one part of speech.

For example:

```text
light
cook
watch
guard
drink
love
```

Each applicable lexical interpretation must be considered.

### 6.2 Noun phrases

Support recursively composable noun phrases.

```text
a merchant

a frightened merchant

three frightened merchants

a frightened merchant carrying a sealed letter

a merchant carrying a letter containing instructions concerning a hidden chamber
```

Support:

- Countable and uncountable nouns.
- Singular and plural forms.
- Compound nouns.
- Proper names.
- Titles and honorifics.
- Possessives.
- Attributive adjectives.
- Postpositive adjectives.
- Relative clauses.
- Participial modifiers.
- Apposition.
- Quantified noun phrases.
- Coordinated noun phrases.
- Nested relationships.

### 6.3 Adjective phrases

Support adjective modification and complementation.

```text
very proud

considerably less fortunate

almost entirely unfamiliar

too proud to apologise

sufficiently strong to carry the chest

more disappointed than angry

unwilling to accept the proposal

convinced that the merchant was innocent
```

Adjective phrases must be recursively composable where appropriate.

### 6.4 Adverbial phrases

Support adverbs expressing:

- Manner.
- Degree.
- Frequency.
- Time.
- Duration.
- Location.
- Certainty.
- Probability.
- Evaluation.
- Discourse relationships.

Examples:

```text
extremely slowly
almost immediately
very rarely
considerably more carefully
perhaps
certainly
apparently
previously
eventually
nevertheless
```

Adverb attachment and scope must be represented explicitly in the AST.

### 6.5 Verb phrases

Support:

- Transitive verbs.
- Intransitive verbs.
- Ditransitive verbs.
- Copular verbs.
- Auxiliary verbs.
- Modal verbs.
- Phrasal verbs.
- Infinitival complements.
- Gerund complements.
- Participial complements.
- Propositional complements.
- Object complements.
- Passive constructions.
- Coordinated verb phrases.

Examples:

```text
Elizabeth admired Darcy.

Darcy gave Elizabeth a letter.

The merchant appeared to be frightened.

Elizabeth believed that Darcy was mistaken.

The cook expected the dough to rise.

The heroes persuaded the merchant to reveal the location of the castle.

The families regarded the man as a suitable husband.
```

Verb argument structures must be supported through grammatical productions and declarative lexical frames.

WordNet must not be assumed to provide complete verb argument structures.

## 7. Recursive sentence composition

The language must support recursive nesting of clauses, noun phrases, propositions and relationships.

Examples:

```text
Elizabeth believed that Jane suspected that Darcy had misunderstood the intentions of the merchant.
```

```text
The heroes enter a fortress containing a chamber guarded by mercenaries carrying weapons made of silver.
```

```text
Prepare a sauce consisting of tomatoes combined with garlic that has been roasted using olive oil.
```

The grammar must support arbitrary finite recursion subject to configurable operational limits.

Do not hardcode a maximum grammatical nesting depth into the language itself.

## 8. Sentence types

Support the following sentence types.

### 8.1 Declarative

```text
Elizabeth received a letter from Darcy.
```

### 8.2 Imperative

```text
Add two cups of rice to the saucepan.
```

### 8.3 Interrogative

```text
Did Elizabeth receive the letter?

Why did the merchant leave the village?

Which ingredient contains the greatest quantity of protein?
```

### 8.4 Exclamatory

```text
How greatly Elizabeth admired the countryside!
```

Exclamations must preserve their expressive or rhetorical status rather than being reduced automatically to ordinary assertions.

### 8.5 Conditional

```text
If the dough becomes dry, add one tablespoon of water.
```

### 8.6 Counterfactual

```text
If Elizabeth had known the truth, she would not have rejected Darcy.
```

### 8.7 Optative and desiderative

```text
Elizabeth wished that Darcy would return.

May the heroes return safely.
```

### 8.8 Sentence fragments

Permit grammatical fragments where the expected root category is known.

```text
A bowl containing two cups of cooked rice.

Three experienced hunters carrying silver swords.

Extremely disappointed by the contents of the letter.
```

## 9. Propositions as first-class semantic objects

The language must support propositions as objects of beliefs, judgments, statements, questions and references.

Examples:

```text
Elizabeth believed that Darcy was wealthy.

Jane doubted that Elizabeth understood Darcy.

The merchant claimed that the king had betrayed the village.

The cook suspected that the oven was too hot.
```

Propositional content must be recursively representable.

```text
Elizabeth believed that Jane suspected that Darcy had concealed the truth.
```

The system must distinguish:

- A proposition.
- An assertion of a proposition.
- A belief concerning a proposition.
- A report concerning a proposition.
- A question concerning a proposition.
- A hypothetical proposition.
- A counterfactual proposition.
- A denied proposition.

The following must not produce equivalent ASTs:

```text
Darcy was wealthy.

Elizabeth believed that Darcy was wealthy.

Elizabeth claimed that Darcy was wealthy.

Elizabeth doubted that Darcy was wealthy.
```

A belief or reported statement must not automatically establish its embedded proposition as a fact.

## 10. Epistemic and modal semantics

Represent epistemic status independently from propositional content.

Support:

- Assertion.
- Belief.
- Knowledge.
- Suspicion.
- Doubt.
- Uncertainty.
- Possibility.
- Probability.
- Appearance.
- Inference.
- Rumour.
- Expectation.
- Assumption.
- Hypothesis.
- Obligation.
- Permission.
- Ability.
- Desire.
- Intention.
- Necessity.
- Counterfactuality.

Examples:

```text
Darcy must be wealthy.

Darcy must return the letter.

Darcy may return tomorrow.

Darcy may enter the chamber.

Darcy could lift the chest.

Darcy could have misunderstood Elizabeth.
```

Modal verbs may have multiple interpretations.

For example, `must` may express epistemic necessity or obligation.

If the applicable interpretation cannot be determined uniquely, raise an ambiguity error and suggest explicit alternatives.

```text
It must be the case that Darcy is wealthy.

Darcy is obliged to return the letter.
```

Do not silently choose a modal interpretation.

## 11. Tense, aspect and event structure

Represent tense and aspect independently.

### 11.1 Tense

Support:

- Past.
- Present.
- Future.
- Future relative to a past narrative reference.

### 11.2 Aspect

Support:

- Simple.
- Progressive.
- Perfect.
- Perfect progressive.

Examples:

```text
Elizabeth admired Darcy.

Elizabeth was admiring Darcy.

Elizabeth had admired Darcy.

Elizabeth had been admiring Darcy.

Elizabeth would eventually admire Darcy.
```

### 11.3 Event structure

Support:

- Actions.
- States.
- Processes.
- Achievements.
- Accomplishments.
- State transitions.
- Beginnings.
- Continuations.
- Completions.
- Interruptions.
- Repetitions.

Examples:

```text
The butter began to melt.

The guards continued searching.

Elizabeth ceased to believe the rumour.

The merchant finished reading the letter.

The dough gradually became smoother.
```

### 11.4 Temporal anchoring

Represent relationships between:

- Event time.
- Speech time.
- Narrative reference time.
- Explicitly referenced events.
- Calendar dates.
- Durations.
- Relative temporal expressions.

Support expressions such as:

```text
previously
afterwards
the following morning
three days earlier
by the time
until then
ever since
no longer
not yet
```

Do not assume that narrative time is the current real-world time.

## 12. Relationships

Implement a declarative relationship registry.

Relationships must be applicable to entities, actions, events, states, propositions and other relationships where appropriate.

### 12.1 Physical relationships

Examples:

```text
containing
carrying
holding
made of
consisting of
attached to
connected to
covered by
surrounded by
```

### 12.2 Spatial relationships

Examples:

```text
located within
located beside
located beneath
located above
located between
near
beyond
opposite
adjacent to
```

### 12.3 Temporal relationships

Examples:

```text
before
after
during
while
until
since
followed by
preceded by
```

### 12.4 Social relationships

Examples:

```text
married to
engaged to
related to
acquainted with
employed by
introduced to
dependent upon
indebted to
```

### 12.5 Psychological relationships

Examples:

```text
fond of
afraid of
ashamed of
jealous of
interested in
disappointed by
convinced of
```

### 12.6 Abstract relationships

Examples:

```text
responsible for
entitled to
subject to
equivalent to
different from
representative of
associated with
```

### 12.7 Causal and purposive relationships

Examples:

```text
because of
as a consequence of
in order to
for the purpose of
prevented by
enabled by
motivated by
```

### 12.8 Relationship definition

Each relationship definition must specify:

- Identifier.
- Arity.
- Argument types.
- Direction.
- Permitted syntactic attachments.
- Explicit surface forms.
- Implicit surface forms.
- Semantic constraints.
- Canonical AST representation.
- Natural rendering templates.
- Explicit rendering templates.
- Optional inverse relationship.
- Optional scope restrictions.

A relationship must not be inferred solely from WordNet similarity.

## 13. Implicit relationships

Allow ordinary English prepositions and constructions when their meanings can be established uniquely.

Examples:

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

For example:

```text
a merchant with a sword
```

May represent possession, ownership or another registered relationship.

```text
cut the bread with a knife
```

May represent an instrument relationship attached to the cutting action.

```text
a bowl with rice
```

May represent a contents relationship.

The interpreter must enumerate all applicable registered interpretations and eliminate invalid candidates through formal constraints.

It must not use likelihood or plausibility as an undocumented tie-breaker.

## 14. Explicit relationship rewriting

Implement a semantic-preserving rewriter.

Example transformations:

```text
Cut the bread with a knife.

Cut the bread using a knife.
```

```text
A chamber with three guards.

A chamber containing three guards.
```

```text
A merchant with two companions.

A merchant accompanied by two companions.
```

```text
A sword of silver.

A sword made of silver.
```

These transformations are valid only when the source relationship has been uniquely established.

### 14.1 Rewriting algorithm

1. Parse the original input.
1. Enumerate syntactic and semantic interpretations.
1. Apply formal constraints.
1. Establish the unique semantic AST.
1. Select explicit rendering templates.
1. Render the rewritten text.
1. Reparse the rewritten text.
1. Verify semantic AST equality.
1. Return the rewritten text.

If semantic equality cannot be verified, return a rewriting error.

### 14.2 Ambiguous source text

Do not automatically rewrite ambiguous text.

For example:

```text
The heroes encounter a merchant with a sword.
```

The system may return multiple verified alternatives corresponding to different semantic interpretations.

The caller may explicitly select one interpretation.

### 14.3 Naturalness preservation

Explicit rewriting must not unnecessarily:

- Replace all pronouns with proper names.
- Split every complex sentence into short sentences.
- Introduce formal identifiers.
- Introduce logical notation.
- Eliminate stylistic variation.
- Replace every ordinary preposition.

Only rewrite constructions necessary to achieve the requested degree of explicitness.

## 15. Quantification

Support:

```text
a
an
some
any
every
each
all
no
none
both
either
neither
most
many
few
several
at least
at most
exactly
approximately
```

Represent distinctions between:

- Universal quantification.
- Existential quantification.
- Generic statements.
- Specific and non-specific references.
- Numerical quantification.
- Collective quantification.
- Distributive quantification.
- Proportional quantification.
- Restricted quantification.

Examples:

```text
Every unmarried man possessing substantial wealth.

One of their daughters.

At least three experienced hunters.

Each portion of the dough.

Most of the surrounding families.

A particular merchant.

An unspecified daughter.
```

Generic statements must not automatically be converted into strict universal quantification.

Quantifier scope must be represented in the AST.

For example:

```text
Every merchant owns a horse.
```

Must distinguish between a potentially different horse for each merchant and one particular horse owned by every merchant if both interpretations are permitted.

If scope remains unresolved, raise an ambiguity error.

## 16. Quantities and measurements

Support:

- Integers.
- Decimals.
- Fractions.
- Mixed fractions.
- Unicode fractions.
- Written numbers.
- Numerical ranges.
- Approximation.
- Minimum and maximum quantities.
- Percentages.
- Ratios.
- Rates.
- Collective quantities.
- Physical measurements.
- Monetary quantities.
- Game-specific units.

Examples:

```text
1 cup of raw rice

1/2 cup of lentils

one and a half cups of beef broth

between three and five guards

approximately 200 grams of flour

at least fifty gold coins

two cups of water per cup of rice

180 degrees Celsius
```

Use exact numerical representations where possible.

Units and dimensional categories must be extensible through declarative configuration.

## 17. Coordination and logical scope

Support coordination of:

- Entities.
- Attributes.
- Actions.
- Events.
- Relationships.
- Propositions.
- Clauses.
- Quantified expressions.

Support:

```text
and
or
but
nor
both ... and
either ... or
neither ... nor
not only ... but also
```

Represent the distinction between logical conjunction and ordered action sequences.

Examples:

```text
Wash and drain the rice.

The merchant was wealthy but unhappy.

Elizabeth admired both Jane and Darcy.

The heroes must recover either the sword or the shield.
```

Ambiguous coordination must be rejected.

```text
Add chopped carrots and onions.
```

If `chopped` may modify only the carrots or both ingredients, require clarification.

Possible explicit alternatives:

```text
Add chopped carrots and chopped onions.

Add chopped carrots together with onions.
```

The latter leaves the preparation state of the onions unspecified.

## 18. Negation

Represent negation and its scope independently.

Support:

```text
not
never
no
none
neither
without
no longer
not yet
not entirely
not necessarily
```

The following must remain distinct:

```text
Elizabeth did not believe that Darcy was wealthy.

Elizabeth believed that Darcy was not wealthy.

Elizabeth did not necessarily believe that Darcy was wealthy.

Elizabeth no longer believed that Darcy was wealthy.
```

Negation must not be flattened into an undifferentiated Boolean attribute on the sentence.

## 19. Conditions, exceptions and counterfactuals

Support:

```text
if
unless
otherwise
provided that
only if
even if
whether or not
regardless of whether
```

Examples:

```text
If the rice is tender, drain the water.

Unless the gate is locked, enter the chamber.

Elizabeth would have accepted the proposal if she had known the truth.
```

Distinguish:

- Ordinary conditional statements.
- Conditional instructions.
- Necessary conditions.
- Sufficient conditions.
- Exceptions.
- Hypothetical situations.
- Counterfactual situations.
- Conditional obligations.
- Conditional permissions.

Do not treat every conditional as material implication.

## 20. Degree, comparison and result

Support:

```text
very
extremely
somewhat
rather
almost
scarcely
hardly
considerably
sufficiently
too
enough
more than
less than
as ... as
so ... that
```

Examples:

```text
Elizabeth was considerably less impressed than Jane.

Darcy was too proud to apologise.

The dough was too sticky to roll.

The creature was sufficiently strong to lift the chest.

The families believed the proposition so firmly that they regarded the man as the rightful property of one of their daughters.
```

Represent:

- Degree modification.
- Comparative relationships.
- Superlative relationships.
- Thresholds.
- Excess.
- Sufficiency.
- Approximation.
- Degree-dependent consequences.

Do not assign arbitrary numerical values to qualitative degrees such as `very` or `rather`.

## 21. Discourse relationships

Support relationships between clauses, sentences, paragraphs and propositions.

Examples:

```text
however
therefore
nevertheless
consequently
although
despite
whereas
meanwhile
furthermore
instead
otherwise
for example
in particular
```

Represent at least:

- Contrast.
- Concession.
- Cause.
- Consequence.
- Explanation.
- Elaboration.
- Exemplification.
- Temporal succession.
- Simultaneity.
- Correction.
- Alternative.
- Exception.
- Continuation.

Examples:

```text
Although Elizabeth disliked Darcy, she respected his judgment.

Regardless of how little the families knew about the man, they firmly believed that he desired a wife.

The merchant refused to reveal the location of the castle. Nevertheless, the heroes continued searching.
```

Discourse markers must not be discarded as semantically irrelevant punctuation.

## 22. Document-level reference resolution

Maintain a document-level discourse model.

Track:

- Introduced individuals.
- Groups.
- Objects.
- Substances.
- Abstract concepts.
- Events.
- States.
- Propositions.
- Questions.
- Locations.
- Temporal references.
- Narrative perspectives.

Support references through:

- Proper names.
- Pronouns.
- Possessive pronouns.
- Reflexive pronouns.
- Definite noun phrases.
- Demonstratives.
- Aliases.
- Titles.
- Relative pronouns.
- Event descriptions.
- Propositional descriptions.

Example:

```text
Elizabeth received a letter from Darcy. She read it twice before placing it on the table. Its contents troubled her.
```

The parser must consider applicable antecedents for:

```text
she
it
its
her
```

Reference resolution may use:

- Grammatical agreement.
- Number.
- Explicitly registered pronoun compatibility.
- Semantic categories.
- Syntactic binding rules.
- Discourse accessibility.
- Explicit scope restrictions.
- Previously established identities.

Do not infer gender or other personal attributes merely from a proper name.

Do not select the nearest antecedent solely because it is nearest.

If multiple valid antecedents remain, raise a reference ambiguity error.

### 22.1 Propositional references

Support:

```text
this belief
this proposition
that assertion
the preceding claim
the stated condition
the resulting judgment
```

Example:

```text
The merchant claimed that the king had betrayed the village. The heroes doubted this claim.
```

### 22.2 Generic and dependent references

Support:

```text
such a man
such a creature
each of these ingredients
one of their daughters
the remaining guards
the resulting mixture
```

Represent the relationship between a reference and its originating description.

Do not require explicit identifiers where natural-language references are uniquely resolvable.

## 23. Mental states and subjective judgments

Support mental states as first-class semantic structures.

Examples:

```text
Elizabeth admired Darcy.

Elizabeth hoped that Darcy would return.

Elizabeth regretted having rejected Darcy.

Elizabeth considered Darcy excessively proud.

Elizabeth regarded his behaviour as unreasonable.
```

Distinguish:

- Belief.
- Knowledge.
- Desire.
- Intention.
- Emotion.
- Evaluation.
- Expectation.
- Preference.
- Memory.
- Imagination.
- Regret.
- Suspicion.

Subjective classification must remain distinct from factual classification.

```text
The families regarded the man as their rightful property.
```

Must not be interpreted as:

```text
The man was their rightful property.
```

Represent the judgment, its holder and its content separately.

## 24. Speech, dialogue and reported communication

Support direct and indirect speech.

```text
"I cannot agree with you," Elizabeth replied.

Elizabeth replied that she could not agree with Darcy.

Darcy asked whether Elizabeth had received the letter.

Elizabeth instructed Jane not to reveal the contents of the letter.
```

Support speech acts including:

- Statement.
- Question.
- Request.
- Command.
- Promise.
- Refusal.
- Invitation.
- Threat.
- Warning.
- Accusation.
- Apology.
- Advice.
- Agreement.
- Disagreement.

Represent:

- Speaker.
- Addressee.
- Content.
- Speech-act type.
- Time.
- Perspective.
- Modality.

Quoted content must support two modes:

1. Parsed quotation containing valid NCE.
1. Explicitly marked opaque quotation preserved without semantic interpretation.

Opaque quotations must not be represented as fully understood semantic content.

## 25. Narrative perspective

Support explicit attribution of statements, beliefs and evaluations to:

- Narrator.
- Character.
- Speaker.
- Observer.
- Reported source.
- Unspecified source.

Examples:

```text
From Elizabeth's perspective, Darcy was exceedingly disagreeable.

According to the merchant, the king had betrayed the village.

Jane believed that Elizabeth was mistaken.
```

The system must not confuse a character's perspective with the narrator's assertion.

Free indirect discourse may be represented through explicitly supplied perspective annotations or controlled paraphrases.

Automatic identification of free indirect discourse in unrestricted literary prose is not required.

## 26. Ellipsis and shared grammatical material

Support grammatical ellipsis when the omitted material is uniquely recoverable.

Examples:

```text
Jane admired Darcy, but Elizabeth did not.

Darcy was wealthy, and so was Bingley.

Jane preferred tea, whereas Elizabeth preferred coffee.

Wash the rice thoroughly and the lentils briefly.
```

Possible explicit expansions:

```text
Jane admired Darcy, but Elizabeth did not admire Darcy.

Darcy was wealthy, and Bingley was wealthy.

Wash the rice thoroughly and wash the lentils briefly.
```

The interpreter must represent the recovered material in the semantic AST.

If multiple valid expansions exist, raise an ambiguity error.

## 27. Literary and nonstandard grammatical constructions

Support common literary constructions where their interpretation can be formally defined.

Examples:

### Inversion

```text
Never had Elizabeth been so astonished.
```

### Conditional inversion

```text
Had Elizabeth known the truth, she would have acted differently.
```

### Fronting

```text
This Elizabeth could not accept.
```

### Cleft construction

```text
It was Darcy whom Elizabeth had misunderstood.
```

### Pseudo-cleft construction

```text
What Elizabeth desired was an explanation.
```

### Apposition

```text
Darcy, the owner of Pemberley, entered the room.
```

### Parenthetical attribution

```text
Darcy, Elizabeth believed, was mistaken.
```

### Degree-result construction

```text
So great was her surprise that she could scarcely speak.
```

These constructions may be introduced incrementally.

Where a construction is unsupported, the system should accept a natural controlled paraphrase expressing the same intended content.

Preserve emphasis, focus and information structure where explicitly represented.

## 28. Figurative language and rhetorical information

Support declaratively registered:

- Idioms.
- Conventional metaphors.
- Similes.
- Hyperbole.
- Understatement.
- Personification.
- Irony annotations.
- Rhetorical questions.
- Euphemisms.

Examples:

```text
a heart of stone
consumed by curiosity
struck by disappointment
as cold as ice
```

Custom figurative expressions must define their semantic interpretations explicitly.

The parser must not infer novel metaphorical meanings solely from WordNet.

If a literal interpretation and a registered figurative interpretation are both valid, raise an ambiguity error unless the context formally distinguishes them.

Support optional rhetorical metadata.

```json
{
  "rhetorical_mode": "irony",
  "source": "narrator",
  "expression": "universally acknowledged"
}
```

Such metadata may be supplied by the author or translator.

Do not claim to detect irony, satire or novel metaphor reliably without additional knowledge.

## 29. WordNet integration

WordNet must provide the default lexical knowledge.

Support:

- Lemma lookup.
- Part-of-speech enumeration.
- Synset enumeration.
- Morphological normalisation.
- Hypernyms.
- Instance hypernyms.
- Hyponyms.
- Meronyms.
- Holonyms.
- Synonyms.
- Antonyms.
- Derivational relationships.
- Multiword expressions.

Where WordNet provides relevant verb sentence frames, these may be used as lexical constraints, but they must not be treated as complete semantic argument structures.

### 29.1 Sense resolution

For each lexical expression:

1. Enumerate all applicable WordNet senses.
1. Apply grammatical constraints.
1. Apply semantic type constraints.
1. Apply relationship constraints.
1. Apply declarative lexical restrictions.
1. Retain all valid interpretations.

Never select a sense merely because it is listed first or occurs more frequently.

### 29.2 Sense equivalence

Allow explicitly configured equivalence between senses where their distinctions are irrelevant to the supported semantic representation.

Do not automatically equate synonyms in all contexts.

### 29.3 WordNet limitations

The implementation must recognise that WordNet does not provide complete:

- Grammatical valency.
- Countability information.
- Inflection generation.
- Semantic role inventories.
- Common-sense knowledge.
- Historical context.
- Narrative context.
- Figurative interpretation.
- Reference resolution.

Supply necessary missing information through declarative extensions.

## 30. Extension system

Provide declarative extensions using JSON or TOML.

Extensions must support:

- Custom vocabulary.
- Proper names.
- Titles.
- Historical vocabulary.
- Domain-specific terminology.
- Compound nouns.
- Phrasal verbs.
- Fixed expressions.
- Parameterised expressions.
- Idioms.
- Irregular inflections.
- Grammatical constructions.
- Semantic categories.
- Semantic relationships.
- Lexical argument frames.
- Relationship constraints.
- Rendering templates.
- Sense equivalences.
- Figurative expressions.
- Measurement units.
- Discourse constructions.

Extensions must not require modifications to core parser source files for ordinary vocabulary and phrase additions.

### 30.1 Fixed expressions

Examples:

```text
good fortune
in want of
rightful property
extra virgin olive oil
armor class
call for help
```

### 30.2 Parameterised expressions

Examples:

```text
in possession of {entity}

in want of {entity}

too {attribute} to {action}

so {attribute} that {proposition}

regardless of how little {proposition}

a pinch of {ingredient}

a group of {entity}
```

Each parameterised expression must define:

- Grammatical category.
- Typed slots.
- Permitted inflections.
- Semantic representation.
- Applicable constraints.
- Natural rendering.
- Explicit rendering.

Example:

```json
{
  "id": "possession_expression",
  "pattern": "in possession of {entity}",
  "category": "modifier",
  "slots": {
    "entity": {
      "category": "noun_phrase"
    }
  },
  "semantics": {
    "type": "relationship",
    "relationship": "possession",
    "target": "$entity"
  },
  "rendering": {
    "natural": "in possession of {entity}",
    "explicit": "possessing {entity}"
  }
}
```

### 30.3 Extension conflicts

Overlapping phrases must not silently eliminate alternative interpretations.

The extension loader must detect:

- Duplicate identifiers.
- Invalid WordNet references.
- Incompatible semantic definitions.
- Invalid grammatical productions.
- Undeclared overrides.
- Conflicting rendering templates.
- Invalid slot references.

Explicitly configured overrides are permitted.

All other competing interpretations must remain available for ambiguity analysis.

### 30.4 Extension packages

Provide independently loadable extension packages.

Example:

```text
core
literary
historical_english
culinary
fantasy
technical
scientific
```

Multiple extensions must be usable simultaneously.

The core grammar and semantic architecture must remain domain-independent.

## 31. Universal semantic AST

Implement a typed, recursively composable semantic representation.

The AST must support at least:

```text
Document
Paragraph
Discourse
Entity
EntityReference
Group
Quantity
Measurement
Attribute
Relationship
Action
Event
State
Process
StateTransition
Proposition
Assertion
MentalState
SpeechAct
Question
Condition
Counterfactual
Quantification
Negation
Conjunction
Disjunction
Sequence
Comparison
Modality
Tense
Aspect
Degree
TemporalReference
NarrativePerspective
RhetoricalAnnotation
```

The AST must distinguish:

- Semantic content.
- Source wording.
- Surface grammatical structure.
- Lexical sense information.
- Narrative and rhetorical metadata.

Source offsets and original wording should be preserved as optional provenance information.

Semantic equality must exclude irrelevant surface differences while retaining all represented semantic distinctions.

Do not create separate recipe-specific, literary-specific or fantasy-specific AST architectures.

## 32. Natural English rendering

Natural English rendering is the primary output mode.

The renderer must produce fluent, grammatical English from the semantic AST.

Prefer:

- Natural sentence structures.
- Appropriate pronouns.
- Relative clauses.
- Participial modifiers.
- Ordinary discourse markers.
- Natural coordination.
- Appropriate contractions where supported.
- Appropriate tense and agreement.
- Explicit relationships when necessary.
- Varied sentence lengths.

Avoid:

- Unnecessary repetition of proper names.
- Artificial identifiers.
- Excessively fragmented sentences.
- Programming-language notation.
- Mandatory parenthesised expressions.
- Mechanical repetition of relationship markers.

The renderer may choose between multiple semantically equivalent constructions.

However, every generated construction must reparse to the original semantic AST.

If a natural rendering introduces ambiguity, select a more explicit construction.

## 33. Rendering and rewriting modes

### 33.1 Natural mode

Produce the most natural supported English rendering that preserves unique semantic interpretation.

### 33.2 Explicit mode

Replace uniquely resolved implicit relationships with explicit alternatives.

Clarify references and grammatical attachment where necessary.

Preserve natural prose wherever possible.

### 33.3 Canonical mode

Produce a deterministic English representation suitable for semantic comparison, testing and serialization.

Canonical mode is an internal or optional technical facility, not the primary authoring language.

All modes must preserve the same underlying semantic representation.

## 34. Literary translation boundary

The system must distinguish controlled-language parsing from unrestricted-language translation.

An unrestricted literary passage may require:

- Lexical substitution.
- Expansion of ellipsis.
- Explicit relationship clarification.
- Reference clarification.
- Reorganisation of subordinate clauses.
- Clarification of modal meaning.
- Rhetorical annotations.
- Historical lexical interpretation.

The parser may provide deterministic rewriting rules for supported source constructions.

It must not claim to translate arbitrary unrestricted prose automatically.

A human author or translator may supply a controlled paraphrase where the original meaning cannot be established formally.

The system must then validate, interpret and render that controlled paraphrase.

## 35. Required literary acceptance fixture

Source passage from Jane Austen's Pride and Prejudice:

```text
It is a truth universally acknowledged, that a single man in possession of a good fortune, must be in want of a wife.

However little known the feelings or views of such a man may be on his first entering a neighbourhood, this truth is so well fixed in the minds of the surrounding families that he is considered as the rightful property of some one or other of their daughters.
```

Proposed Natural Controlled English representation:

```text
It is universally acknowledged as true that an unmarried man possessing substantial wealth must desire a wife.

Regardless of how little the surrounding families know about the feelings or intentions of such a man when he first enters a neighbourhood, the families believe this proposition so firmly that they regard the man as the rightful property of one of their daughters.
```

The implementation must be capable of representing the following semantic features:

- A generic proposition concerning wealthy unmarried men.
- Attribution of that proposition to an unspecified public or social consensus.
- Modal necessity within the attributed proposition.
- A dependent reference to a man satisfying the preceding description.
- A temporal relationship involving the man's first entrance into a neighbourhood.
- The surrounding families as a contextual group.
- A concessive relationship concerning the families' degree of knowledge.
- A reference to the preceding proposition.
- A strongly held belief.
- A degree-dependent consequence.
- A subjective classification of the man.
- A non-specific daughter belonging to one of the surrounding families.
- Optional rhetorical annotations for irony, hyperbole and metaphor.

The system must not assert that the man's actual desires are known.

It must not assert that the man is literally someone's property.

If the modal interpretation of `must`, the generic quantification or another semantic feature remains ambiguous, the implementation must require clarification or an appropriate declarative construction.

This controlled paraphrase is a proposed interpretation of the source passage, not a formally proven equivalent translation.

## 36. Required cross-domain acceptance fixtures

### 36.1 Literary narrative

```text
Although Elizabeth had previously believed that Darcy was excessively proud, she gradually began to suspect that her opinion of him had been influenced by the misleading statements of a man whom she had considered trustworthy.
```

Required features:

- Concession.
- Past perfect aspect.
- Propositional complements.
- Change of mental state.
- Subjective evaluation.
- Passive voice.
- Relative clauses.
- Cross-clause references.

### 36.2 Culinary narrative

```text
Although the cook had initially believed that the dough contained sufficient water, she gradually began to suspect that its unusually dry consistency had resulted from the excessive quantity of flour added during preparation.
```

Required features:

- Concession.
- Mental states.
- Propositional complements.
- Causation.
- Degree.
- Quantity.
- Temporal relationships.
- References.

### 36.3 TTRPG narrative

```text
Although the heroes had initially believed that the merchant was trustworthy, they gradually began to suspect that his account of the missing villagers had been influenced by a creature inhabiting the abandoned fortress.
```

Required features:

- Concession.
- Belief.
- Suspicion.
- Past perfect aspect.
- Passive voice.
- Recursive relationships.
- References.

### 36.4 Culinary instruction

```text
After rinsing and draining one cup of raw rice, combine the rice with half a cup of lentils and one cup of beef broth in a saucepan containing one tablespoon of melted butter.

If the mixture becomes too dry before the lentils are tender, add one tablespoon of warm water at a time until the desired consistency is achieved.
```

Required features:

- Quantities.
- Measurements.
- Coordination.
- Temporal sequencing.
- Conditional instructions.
- Iteration.
- Termination conditions.
- Degree.
- References.

### 36.5 Complex TTRPG scenario

```text
The heroes respond to a disturbing warning delivered by a frightened merchant who lives in a village surrounded by an ancient forest.

The warning leads them to an abandoned fortress containing a hidden chamber guarded by professional hunters who believe that the chamber contains an artifact capable of restoring the dead to life.

Although the hunters are unwilling to permit the heroes to enter the chamber, they may reconsider their decision if the heroes reveal the contents of the letter received from the merchant.
```

Required features:

- Recursive relative clauses.
- Recursive entity relationships.
- Propositional complements.
- Modal semantics.
- Concession.
- Conditional decisions.
- Cross-sentence references.

### 36.6 Literary counterfactual

```text
If Elizabeth had known that Darcy had acted out of concern for her family rather than out of pride, she might have interpreted his previous behaviour differently.
```

Required features:

- Counterfactuality.
- Nested propositions.
- Motivation.
- Contrast.
- Epistemic possibility.
- Temporal aspect.
- Reference resolution.

The supplied fixtures are language coverage targets. Where a fixture contains genuine unresolved ambiguity, the expected result must be an ambiguity diagnostic with valid alternatives rather than unconditional acceptance.

## 37. Error reporting

Implement structured errors including:

```text
ControlledEnglishError
UnknownWordError
UnknownPhraseError
UnsupportedConstructionError
SyntaxError
SemanticError
AmbiguityError
LexicalAmbiguityError
RelationshipAmbiguityError
AttachmentAmbiguityError
ReferenceAmbiguityError
QuantifierScopeError
ModalAmbiguityError
TemporalAmbiguityError
CoordinationAmbiguityError
ExtensionConflictError
RenderingError
RoundTripError
ResourceLimitError
```

Each diagnostic should provide:

- Original input.
- Character offsets.
- Problematic expression.
- Error category.
- Human-readable explanation.
- Candidate interpretations.
- Candidate explicit rewrites.
- Failed constraints.
- Suggested supported constructions.

Example:

```text
Input:

Elizabeth believed that Jane admired Darcy, but she did not trust him.

Reference ambiguity:

"she" may refer to Elizabeth or Jane.

Possible rewrites:

Elizabeth believed that Jane admired Darcy, but Elizabeth did not trust him.

Elizabeth believed that Jane admired Darcy, but Jane did not trust him.
```

Candidate rewrites must be reparsed and verified against their corresponding interpretations before being presented as valid.

## 38. Public API

Provide a public Python API similar to:

```python
from natural_controlled_english import Language

language = Language(extensions=["literary", "culinary", "fantasy"])

ast = language.parse(text)

result = language.validate(text)

analysis = language.analyze(text)

interpretations = language.interpretations(text)

natural = language.render(ast, mode="natural")

explicit = language.rewrite(text, mode="explicit")

canonical = language.canonicalize(text)

language.register_extension(extension)

language.lookup("fortune")
```

Provide optional configuration for:

- Expected grammatical root.
- Existing discourse context.
- Active extensions.
- Semantic constraints.
- Reference policies.
- Rendering preferences.
- Resource limits.

The API must support parsing complete documents as well as individual sentences and fragments.

## 39. Lark implementation requirements

Use modular Lark grammar files.

Suggested modules:

```text
core.lark
lexical.lark
morphology.lark
noun_phrases.lark
adjective_phrases.lark
adverbial_phrases.lark
verb_phrases.lark
quantities.lark
relationships.lark
coordination.lark
propositions.lark
clauses.lark
conditions.lark
questions.lark
dialogue.lark
discourse.lark
literary_constructions.lark
documents.lark
```

Use Earley parsing where ambiguity preservation is required.

Consider:

```python
Lark(grammar, parser="earley", ambiguity="forest")
```

The implementation must preserve relevant lexical segmentation alternatives, including overlapping multiword expressions.

Do not assume that the default lexer configuration enumerates every possible tokenisation.

Evaluate dynamic lexing, dynamic complete lexing or a formally equivalent lexical lattice where necessary.

LALR may be used for demonstrably deterministic grammar subsets.

Semantic actions must not silently discard competing interpretations.

## 40. Correctness guarantees

### 40.1 Unique interpretation

Every accepted input must produce exactly one distinct valid semantic AST.

### 40.2 Round-trip correctness

```python
assert language.parse(language.render(ast, mode="natural")) == ast
```

### 40.3 Explicit rewriting correctness

```python
assert language.parse(language.rewrite(text, mode="explicit")) == language.parse(text)
```

### 40.4 Canonicalisation idempotence

```python
canonical = language.canonicalize(text)

assert language.canonicalize(canonical) == canonical
```

### 40.5 Ambiguity preservation

No lexer, parser, semantic resolver or renderer may silently choose between genuinely distinct valid interpretations.

### 40.6 Extension consistency

An unrelated extension must not change an existing interpretation.

If a new extension introduces a competing interpretation, the system must report ambiguity or an explicitly configured override.

### 40.7 Determinism

Identical input, grammar version, WordNet version, extensions and discourse context must produce identical semantic results.

### 40.8 Scope of guarantees

These guarantees apply to the formally supported language and its registered semantic knowledge.

They do not constitute a guarantee that all possible meanings of unrestricted English have been discovered.

## 41. Performance safeguards

Implement:

- Cached WordNet lookups.
- Cached semantic category traversal.
- Cached compiled grammars.
- Packed parse forest processing.
- Early constraint propagation.
- Incremental AST deduplication.
- Configurable input length limits.
- Configurable interpretation limits.
- Configurable recursion limits.
- Configurable processing limits.

If the system cannot complete interpretation enumeration within its limits, it must fail explicitly.

It must not accept an input merely because only one interpretation has been discovered so far.

## 42. Testing strategy

Include automated tests for:

- Lexical ambiguity.
- Part-of-speech ambiguity.
- WordNet sense resolution.
- Multiword segmentation.
- Recursive grammatical structures.
- Modifier attachment.
- Quantifier scope.
- Modal interpretation.
- Negation scope.
- Temporal interpretation.
- Propositional complements.
- Mental states.
- Subjective judgments.
- Dialogue.
- Reference resolution.
- Ellipsis.
- Figurative extensions.
- Extension conflicts.
- Natural rendering.
- Explicit rewriting.
- Semantic round trips.
- Cross-domain grammar reuse.
- Resource-limit behaviour.

Maintain positive and negative fixtures.

For each accepted fixture, specify the expected semantic AST or an equivalent formal assertion.

For each rejected fixture, specify the expected error category and competing interpretations where applicable.

Include generative tests that construct valid ASTs, render them into natural English, parse them and verify semantic equality.

## 43. Implementation milestones

### Phase 1: Core linguistic foundation

Implement:

- Lexical lookup.
- Morphology.
- Noun phrases.
- Adjective phrases.
- Basic verb phrases.
- Quantities.
- Relationships.
- Coordination.
- Basic AST representation.

### Phase 2: Recursive semantics

Implement:

- Recursive clauses.
- Propositions.
- Relative clauses.
- Subordinate clauses.
- Quantification.
- Negation.
- Semantic scope.
- Ambiguity analysis.

### Phase 3: Narrative semantics

Implement:

- Tense.
- Aspect.
- Modality.
- Mental states.
- Subjective judgments.
- Speech acts.
- Temporal relationships.
- Conditions.
- Counterfactuals.
- Degree and comparison.

### Phase 4: Document semantics

Implement:

- Discourse context.
- Reference resolution.
- Propositional references.
- Narrative perspective.
- Cross-sentence relationships.
- Ellipsis.

### Phase 5: Extensions and rewriting

Implement:

- Declarative extension packages.
- Custom vocabulary.
- Custom phrases.
- Lexical frames.
- Figurative expressions.
- Natural rendering.
- Explicit rewriting.
- Canonical rendering.
- Round-trip verification.

### Phase 6: Literary coverage

Implement:

- Literary inversions.
- Apposition.
- Parentheticals.
- Cleft constructions.
- Historical vocabulary.
- Rhetorical metadata.
- Complex literary acceptance fixtures.

### Phase 7: Quality assurance

Complete:

- Automated tests.
- Cross-domain acceptance tests.
- Ambiguity diagnostics.
- Performance safeguards.
- Formal language documentation.
- Extension documentation.
- API documentation.

## 44. Deliverables

Deliver:

1. Installable Python package.
1. Modular Lark grammar.
1. WordNet integration.
1. Universal semantic AST.
1. Document-level discourse model.
1. Deterministic semantic interpreter.
1. Strict ambiguity detector.
1. Declarative extension schema and loader.
1. Natural English renderer.
1. Explicit relationship rewriter.
1. Canonical renderer.
1. Structured error diagnostics.
1. Command-line interface.
1. Literary extension package.
1. Culinary extension package.
1. TTRPG extension package.
1. Comprehensive automated tests.
1. Formal grammar and semantic documentation.
1. Extension authoring documentation.
1. Worked examples across all supported domains.

## 45. Definition of done

The system is complete when it can represent complex, natural-looking English across literary, culinary, fantasy and technical domains using the same core grammar and semantic architecture.

It must support recursive sentences, mental states, propositions, temporal relationships, subjective judgments, discourse references, quantities, explicit and implicit relationships, conditional reasoning and extensible vocabulary.

It must produce readable English rather than requiring authors to write formal logic.

It must reject unresolved ambiguity, preserve semantic distinctions and verify that generated or rewritten text reparses to the intended semantic AST.

The system must never claim to understand unrestricted English beyond its formally defined grammatical and semantic coverage.
