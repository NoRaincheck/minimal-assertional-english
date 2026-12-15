"""Closed-class verb lexicons, open-class notes, and the LLM system prompt."""

from __future__ import annotations

# PLAN.md's base dictionary.
DEFAULT_VERBS: tuple[str, ...] = (
    "see",
    "like",
    "own",
    "chase",
    "know",
    "feed",
    "walk",
    "wait",
    "bark",
    "sleep",
)

# Domain extensions. MAE keeps verbs closed per *pipeline*, so each domain
# supplies its own finite list instead of letting an LLM invent synonyms.
CULINARY_VERBS: tuple[str, ...] = (
    "mix",
    "add",
    "chop",
    "heat",
    "stir",
    "bake",
    "measure",
    "combine",
    "serve",
    "boil",
)

DND_VERBS: tuple[str, ...] = (
    "attack",
    "hit",
    "guard",
    "open",
    "enter",
    "hide",
    "find",
    "take",
    "kill",
    "heal",
    "cast",
    "rescue",
    "block",
)

GUARDRAIL_VERBS: tuple[str, ...] = (
    "follow",
    "avoid",
    "refuse",
    "answer",
    "include",
    "explain",
    "protect",
    "obey",
    "mention",
    "reveal",
    "store",
)

# Words MAE refuses to interpret. Rejecting them is the alternative to
# building agreement/anaphora/scope features into the CFG.
PRONOUNS: frozenset[str] = frozenset(
    {
        "i",
        "me",
        "my",
        "mine",
        "myself",
        "you",
        "your",
        "yours",
        "yourself",
        "he",
        "him",
        "his",
        "himself",
        "she",
        "her",
        "hers",
        "herself",
        "it",
        "its",
        "itself",
        "we",
        "us",
        "our",
        "ours",
        "ourselves",
        "they",
        "them",
        "their",
        "theirs",
        "themselves",
        "this",
        "that",
        "these",
        "those",
        "who",
        "whom",
        "whose",
        "which",
        "what",
        "where",
        "when",
        "one",
        "ones",
        "someone",
        "somebody",
        "something",
        "anyone",
        "anybody",
    }
)

NON_MAE_COPULAS: frozenset[str] = frozenset(
    {"am", "are", "was", "were", "be", "been", "being"}
)

IRREGULAR_PLURALS: frozenset[str] = frozenset(
    {"men", "women", "children", "people", "feet", "teeth", "mice", "geese", "oxen"}
)

# Singular nouns that happen to end in -s/-es; they are not ambiguous plurals.
SINGULAR_S_NOUNS: frozenset[str] = frozenset(
    {
        "address",
        "business",
        "chess",
        "class",
        "glass",
        "boss",
        "pass",
        "process",
        "success",
        "access",
        "mass",
        "gas",
        "campus",
        "status",
        "virus",
        "focus",
        "bonus",
        "analysis",
        "basis",
        "crisis",
        "thesis",
        "hypothesis",
        "synopsis",
        "series",
        "species",
        "news",
    }
)

DOMAIN_VERBS: dict[str, tuple[str, ...]] = {
    "default": (),
    "culinary": CULINARY_VERBS,
    "dnd": DND_VERBS,
    "guardrails": GUARDRAIL_VERBS,
    "all": CULINARY_VERBS + DND_VERBS + GUARDRAIL_VERBS,
}

SYSTEM_PROMPT = """You are a data extraction engine. Translate messy user input into Minimal Assertional English (MAE).

MAE RULES:
1. One fact per sentence; every sentence ends with a period.
2. No pronouns and no cross-sentence context (no "he"/"it"/"they"). Reuse an Identifier (X1, X2, Entity42) to refer to something again.
3. Use only verbs from the supplied closed dictionary, and only third-person present form ("sees", not "see" or "walked"). MAE subjects are singular; agreement violations are rejected.
4. Use singular nouns only ("dog", not "dogs"). A bare plural noun is ambiguous and is rejected.
5. A sentence has at most one quantifier (a/an/some/every). Never combine a quantified subject with a quantified object: rewrite "Every man sees a dog" as "Every man sees X1. X1 is a dog."
6. Proper nouns and identifiers start uppercase; common nouns, adjectives and verbs are lowercase.
7. Shapes: "[Subject] [verb] [Object].", "[Subject] [verb].", "[Subject] is [Attribute]."
8. Copula attributes may be a bare lowercase word or a quantified noun ("Fido is a dog."). The only copula is "is".

Example input: "John has a dog named Fido. The dog is happy and it chases cats."
Example output:
John owns Fido.
Fido is a dog.
Fido is happy.
Fido chases X1.
X1 is a cat.
"""
