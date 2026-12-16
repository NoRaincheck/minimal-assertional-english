"""Intermediate representation for Minimal Assertional English.

The transformer maps a *unique* Lark parse tree directly onto these immutable
nodes. There is no discourse/DRS pass: quantifiers, negation, modality and
connectives are explicit in the syntax tree and are carried as fields here.
"""

from __future__ import annotations

from dataclasses import dataclass, field

Exists = "exists"
Forall = "forall"
No = "no"


@dataclass(frozen=True, slots=True)
class Constant:
    """A proper noun: an individual with a canonical lowercase name."""

    name: str


@dataclass(frozen=True, slots=True)
class RelativeRef:
    """The entity denoted by the noun phrase a relative clause attaches to."""

    marker: str = "rel"


@dataclass(frozen=True, slots=True)
class RelativeClause:
    """A restrictive modifier: ``word+ which/who/that verb_chain``."""

    pronoun: str
    clause: Triple


@dataclass(frozen=True, slots=True)
class QuantifiedNoun:
    """A quantified noun: exists (a/an/some), forall (every) or no."""

    quantifier: str
    noun: str
    source_quantifier: str | None = field(default=None, compare=False, repr=False)
    quantity: int | float | None = None
    adjectives: tuple[str, ...] = ()
    of: Node | None = None
    with_: tuple[Node, ...] = ()
    relative: tuple[RelativeClause, ...] = ()


@dataclass(frozen=True, slots=True)
class NounPhrase:
    """A bare/common noun phrase, optionally quantified by a number."""

    noun: str
    quantity: int | float | None = None
    adjectives: tuple[str, ...] = ()
    of: Node | None = None
    with_: tuple[Node, ...] = ()
    determiner: str | None = None
    relative: tuple[RelativeClause, ...] = ()


# A copula attribute is an open-class lowercase word (noun or adjective) or phrase.
Node = Constant | QuantifiedNoun | NounPhrase | RelativeRef | str
SubjectNode = Constant | QuantifiedNoun | NounPhrase | RelativeRef


@dataclass(frozen=True, slots=True)
class Predicate:
    """Syntactic predicate before a subject is attached.

    ``kind`` is ``"verb"``, ``"is"`` or ``"are"``. Copulas fill ``attribute``;
    other predicates fill ``verb`` and optionally ``object``/``complement``.
    """

    kind: str
    verb: str | None = None
    object: Node | None = None
    attribute: Node | None = None
    complement: Statement | None = None
    negated: bool = False
    modal: str | None = None
    adverb: str | None = None


@dataclass(frozen=True, slots=True)
class Triple:
    """One atomic assertional clause. object is None for intransitive verbs."""

    subject: SubjectNode
    predicate: str
    object: Node | None
    negated: bool = False
    modal: str | None = None
    adverb: str | None = None
    complement: Statement | None = None


@dataclass(frozen=True, slots=True)
class Connective:
    """A homogeneous ``and``/``or`` coordination of statements."""

    op: str
    parts: tuple[Statement, ...]

    @staticmethod
    def make(op: str, parts: tuple[Statement, ...] | list[Statement]) -> Statement:
        """Build a connective, flattening nested nodes with the same operator."""
        flat: list[Statement] = []
        for part in parts:
            if isinstance(part, Connective) and part.op == op:
                flat.extend(part.parts)
            else:
                flat.append(part)
        if len(flat) == 1:
            return flat[0]
        return Connective(op, tuple(flat))


@dataclass(frozen=True, slots=True)
class Conditional:
    """An ``if ... then ...`` statement."""

    antecedent: Statement
    consequent: Statement


@dataclass(frozen=True, slots=True)
class Item:
    """A bare noun-phrase/prose item (e.g. "1 cup of rice")."""

    phrase: Node


@dataclass(frozen=True, slots=True)
class Imperative:
    """An imperative/action statement (e.g. "Grab 3 karma tokens.")."""

    predicate: str
    object: Node | None = None
    subject: Node | None = None


Statement = Triple | Connective | Conditional | Item | Imperative


def is_quantified(node: Node | None) -> bool:
    return isinstance(node, QuantifiedNoun)


def to_triples(statements: list[Statement]) -> list[Triple]:
    """Lower statements to triples for graph/Datalog-style consumers.

    Connectives and conditionals keep their richer AST; this deterministic
    view keeps their constituent assertions and invents no new facts.
    """
    out: list[Triple] = []
    for stmt in statements:
        if isinstance(stmt, Triple):
            out.append(stmt)
        elif isinstance(stmt, Connective):
            for part in stmt.parts:
                if isinstance(
                    part, (Triple, Connective, Conditional, Item, Imperative)
                ):
                    out.extend(to_triples([part]))
        elif isinstance(stmt, Conditional):
            out.extend(to_triples([stmt.antecedent]))
            out.extend(to_triples([stmt.consequent]))
        elif isinstance(stmt, Item):
            subject: SubjectNode = (
                stmt.phrase
                if isinstance(
                    stmt.phrase, (Constant, QuantifiedNoun, NounPhrase, RelativeRef)
                )
                else Constant("item")
            )
            out.append(Triple(subject, "is", "item"))
        elif isinstance(stmt, Imperative):
            raw_subject = (
                stmt.subject if stmt.subject is not None else Constant("command")
            )
            subject = (
                raw_subject
                if isinstance(
                    raw_subject, (Constant, QuantifiedNoun, NounPhrase, RelativeRef)
                )
                else Constant("command")
            )
            out.append(Triple(subject, stmt.predicate, stmt.object))
    return out
