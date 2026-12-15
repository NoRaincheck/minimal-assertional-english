"""Intermediate representation for Minimal Assertional English."""

from __future__ import annotations

from dataclasses import dataclass

Exists = "exists"
Forall = "forall"


@dataclass(frozen=True, slots=True)
class Constant:
    """A proper noun: an individual with a canonical lowercase name."""

    name: str


@dataclass(frozen=True, slots=True)
class Variable:
    """An identifier such as X1 or Entity42, used for cross-sentence reference."""

    name: str


@dataclass(frozen=True, slots=True)
class QuantifiedNoun:
    """A quantified noun: exists (a/an/some) or forall (every)."""

    quantifier: str
    noun: str


# A copula attribute is an open-class lowercase word (noun or adjective).
Node = Constant | Variable | QuantifiedNoun | str
SubjectNode = Constant | Variable | QuantifiedNoun


@dataclass(frozen=True, slots=True)
class Triple:
    """One atomic MAE assertion. object is None for intransitive verbs."""

    subject: SubjectNode
    predicate: str
    object: Node | None


def is_quantified(node: Node | None) -> bool:
    return isinstance(node, QuantifiedNoun)
