# Attempto Controlled English (ACE) — primary-source research notes

## Scope / method

- Researched from primary Attempto Project sources (official site/docs). No blog summaries used.
- Primary pages fetched (all on `attempto.ifi.uzh.ch`): ACE 6.7 in a Nutshell, ACE 6.7 Construction Rules, ACE 6.7 Interpretation Rules, ACE 6.7 Syntax Report, ACE 6.7 Troubleshooting Guide, ACE Lexicon Specification, APE Webservice specification, APE Webclient Help, Writing OWL ontologies in ACE, OWL ACE Construction Rules, Attempto documentation index, Attempto publications index.
- Note: the DRS Report (Fuchs, Kaljurand, Kuhn, "Discourse Representation Structures for ACE 6.6", ifi-2010.0010 / `.../pubs/papers/drs_report_66.pdf`) is a primary source referenced by the docs but the PDF was not text-extracted in this environment; claims below are grounded in the fetched HTML docs and cite the DRS report URL only where the docs point to it.

## 1) What ACE is (purpose, design goals, position between NL and formal logic)

- **Definition/positioning.** ACE is a controlled natural language: "ACE is a controlled natural language, i.e. a precisely defined subset of English that can automatically and unambiguously be translated into full first-order logic." (Attempto documentation index / ACE overview context: https://attempto.ifi.uzh.ch/site/docs/; see also ACE nutshell framing). ACE texts look like English but are constrained so they can be processed by machine.
- **Design goal (unambiguous machine processing).** "To constrain the ambiguity of full English ACE employs three simple means" (1) exclude some ambiguous constructs and provide unambiguous alternatives, (2) interpret remaining ambiguous constructs deterministically via a small set of interpretation rules, (3) users accept the assigned interpretation or rephrase. (ACE 6.7 in a Nutshell, "Constraining Ambiguity": https://attempto.ifi.uzh.ch/site/docs/ace_nutshell.html)
- **Single meaning per sentence.** "Each ACE sentence has only one meaning. However, if interpreted in full English, an ACE sentence can have many meanings. The following interpretation rules specify which of the conceivable meanings a sentence has in ACE." (ACE 6.7 Interpretation Rules: https://attempto.ifi.uzh.ch/site/docs/ace/6.7/ace_interpretationrules.html)
- **NL \<-> logic pipeline.** ACE is parsed by the Attempto Parsing Engine (APE) into a Discourse Representation Structure (DRS), which is the target semantic representation; APE can also output paraphrases, syntax trees, FOL/PNF/TPTP/RuleML and OWL/SWRL representations. "The DRS Report ... specifies the target language of APE" and APE webservice "translates an ACE text into a Discourse Representation Structure (DRS) and other logical forms". (Documentation index: https://attempto.ifi.uzh.ch/site/docs/documentation.html; APE Webservice: https://attempto.ifi.uzh.ch/site/docs/ape_webservice.html; DRS report: https://attempto.ifi.uzh.ch/site/pubs/papers/drs_report_66.pdf)
- **Knowledge representation use.** ACE is used for knowledge representation / ontology authoring (e.g. ACE-to-OWL/SWRL subset, AceWiki/ACE Editor subsets, ACE View/Protégé integration) and reasoning (RACE, AceRules). (Docs index: https://attempto.ifi.uzh.ch/site/docs/documentation.html; Writing OWL in ACE: https://attempto.ifi.uzh.ch/site/docs/writing_owl_in_ace.html)

## 2) Core sentence forms

Source for forms unless noted: ACE 6.7 Construction Rules (https://attempto.ifi.uzh.ch/site/docs/ace/6.7/ace_constructionrules.html) and ACE 6.7 Syntax Report (https://attempto.ifi.uzh.ch/site/docs/syntax_report.html).

### Declarative

- "Declarative sentences are simple sentences, *there is/are*-sentences, boolean formulas, and composite sentences." (Construction Rules, "Declarative Sentences")
- **Simple sentence:** `noun phrase + verb phrase` (e.g. `A customer waits.`, `A customer gives a clerk a card.`). (Construction Rules; Syntax Report rule 18 shows `NPCoord + VPCoord`.)
- ***there is/are*-sentences:** `there is + noun phrase` / `there are + noun phrase`; introduces entities (or denies existence when negated). Restriction: "noun phrases following *there is/are* cannot be and cannot contain definite noun phrases, universally quantified noun phrases, proper names, numbers, arithmetic expressions, strings, sets, or lists." Also `*There is a cat in a garden.` is disallowed (but `There is a cat that sleeps.` allowed). (Construction Rules, "there is/are-Sentences")
- **Boolean formulas:** built from numbers/arithmetic expressions/proper names/variables with `=, \=, >, >=, <, =<`; can be coordinated; "The ACE parser APE does not evaluate boolean formulas." (Construction Rules)
- **Composite sentences:** recursively built via coordination, quantification, global quantification, subordination. (Construction Rules)

### Universal statements (every/each/for every/for all)

- Local universal: determiner `every` and variants (`each`, `not every`, `not each` for noun phrases; `for every/for each/for each of/for all` globally). "Every man waits. (= If there is a man X then the man X waits.)" (Construction Rules, "Locally Quantified Sentences"; also Interpretation Rules "Equivalence of Universally Quantified and Conditional Sentences")
- Global universal: `for every`, `for each`, `for each of`, `for all` at sentence-initial position, e.g. `For every code a clerk enters it.` (Construction Rules)
- Syntax report: universal topic uses `UniversalGlobalQuantor N'` (`for/not for ...`) or `DistributiveGlobalQuantor NPCoord` (`for each of ...`). (Syntax Report rules 11, 12)

### Existential / indefinite statements (a/an/some/there is)

- "Local existential quantification is expressed by indefinite determiners like *a*, or explicitly by *there is/are*." Examples: `There is a card.`, `John enters a card.` (Construction Rules)
- Global existential: `there is ... that ...` / `there are ... that ...` (Construction Rules). Syntax report also allows existential topic `There is/are NPCoord` (rule 10) and existential question topic `Is there ...` (rules 23/24).

### Negation

- **NP negation:** `no card`, `no cards`, `nothing but ...`, `no one/nobody/nothing`, `not every/not each`, `not all`. (Construction Rules)
- **VP negation:** `does/do not` and `is/are not`. (Construction Rules, "Negating Verb Phrases")
- **Sentence (logical) negation:** fixed phrases `it is false that ...` or `it is not true that ...`; "For coordinated sentences the word *that* has to repeated." Backward-compatibility: `it is true that ...` also offered. (Construction Rules, "Logical Negation")
- **Negation as failure:** VP form `does/do/is/are not provably ...`; sentence form `it is not provable that ...` (repeat `that` for coordinated sentences). (Construction Rules)
- "Negation allows us to express that something is not the case..." including `no`, `there is no`, and sentence negation `It is false that...`; also distinguishes "logical negations ... provably not the case" vs "Negation as failure ... cannot be proved". (ACE Nutshell)

### Questions

- Three forms: yes/no, wh-queries, how much/many-queries; "Interrogative sentences must end with a question mark." (Construction Rules / Nutshell)
- Yes/no: `Does John enter a card?`, `Is the card valid?`, `Is it true that a man waits?` etc. (Construction Rules)
- Wh: `who/whose/what/which` ask for subject/object; `how/where/when` ask for modifiers. "Since the query words can often be placed before the verb and after the verb most questions have alternative equivalent formulations." (Construction Rules)
- How much/many: amount/number for mass/measurement/countable nouns. (Construction Rules)
- Syntax report gives detailed question grammar (topicalised questions, sentence questions `Is it true/false...`, auxiliary-fronted yes/no, wh fronting with gaps). (Syntax Report §3)

### Commands (imperative)

- "A command consists of a noun phrase (the addressee), followed by a comma, followed by a — possibly negated — uncoordinated verb phrase. A command must end with an exclamation mark." Examples: `John, go to your own bank!`, `Every dog, do not bark!` (Construction Rules; Syntax Report rule 121 requires second-person addressee NP and infinitive VP)

### "It is not the case that" / modality-as-sentence operators

- ACE does **not** use the string `it is not the case that`; it uses fixed phrases: logical negation `it is false that ...` / `it is not true that ...`; negation as failure `it is not provable that ...`; modality `it is possible that ...`, `it is not possible that ...`, `it is necessary that ...`, `it is not necessary that ...`, `it is recommended that ...`, `it is not recommended that ...`, `it is admissible that ...`, `it is not admissible that ...`. For coordinated sentences "the word *that* has to repeated". (Construction Rules, "Subordination"; Syntax Report `SentenceInit` / `SentenceQuestion` lists supported forms)

## 3) Noun phrase forms

(Construction Rules "Noun Phrases"; Syntax Report §7)

- **Indefinite/count singular:** `a card`, `1 card`, `one card` (interchangeable). (Construction Rules)
- **Definite:** `the card`; also `the` with proper names possible for some forms (`the United-Nations`). (Construction Rules)
- **Universal:** `every card`, `each card` (interchangeable); `not every/not each card`. (Construction Rules)
- **Negative:** `no card`; `no cards` is "syntactic sugar for `no card`"; `all cards` is "syntactic sugar for `every card`". (Construction Rules)
- **Mass:** `some water`, `no water`, `all water`, `not all water`. (Construction Rules)
- **Plural/count collective:** `the cards`, `some cards`, `3 cards`, `three cards`. (Construction Rules)
- **Plural distributive:** `each of the cards`, `each of some cards`, `each of 3 cards`, `each of three cards`. (Construction Rules)
- **Integers as determiners:** "Integers up to 12 used as determiner ... can be written in characters ... Larger integers must be written in digits." (Construction Rules)
- **Generalized quantifiers (count/mass contexts shown for count):** `at least 2 cards`, `at most 2 cards`, `more than 10 cards`, `less than 3 cards`, `exactly 3 cards`; distributive variants with `each of ...`. (Construction Rules)
- **Measurement nouns:** `2 m`, `31.2°C`, `1.4 l of water`, `3 kg of apples`; can be used in singular/plural (`3 kg of apples is/are heavy.`). (Construction Rules)
- **Proper names:** singular/plural, with or without `the`; multiword names hyphenated (e.g. `United-Nations`, `Mr-Miller`). (Construction Rules)
- **Pronouns:** non-reflexive 3rd person (`he/she/he-she/it/they/him/her/him-her/them`), 2nd person for commands (`you`); reflexive 3rd (`itself/himself/herself/himself-herself/themselves`) and 2nd for commands (`yourself/yourselves`); indefinite pronouns (`someone/somebody/something/no one/nobody/nothing/everyone/everybody/everything/not everyone/not everybody/not everything`) with stated interchangeabilities. (Construction Rules)
- **Nobody/nothing but:** `nothing but apples`, `nothing but water`, `nobody but John`, `no man but John` (used with bare plural noun phrases, bare mass noun phrases, or proper names). (Construction Rules)
- **Variables/apposition:** variable as noun-phrase apposition and later as NP; names are single upper-case letter optionally followed by integer (`X`, `D1`); "bare variable" allowed when introduced as apposition to `something` (`X weighs 300 kg.` = `Something X weighs 300 kg.`). (Construction Rules; Interpretation Rules "Anaphoric Reference by Variables")
- **NP conjunction:** `A man and at least 2 women wait.` creates a plural entity referable as `They`. (Construction Rules)
- **Numbers/arith/strings/sets/lists as NP-like objects:** integers/reals, arithmetic expressions, strings (`"..."`, escaped quotes/backslashes), concatenation `&` (left-associative), sets `{...}`, lists `[...]`. "The ACE parser APE does not evaluate expressions / does not perform concatenations." (Construction Rules)
- **Modification inside NP:** adjectives (positive/comparative/superlative, conjoined by `and`) precede common noun; relative clauses may follow NP/proper name/indefinite pronoun and can be coordinated by `and`/`or`; variables in apposition; genitives: `of`-PP, Saxon genitive `'s`, possessive pronouns (non-reflexive/reflexive: `your/its/his/her/his-her/their`, `your own/...`). Saxon genitive only with a single noun; `of` can take a conjunctive NP. (Construction Rules)

## 4) Verb / VP forms

(Construction Rules "Verb Phrases"; Syntax Report §6)

- **Tense/person restrictions:** declarative/interrogative verbs are 3rd person simple present; imperatives 2nd person. "Passives are built with the past participle..." (Construction Rules)
- **Subcategorization:** intransitive (`wait`), transitive (`enter something`), ditransitive (`give something to somebody` / `give someone something`). (Construction Rules; Syntax Report §6.2)
- **Phrasal/prepositional verbs:** "Phrasal particles and those prepositions that introduce a complement of a transitive verb, must be hyphenated to the verb. Prepositions for the indirect object of ditransitive verbs are not hyphenated..." (Construction Rules; Interpretation Rules give same rule)
- **Copula `be`:** followed by NP, adjective phrase, concatenation of PPs, or query word. Adjective phrase may be intransitive or transitive (transitive adjective takes hyphenated preposition complement, e.g. `fond-of Mary`); intransitive adjectives after copula can be conjoined, transitive cannot. Comparative/superlative with `as ... as` / `more ... than`; object-of-comparison repetition possible (`as fond-of Mary as of Sue`). (Construction Rules)
- **Negated VP:** `does/do not` and `is/are not`. (Construction Rules)
- **Negation-as-failure VP:** `does/do/is/are not provably ...`. (Construction Rules)
- **Modal VP:** possibility `can/cannot/can not/can't`, necessity `must/have to/does not have to`, recommendation `should/should not/shouldn't`, admissibility `may/may not`. (Construction Rules; Syntax Report `Aux`/`AuxRest` enumerates allowed combinations)
- **Coordinated VPs:** coordinated by `and` and by `or` (`John waits and eats a burger.`). (Construction Rules; Syntax Report gives `VPCoord` with and/or/comma-and/comma-or levels)
- **Modifiers:** adverbs and PPs can precede or follow VP (with sentence-subordination exception: modifiers of main verb must occur immediately before the verb; none between main verb and `that`/`to`). Adverbs have positive/comparative/superlative forms. Multiple adverbs must be conjoined by `and`; multiple PPs concatenated; mixed adverb+PP sequences concatenated. (Construction Rules)
- **Passive:** requires `by ...` agent phrase (active/passive semantically equivalent). "A passive sentence always needs an agent denoted by *by ...* ." (Construction Rules examples; Interpretation Rules "Passives")

## 5) Sentence-level coordination / subordination

(Construction Rules "Composite Sentences", "Subordination"; Syntax Report §5)

- **Coordination:** sentences coordinated by `and`, `or`, `,and`, `,or`. "Coordination by *and* and *or* is governed by the standard binding order of logic, i.e. *and* binds stronger than *or*. The coordinators *,and* and *,or* can be used to override the standard binding order." (Construction Rules; same in Nutshell and Interpretation Rules)
- **Local/global quantification:** see §2.
- **Conditional (`if ... then ...`):** subordinates two simple or composite sentences. `If John enters a card then the automated-teller accepts it.` (Construction Rules). Also equivalent to universal quantification in ACE interpretation (`Every customer enters a card.` equivalent to `If there is a customer then the customer enters a card.`). (Interpretation Rules)
- **Logical negation of sentences:** `it is false that ...` / `it is not true that ...` (repeat `that` for coordinated sentences). (Construction Rules)
- **Negation as failure of sentences:** `it is not provable that ...`. (Construction Rules)
- **Modality of sentences:** `it is possible/not possible/necessary/not necessary/recommended/not recommended/admissible/not admissible that ...` (repeat `that` for coordinated sentences). (Construction Rules)
- **Sentence subordination (complement clauses):** transitive verb takes complete sentence object: `A clerk believes that a customer inserts a card.` If main and subordinated sentence share subject, can be reduced to `to`-infinitive: `John wants to insert a card.` (Construction Rules)
- **Relative clauses:** modify immediately preceding noun phrase/proper name/indefinite pronoun; introduced by `who/that/which`; can be coordinated by `and`/`or`; "To express coordination within the relative clause, the relative pronoun *who/that/which* must be repeated." (Construction Rules, Interpretation Rules)
- **`when` / `whenever` / `such that`:** **Not ACE sentence-subordination constructors in ACE 6.7 docs.** `when` appears as a WH adverb/query word (`When does John wait?` / `John waits when?`; syntax report `WhAdverb -> how | where | when`). `whenever` and `such that` do not appear in the ACE 6.7 Construction Rules or Syntax Report fetched. (Construction Rules interrogative section; Syntax Report rules 33/167)
- **Appositions:** variable apposition to noun phrase (`a customer X`) is supported. (Construction Rules)

## 6) How ACE resolves ambiguity (and how tools handle it)

- **Core strategy:** ACE is a controlled subset designed so that sentences have one meaning in ACE; ambiguity is constrained by (a) excluding some ambiguous constructs, (b) deterministic interpretation rules for remaining ones, (c) user rephrasing if assigned interpretation is unwanted. (Nutshell "Constraining Ambiguity"; Interpretation Rules intro)
- **No multiple ACE meanings:** "Each ACE sentence has only one meaning." (Interpretation Rules)
- **Deterministic interpretation rules (examples):**
  - Plurals collective by default; distributive marked by `each of`. (Interpretation Rules)
  - `of`-construct after definite NP interpreted as relation (`a father of John`), not functional; `of` + noun conjunction applies to whole conjunction. (Interpretation Rules)
  - Prepositional phrases modify the verb, not the noun (`A customer {enters a card with a code}.`). (Interpretation Rules)
  - Adverbs: if an adverb can modify preceding or following verb, it modifies the preceding one. (Interpretation Rules)
  - Relative clause modifies immediately preceding noun; repeated relative pronoun for coordination within relative clause. (Interpretation Rules)
  - Coordination binding order: `and > or > ,and > ,or`. (Interpretation Rules; Construction Rules; Nutshell)
  - Scope of subordinated `that`-clauses extends to end of simple sentence; repeat `that` for coordination in scope. `if-then` consequent scope extends to end of coordination. (Interpretation Rules)
  - `a` means existential, not universal. (Interpretation Rules)
  - Quantifier scope follows surface position (principle from syntax report/nutshell): local quantifier scope opens at textual position and extends to end of sentence (or coordinated sentence); global quantifiers fronted for wider scope. (Interpretation Rules "Scopes of Local/Global Quantifiers"; Nutshell "Quantification")
  - Passives = active meaning; passive requires `by ...`. (Interpretation Rules)
  - Anaphora resolution governed by accessibility, recency, specificity, reflexivity; proper names always accessible/same denotation; pronouns/definite NPs/variables have detailed rules; unresolved definite NP interpreted as indefinite introducing new entity. (Interpretation Rules "Anaphora Resolution")
  - Lexical disambiguation defaults: countable-vs-mass overlap prefers countable in some contexts; phrasal/prepositional verbs must be hyphenated; ditransitive reading has precedence in defined overlap case. (Interpretation Rules "Lexicon")
- **APE behavior (tooling).** APE (Attempto Parsing Engine) parses ACE to DRS and can output paraphrase, syntax trees, tokens, DRS (Prolog/XML/pretty/HTML), FOL/PNF/TPTP/RuleML, OWL/SWRL etc. (APE Webservice: https://attempto.ifi.uzh.ch/site/docs/ape_webservice.html; APE Webclient Help: https://attempto.ifi.uzh.ch/site/docs/ape_webclient_help.html). The webclient states: "check that the paraphrase ... reflects your intended interpretation. If it does not, reformulate your sentence" and shows that errors/warnings/unknown-word guesses are reported. (Troubleshooting: https://attempto.ifi.uzh.ch/site/docs/ace_troubleshooting.html; Webclient Help). The fetched docs do **not** document APE returning multiple semantic readings for one accepted ACE sentence; instead ACE semantics is defined as uniquely determined by interpretation rules. APE rejects/flags ungrammatical/unknown-word input and can be configured to guess unknown words (`guess`); unknown words otherwise cause parse failure. (APE Webservice; Webclient Help)

## 7) Vocabulary restrictions

- **Function words (closed, predefined):** determiners, quantifiers, coordinators, negation words, pronouns, query words, modal auxiliaries, copula `be`, Saxon genitive marker `'s`; fixed phrases like `there is ...` and `it is not possible that ...`. "ACE function words and some fixed phrases are predefined and cannot be changed by users." (Construction Rules "Words"; Syntax Report §11 lists function words)
- **Content words (open / lexicalized):** nouns, verbs, adjectives, adverbs, prepositions. Can be simple or hyphenated compounds. (Construction Rules)
- **Lexicon model:** APE has built-in lexicon; users can import user lexicons (Ulex) which take precedence over built-in (Clex), or allow guessing unknown words, or prefix unknown words by class (`n:`, `p:`, `v:`, `a:` as shown in Nutshell). (Nutshell "Vocabulary"; ACE Lexicon Spec: https://attempto.ifi.uzh.ch/site/docs/ace_lexicon.html)
- **Lexicon categories / forms (ACE 6.7 lexicon spec):** adverbs (adv/adv_comp/adv_sup), intransitive adjectives (adj_itr/*), transitive adjectives (adj_tr/* with hyphenated preposition), countable nouns (noun_sg/noun_pl with gender), mass nouns, measurement nouns, proper names, intransitive/transitive/ditransitive verbs, prepositions. (Lexicon Spec)
- **Proper names:** singular/plural, with/without `the`, multiword hyphenated; undefined capitalized word in NP position interpreted as singular proper name with undefined gender. (Construction Rules; Interpretation Rules)
- **`of` genitives / possessives / ownership expressions:** `of`-prepositional phrases, Saxon genitive, possessive pronouns; `has` is a normal transitive verb in examples (`A customer has a card.`) but no special semantic primitive in construction rules beyond verb use; `belongs to` not a special fixed phrase in fetched docs (only appears as normal text possibility? no primary example found). (Construction Rules)
- **NPIs / special fixed items:** `nothing but / nobody but / no ... but`; measurement constructs; arithmetic/strings/sets/lists have lexical/structural forms. (Construction Rules)

## 8) ACE grammar notation / BNF (published form) and top-level categories

- The **ACE 6.7 Syntax Report** is the published grammar/spec of ACE syntax implemented by APE ("specifies the syntax (i.e. the grammar) of ACE that APE implements"). (Documentation index: https://attempto.ifi.uzh.ch/site/docs/documentation.html; Syntax Report: https://attempto.ifi.uzh.ch/site/docs/syntax_report.html)
- **Notation:** abstract grammar rules with feature annotations in square brackets (`+/-` boolean features, named feature values), alternatives with `|`, optional elements in parentheses, gaps indicated by slash (`/` or `/-`), examples shown. Not a plain BNF; it is a feature-grammar/CFG-like presentation. (Syntax Report §1.1)
- **Features used:** `+NOM/-NOM`, `+PRO/-PRO`, `-INF/+INF`, `+COPULA/-COPULA`, `+ITR/+TR/+DITR`, `+BE/-BE`, `+NEG/-NEG`, definiteness/quantification (`+DEF/+EXISTS/+FORALL/-FORALL`), WH (`+Q/+R/+WH/-WH/-Q/-R`), number (`+SG/+MASS/+PL`), person (`+THIRD/+SECOND`), adjective degree (`+POS/+COMP/+SUP`), subordinated sentence marker (`+THAT/-THAT`). (Syntax Report §1.2)
- **Top-level categories / shapes (selected):**
  - `ACEText -> [] | CompleteSentence ACEText`; `CompleteSentence -> Specification | Query | Command`. (§2)
  - `Query -> TopicalisedQuestion '?'`; topicalised question can start with existential question topic / universal topic / plain question. (§3)
  - `YesNoQuestion` via sentence-question (`Is it true/false that SentenceCoord[+THAT]`) or auxiliary-fronted sentence. WH questions via subject WH, fronted NP/PP/adverb with auxiliary and gaps. (§3.2)
  - `Command -> ImperativeSentence '!'; ImperativeSentence -> NPCoord[+NOM,-WH,-NEG,+SECOND] ',' VP[-WH,+INF]`. (§4)
  - `Specification -> SentenceCoord '.'`. Sentence coordination has precedence levels with `,or`, `,and`, `or`, `and` (right-associative at same level) and `that`-marked subordinated sentence coord variant. (§5.1)
  - `TopicalisedSentence -> ExistentialTopic | UniversalTopic SentenceCoord[-THAT] | CompositeSentence | ArithmeticalSentence`. (§5.2)
  - `CompositeSentence -> SentenceInit SentenceCoord[+THAT] | if SentenceCoord[-THAT] then SentenceCoord[-THAT] | Sentence[-WH]`; `ArithmeticalSentence -> Term (op) Term`. (§5.3)
  - VP coordination (`VPCoord`) and `VP` with auxiliaries, modifiers (`VModifiers` adverb/PP ordering), complements (`ComplV` for ITR/TR/DITR/passive/ditransitive variants), copula complement (`APCoord | NPCoord | PP | AdverbCoord[+Q]`), sentential complement (`V[+TR] SentenceCoord[+THAT]`) and control (`V[+TR] to VP[+INF]`). (§6)
  - NP structure: `NPCoord` / `UnmarkedNPCoord` / `NP` / `N'` with specifier, adjectives, noun, optional apposition, optional `of` NPCoord or relative clause coordination; pronouns/proper names/variables/terms as NP; possessive/genitive NP; arithmetic terms/lists/sets/strings. (§7)
  - PP, relative clause coordination/relative clause forms, adjective/adverb phrases, function words, content-word lexical categories. (§8-12)

## 9) Design implications for a unique-parse Lark grammar (no ambiguity, syntax determines meaning)

Goal stated by task: "build a Lark CFG with NO ambiguity — meaning we want a grammar that produces at most one parse tree for any accepted sentence — and skip the semantic pass by making the syntax determine meaning directly (i.e. syntax tree maps straight to assertion semantics)".

### Safe / naturally unambiguous ACE constructions to keep (good candidates)

- **Simple SVO clauses with fixed order** (`NP VP`, declarative). ACE already uses clear structure; easy to map to predicate-argument assertions. (Construction Rules simple sentences)
- **`there is/are` + restricted NP** (no definite/universal/proper-name/number/arith/string/set/list NP after it). This is syntactically explicit existence introduction. (Construction Rules)
- **Explicit determiners with distinct forms:** `a/an/1/one`, `some`, `no`, `every/each`, `the`, numerals, `at least/at most/more than/less than/exactly N`. Keep these as distinct terminals/rules so quantifier meaning is syntactic. (Construction Rules)
- **Copula forms with explicit complement type:** `is a NP`, `is ADJ`, `is PP...`, `is <term/value>`/query forms separated by grammar. (Construction Rules; Syntax Report)
- **Explicit sentence operators:** `if ... then ...`, `it is false that ...`, `it is not true that ...`, `it is not provable that ...`, modal `it is possible/necessary/recommended/admissible that ...` (and negated variants). These encode scope/force syntactically. (Construction Rules)
- **Fronted global quantifiers:** `for every/for each/for all/for each of`, `there is/are ...` topic forms. They make scope order explicit in surface syntax. (Construction Rules; Syntax Report)
- **Relative clauses with mandatory relative pronoun and explicit attachment point** (immediately following modified noun in parse). Keep `that/who/which` obligatory. (Interpretation Rules)
- **Passive only with explicit `by` agent** (ACE already requires). This avoids agentless-passive ambiguity. (Interpretation Rules)
- **Hyphenated phrasal/prepositional verbs and transitive adjectives** (lexical disambiguation by tokenization). (Interpretation Rules / Construction Rules)
- **Variable apposition / explicit anaphor variables** (`A man X ... X ...`) — useful for syntax-direct reference resolution in a constrained fragment.

### Ambiguity hotspots to drop or constrain (for a no-ambiguity Lark CFG)

- **PP attachment (classic):** ACE resolves "PP modifies verb not noun" by interpretation rule, but a naive CFG that allows NP modifiers and VP modifiers will be ambiguous. For unique-parse, *do not* allow arbitrary post-nominal PPs except tightly constrained forms (e.g. `of`-genitive inside NP only, or disallow NP-attaching PPs entirely); keep VP PPs in a fixed position. (ACE ambiguity example: `A customer enters a card with a code.` -> PP attaches to verb by rule.) (Interpretation Rules; Nutshell)
- **Adverb placement / attachment:** ACE allows adverbs before or after VP and has rule "if can modify preceding or following verb then modifies preceding one"; this is semantic/interpretive. For unique parse, fix one or a small set of positions (e.g. only immediately before lexical verb, or only sentence-final) and disallow ambiguous mid-positioning. (Interpretation Rules; Construction Rules)
- **Coordination scope (`and`/`or`):** ACE uses precedence `and > or > ,and > ,or` and comma forms to override. In Lark, encode this as precedence-layered nonterminals (exactly as syntax report does) and *require commas* for override forms; avoid flat ambiguous `expr -> expr and expr | expr or expr`. Also consider restricting coordination to same category and limiting nested mixed coordination. (Interpretation Rules; Syntax Report §5.1)
- **Relative clause attachment:** ACE rule "modifies immediately preceding noun"; in CFG, attach relative clause only inside the noun-phrase rule right after N'/NP head it modifies (no optional attachment at multiple levels). Avoid constructions where a trailing relative could attach to either object or subject. (Interpretation Rules)
- **Quantifier scope ambiguity:** ACE resolves by surface order plus global quantifier topicalization. For syntax-direct meaning, keep surface-order scope deterministic and prefer explicit fronted quantifiers (`for every...`, `there is...`) for non-default scopes; avoid allowing multiple quantifiers in positions where Lark parse is unique but scope-meaning would be unclear without a semantic pass. (Nutshell "Quantification"; Syntax Report)
- **Anaphora/pronoun resolution:** ACE uses recency/specificity/accessibility/reflexivity rules (semantic/discourse). A syntax-only unique-parse grammar can still parse pronouns, but "meaning directly from syntax tree" is not satisfied unless you constrain references. For assertion semantics without semantic pass, prefer explicit variables/appositions and disallow or heavily restrict pronouns/definites. (Interpretation Rules "Anaphora Resolution")
- **`of`-construct / possessive ambiguity:** ACE gives deterministic interpretation for `a dog of Mary and John` (applies to whole conjunction) and notes genitive ambiguities/countable-mass overlap. For unique parse+meaning, restrict `of` to `N of NP` where NP is non-conjoined or require bracketing-like structural constraints (not available in natural text); simpler: allow `of` only with a single proper name/pronoun/definite noun, disallow NP conjunction inside `of` unless explicitly grouped by syntax design (but ACE natural syntax has no parentheses for NP grouping). (Interpretation Rules; Construction Rules)
- **Comparatives/superlatives and "than/as" targets:** comparison targets create extra structure (`richer than Mary`, `as fond-of Mary as of Sue`); they are parseable but meaning is more complex. Drop for minimal assertion subset.
- **Numbers/units/arith/strings/sets/lists/boolean formulas:** ACE includes rich term syntax; APE does not evaluate expressions. For a minimal assertion grammar, keep only simple integers/names as needed, or isolate term grammar with explicit precedence to avoid ambiguity. (Construction Rules)
- **Modal/negation scope with coordination:** ACE requires repeating `that` in coordinated subordinated sentences (`it is false that ... and that ...`) — this is a good disambiguation pattern to keep mandatory. (Construction Rules)
- **Commands/questions:** if the target is "assertional" language, exclude imperative and interrogative forms (they add auxiliary inversion/gaps/WH movement ambiguity risks in grammar design). ACE syntax report shows gap-moving rules (`/NP`, `/PP`, `/Aux`) which are easy to mishandle in CFG form. (Syntax Report §3/§4)
- **Lexical ambiguity (mass/count, adjective/participle):** ACE resolves by rules/lexicon; a Lark grammar over raw tokens needs a lexicon or POS tagging. For syntax-only unique parse, use a fixed/explicit lexicon categories or typed tokens (or require users to mark categories as APE allows prefixes in tooling). (Interpretation Rules; Nutshell)

### Practical subset recommendation (for "minimal assertional English")

- Keep: declarative simple sentences; `there is/are` existential introductions (restricted); `every`/`no`/`some`/`a`/numeric determiners; transitive/intransitive/copula `is a`/`is <adj>`; negation `does not`/`is not`; conditional `if ... then ...`; sentence negation/modality with repeated `that`; relative clauses with explicit pronoun attached to nearest noun only; variable apposition.
- Drop/constrain: VP/NP coordination beyond simple cases (or use precedence-layered syntax with mandatory commas for non-default grouping), PP attachment beyond fixed `in/on/at...` VP modifier position, adverb fronting/multiple adverbs, pronoun anaphora (use variables), ditransitives, comparatives, passives (unless agent is obligatory and structure fixed), questions/commands, mass-noun/count-noun lexical overlap handling unless lexicon is explicit.

## Sources (primary URLs fetched)

- https://attempto.ifi.uzh.ch/site/ (Attempto project home frame)
- https://attempto.ifi.uzh.ch/site/docs/ (documentation frame)
- https://attempto.ifi.uzh.ch/site/docs/documentation.html (Attempto documentation index)
- https://attempto.ifi.uzh.ch/site/docs/ace_nutshell.html (ACE 6.7 in a Nutshell)
- https://attempto.ifi.uzh.ch/site/docs/ace/6.7/ace_constructionrules.html (ACE 6.7 Construction Rules)
- https://attempto.ifi.uzh.ch/site/docs/ace/6.7/ace_interpretationrules.html (ACE 6.7 Interpretation Rules)
- https://attempto.ifi.uzh.ch/site/docs/syntax_report.html (ACE 6.7 Syntax Report)
- https://attempto.ifi.uzh.ch/site/docs/ace_troubleshooting.html (ACE 6.7 Troubleshooting Guide)
- https://attempto.ifi.uzh.ch/site/docs/ace_lexicon.html (ACE 6.7 Lexicon Specification)
- https://attempto.ifi.uzh.ch/site/docs/ape_webservice.html (APE Webservice specification)
- https://attempto.ifi.uzh.ch/site/docs/ape_webclient_help.html (APE Webclient Help)
- https://attempto.ifi.uzh.ch/site/docs/writing_owl_in_ace.html (Writing OWL ontologies in ACE)
- https://attempto.ifi.uzh.ch/site/docs/owlace_constructionrules.html (OWL ACE Construction Rules)
- https://attempto.ifi.uzh.ch/site/pubs/ (publications frame)
- https://attempto.ifi.uzh.ch/site/pubs/publications.html (Attempto publications index)
- https://attempto.ifi.uzh.ch/site/tools/ (tools frame)

Primary but not text-extracted here (referenced by docs):

- https://attempto.ifi.uzh.ch/site/pubs/papers/drs_report_66.pdf (DRS Report 6.6 / ACE 6.6 target DRS language)

Also checked (HTTP 404 on site, so not used as content source):

- https://attempto.ifi.uzh.ch/site/docs/ace/6.7/ace_syntaxreport.html (404)
- https://attempto.ifi.uzh.ch/site/docs/ace/6.7/syntax/ace_syntax.html (404)
- https://attempto.ifi.uzh.ch/site/docs/drs_to_fol.html (404)
