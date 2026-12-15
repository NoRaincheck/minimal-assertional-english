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

# Pronouns are rejected because MAE has no anaphora resolution.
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
2. No pronouns and no variables. Use a Proper Noun (Fido, Server1) to refer to the same named entity in other sentences.
3. Quantified nouns such as "a dog" and "every dog" are one-shot; use a Proper Noun when the entity needs another assertion.
4. Use only base-form English verbs from this supplied closed dictionary: see, like, own, chase, know, feed, walk, bark, sleep, wait. For example, write "see", not "sees" or "walked".
5. Lowercase nouns and attributes must appear in Open English WordNet 2025+; plural nouns are allowed.
6. Do not enforce singular/plural agreement.
7. A sentence has at most one quantifier. Never combine a quantified subject with a quantified object: rewrite "Every man see some dog" using a Proper Noun, for example "Every man see Fido. Fido is a dog."
8. Proper Nouns start uppercase; common nouns, adjectives and verbs are lowercase.
9. Shapes: "[Subject] [base-form verb] [Object].", "[Subject] [base-form verb].", "[Subject] is/are [Attribute]."
10. Copula attributes may be a bare lowercase word or a quantified noun ("Fido is a dog."). "Is" and "are" are accepted without number-agreement checks.

Example input: "John has a dog named Fido. The dog is happy and it chases cats."
Example output:
John own Fido.
Fido is a dog.
Fido is happy.
Fido chase some cat.
"""
