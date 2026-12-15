"""Intermediate representation for Minimal Assertional English."""

from __future__ import annotations

from dataclasses import dataclass, field

Exists = "exists"
Forall = "forall"


@dataclass(frozen=True, slots=True)
class Constant:
    """A proper noun: an individual with a canonical lowercase name."""

    name: str


@dataclass(frozen=True, slots=True)
class QuantifiedNoun:
    """A quantified noun: exists (a/an/some) or forall (every)."""

    quantifier: str
    noun: str
    source_quantifier: str | None = field(default=None, compare=False, repr=False)


# A copula attribute is an open-class lowercase word (noun or adjective).
Node = Constant | QuantifiedNoun | str
SubjectNode = Constant | QuantifiedNoun


@dataclass(frozen=True, slots=True)
class Triple:
    """One atomic MAE assertion. object is None for intransitive verbs."""

    subject: SubjectNode
    predicate: str
    object: Node | None


def is_quantified(node: Node | None) -> bool:
    return isinstance(node, QuantifiedNoun)
