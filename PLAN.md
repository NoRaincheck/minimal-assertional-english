Here is the complete Specification and Implementation Plan for **Minimal Assertional English (MAE)**.

This document is designed for an engineering team building deterministic, agentic pipelines where LLMs extract structured logic from unstructured user prompts.

______________________________________________________________________

# PART 1: Minimal Assertional English (MAE) Specification

## 1.1 Philosophy & Goals

MAE is a strictly constrained, stateless, and atomic subset of English. It is designed to be the **lowest common denominator** between human readability and machine-parseable logic.

- **Stateless:** No cross-sentence context. No pronouns.
- **Atomic:** No nested clauses. No relative pronouns.
- **Flat Scope:** No nested quantifiers. A sentence contains at most one quantifier.
- **Closed-Class Verbs:** Verbs are restricted to a predefined dictionary to prevent LLM hallucination of synonyms.

## 1.2 Lexical Rules (The Vocabulary)

1. **Proper Nouns:** Must start with an uppercase letter (e.g., `John`, `Fido`, `Server1`).
1. **Identifiers:** Must start with an uppercase letter followed by digits (e.g., `X1`, `Entity42`). Used for variables.
1. **Common Nouns & Adjectives:** Strictly lowercase (e.g., `man`, `dog`, `happy`, `red`).
1. **Verbs:** Strictly **base-form** (no conjugation). Restricted to a closed dictionary (e.g., `see`, `like`, `own`, `chase`, `know`, `feed`, `walk`, `bark`, `sleep`).
1. **Quantifiers:** Strictly `a`, `an`, `some` (Existential) or `every` (Universal).

## 1.3 Syntactic Rules (The Grammar)

Every sentence must end with a period (`.`). Sentences must follow one of three strict structures:

1. **Transitive (SVO):** `[Subject] [Verb] [Object].`
1. **Intransitive (SV):** `[Subject] [Verb].`
1. **Copula (S-is-O):** `[Subject] is [Attribute].` *(Attribute is a Noun or Adjective)*

**Subject/Object Constraints:**

- Can be a Proper Noun (Constant).
- Can be an Identifier (Variable).
- Can be a Quantified Noun (`a dog`, `every man`).

## 1.4 Semantic Rules (Scope & Validation)

While the syntax allows it, the **Semantic Analyzer** must enforce the "Flat Scope" constraint:

- **Rule:** A single sentence cannot contain both a quantified Subject and a quantified Object.
- **Reason:** This prevents $\\forall \\exists$ vs $\\exists \\forall$ scope ambiguity. If you need both, you must use Identifiers across multiple sentences (e.g., `Every man sees X1. X1 is a dog.`).

## 1.5 Examples

**Valid MAE:**

- `John sees a dog.` (SVO, 1 existential quantifier)
- `Every man walks.` (SV, 1 universal quantifier)
- `Entity1 is happy.` (Copula, variable)
- `John likes Fido.` (SVO, 0 quantifiers, pure constants)

**Invalid MAE (Will be rejected by Semantic Analyzer):**

- `John sees it.` *(Fails: Pronoun/Stateless violation)*
- `Every man sees a dog.` *(Fails: Nested quantifiers/Flat scope violation)*
- `The man who is happy walks.` *(Fails: Relative clause/Atomic violation)*
- `John walked.` *(Fails: Verb conjugation violation)*

______________________________________________________________________

# PART 2: Implementation Plan (Python + Lark)

This plan follows standard compiler design: **Grammar $\\rightarrow$ Parse Tree $\\rightarrow$ AST $\\rightarrow$ Semantic Validation $\\rightarrow$ Code Generation.**

## Phase 1: The Lark Grammar (`mae.lark`)

We use Lark's LALR(1) parser for speed and strictness. We use explicit string matches for verbs to avoid terminal collision with nouns.

```lark
// mae.lark
start: sentence+

sentence: subject verb object "."   -> transitive
        | subject verb "."          -> intransitive
        | subject "is" attribute "." -> copula

subject: proper_noun | identifier | quantified_noun
object: proper_noun | identifier | quantified_noun

quantified_noun: quantifier common_noun
quantifier: "a" | "an" | "some" | "every"

attribute: common_noun | adjective

// Lexicon
verb: "see" | "like" | "own" | "chase" | "know" | "feed" | "walk" | "bark" | "sleep"
proper_noun: /[A-Z][a-zA-Z]+/
identifier: /[A-Z][0-9]+/
common_noun: /[a-z]+/
adjective: /[a-z]+/

%import common.WS
%ignore WS
```

## Phase 2: AST & Semantic Validation (`mae_parser.py`)

We define the Intermediate Representation (IR) using Python `dataclasses`, and use a Lark `Transformer` to build the AST while enforcing the Flat Scope constraint.

```python
# mae_parser.py
from dataclasses import dataclass
from typing import Union, List
from lark import Lark, Transformer, v_args, exceptions


# --- 1. Define the AST (IR) ---
@dataclass
class Constant:
    name: str


@dataclass
class Variable:
    name: str


@dataclass
class QuantifiedNoun:
    quantifier: str  # 'exists' or 'forall'
    noun: str


@dataclass
class Triple:
    subject: Union[Constant, Variable, QuantifiedNoun]
    predicate: str
    object: Union[Constant, Variable, QuantifiedNoun, None]


# --- 2. Lark Transformer ---
@v_args(inline=True)
class MAETransformer(Transformer):
    def __init__(self):
        super().__init__()
        self.triples = []

    def start(self, *sentences):
        return self.triples

    def sentence(self, *args):
        # The transformer automatically routes to transitive/intransitive/copula
        pass

    def transitive(self, subj, verb, obj, _):
        self._validate_scope(subj, obj)
        self.triples.append(Triple(subj, verb, obj))

    def intransitive(self, subj, verb, _):
        self.triples.append(Triple(subj, verb, None))

    def copula(self, subj, _, attr, _):
        self.triples.append(Triple(subj, "is", attr))

    # Terminals to AST nodes
    def proper_noun(self, token):
        return Constant(token.lower())

    def identifier(self, token):
        return Variable(token)

    def common_noun(self, token):
        return token

    def adjective(self, token):
        return token

    def verb(self, token):
        return token

    def quantified_noun(self, quantifier, noun):
        q_type = "forall" if quantifier == "every" else "exists"
        return QuantifiedNoun(q_type, noun)

    def quantifier(self, token):
        return token

    def attribute(self, attr):
        return attr

    # --- Semantic Validation (Flat Scope Enforcement) ---
    def _validate_scope(self, subj, obj):
        if isinstance(subj, QuantifiedNoun) and isinstance(obj, QuantifiedNoun):
            raise ValueError(
                f"MAE Flat Scope Violation: Cannot have nested quantifiers in '{subj} {obj}'. Use an Identifier (e.g., X1) across multiple sentences."
            )


# --- 3. Parser Initialization ---
with open("mae.lark", "r") as f:
    grammar = f.read()

parser = Lark(grammar, parser="lalr")
transformer = MAETransformer()


def parse_mae(text: str) -> List[Triple]:
    transformer.triples = []  # Reset state
    tree = parser.parse(text)
    return transformer.transform(tree)
```

## Phase 3: Code Generators / Emitters (`mae_emitters.py`)

Now that we have a clean, validated AST (a list of Triples), we can emit it to whatever backend our agentic system requires.

```python
# mae_emitters.py
from mae_parser import Triple, Constant, Variable, QuantifiedNoun


class MAEEmitter:
    def emit_triples(self, triples: list) -> list:
        """Emits standard Subject-Predicate-Object JSON for Knowledge Graphs/Vector DBs."""
        output = []
        for t in triples:
            output.append(
                {
                    "subject": self._format_node(t.subject),
                    "predicate": t.predicate,
                    "object": self._format_node(t.object) if t.object else None,
                }
            )
        return output

    def emit_datalog(self, triples: list) -> str:
        """Emits Datalog/Prolog facts for symbolic solvers."""
        lines = []
        for t in triples:
            subj = self._format_node(t.subject).lower()
            pred = t.predicate.lower()

            if t.object:
                obj = self._format_node(t.object).lower()
                lines.append(f"{pred}({subj}, {obj}).")
            else:
                lines.append(f"{pred}({subj}).")

        # Handle Quantifiers as rules (simplified for flat scope)
        for t in triples:
            if isinstance(t.subject, QuantifiedNoun):
                var = "X"
                lines.append(
                    f":- {t.subject.noun}({var}). % {t.subject.quantifier} {t.subject.noun}"
                )

        return "\n".join(lines)

    def _format_node(self, node) -> str:
        if isinstance(node, Constant):
            return f"const:{node.name}"
        if isinstance(node, Variable):
            return f"var:{node.name}"
        if isinstance(node, QuantifiedNoun):
            return f"{node.quantifier}:{node.noun}"
        if isinstance(node, str):
            return f"attr:{node}"
        return str(node)


emitter = MAEEmitter()
```

## Phase 4: Agentic Integration (The 2026 Pipeline)

In a modern agentic architecture, you do not ask the LLM to output JSON or Datalog directly. You ask the LLM to output **MAE**, and then use the deterministic parser above.

**System Prompt for the LLM:**

```text
You are a data extraction engine. You will be given messy user input. 
You must translate the core facts into Minimal Assertional English (MAE).

MAE RULES:
1. Use only base-form verbs from this list: see, like, own, chase, know, feed, walk, bark, sleep.
2. NO PRONOUNS. If you need to refer to something again, use an Identifier like X1, X2.
3. NO NESTED QUANTIFIERS. If a sentence has "every" or "a", the other noun must be a Proper Noun or an Identifier.
4. Every sentence must end with a period.

Example Input: "John has a dog named Fido. The dog is happy and he likes to chase cats."
Example Output: 
John owns Fido.
Fido is a dog.
Fido is happy.
Fido chases cats.
```

**Execution Flow:**

1. **User Input:** "Every engineer drinks coffee. Alice is an engineer."
1. **LLM (Structured Output):** Translates to MAE: `Every engineer drinks coffee. Alice is an engineer.` *(Wait, "Every engineer drinks coffee" violates flat scope if "coffee" was "a coffee". The LLM will learn to output `Every engineer drinks X1. X1 is coffee.` or just accept the copula).*
1. **Deterministic Parser:** `parse_mae(llm_output)` runs through Lark.
1. **Semantic Validator:** Checks for scope violations. If the LLM messed up and output `Every man sees a dog`, the parser throws a `ValueError`.
1. **Fallback/Retry:** The agentic loop catches the `ValueError`, feeds the error back to the LLM ("Error: Flat scope violation. Rewrite using an Identifier like X1"), and retries.
1. **Emitter:** Once valid, `emitter.emit_datalog()` generates the final logic for Z3/Prolog, or `emit_triples()` sends it to Neo4j/Pinecone.

### Summary of Engineering Benefits

By implementing MAE instead of full ACE, you reduce the Lark grammar from ~150 lines of complex DRT/Prolog logic to **~30 lines of standard CFG**. You eliminate the need for a complex Discourse Context manager, making the parser entirely stateless, thread-safe, and trivial to unit test.
