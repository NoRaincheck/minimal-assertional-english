"""Universal, domain-independent semantic AST nodes."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

Value = str | int | float | bool | None
Modality = Literal["none", "can", "must", "may", "should"]


@dataclass(frozen=True, slots=True)
class SourceSpan:
    start: int
    end: int
    text: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {"start": self.start, "end": self.end, "text": self.text}


@dataclass(frozen=True, slots=True)
class Quantity:
    type: Literal["quantity"] = "quantity"
    value: str | None = None
    exact: str | None = None  # canonical exact representation (Decimal/Fraction/int)
    lower: str | None = None
    upper: str | None = None
    approximate: bool = False
    kind: str = "exact"  # exact|range|approx|at_least|at_most
    raw: str | None = field(default=None, compare=False, repr=False)
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "value": self.value,
            "exact": self.exact,
            "lower": self.lower,
            "upper": self.upper,
            "approximate": self.approximate,
            "kind": self.kind,
        }


@dataclass(frozen=True, slots=True)
class Measurement:
    type: Literal["measurement"] = "measurement"
    quantity: Quantity | None = None
    unit: str | None = None
    dimension: str | None = None
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "quantity": self.quantity.to_dict() if self.quantity else None,
            "unit": self.unit,
            "dimension": self.dimension,
        }


@dataclass(frozen=True, slots=True)
class Attribute:
    type: Literal["attribute"] = "attribute"
    name: str = ""
    value: Value = True
    kind: str = "adjective"
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "name": self.name,
            "value": self.value,
            "kind": self.kind,
        }


@dataclass(frozen=True, slots=True)
class Reference:
    type: Literal["reference"] = "reference"
    name: str = ""
    resolved_id: str | None = None
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {"type": self.type, "name": self.name, "resolved_id": self.resolved_id}


SemanticNode = Any


@dataclass(frozen=True, slots=True)
class Relationship:
    type: Literal["relationship"] = "relationship"
    relation: str = ""
    target: SemanticNode = None
    direction: str = "forward"
    implicit: bool = False
    preposition: str | None = None
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "relation": self.relation,
            "target": to_dict(self.target),
            "direction": self.direction,
            "implicit": self.implicit,
            "preposition": self.preposition,
        }


@dataclass(frozen=True, slots=True)
class Entity:
    type: Literal["entity"] = "entity"
    noun: str = ""
    lemma: str = ""
    number: Literal["singular", "plural", "mass", "unknown"] = "unknown"
    quantifier: str | None = None
    quantity: Quantity | Measurement | None = None
    attributes: tuple[Attribute | str, ...] = ()
    relationships: tuple[Relationship, ...] = ()
    modifiers: tuple[SemanticNode, ...] = ()
    definite: bool = False
    proper: bool = False
    ref_id: str | None = None
    sense: str | None = field(default=None, compare=False, repr=False)
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "noun": self.noun,
            "lemma": self.lemma or self.noun,
            "number": self.number,
            "quantifier": self.quantifier,
            "quantity": to_dict(self.quantity),
            "attributes": [
                a.to_dict() if isinstance(a, Attribute) else a for a in self.attributes
            ],
            "relationships": [r.to_dict() for r in self.relationships],
            "modifiers": [to_dict(m) for m in self.modifiers],
            "definite": self.definite,
            "proper": self.proper,
            "ref_id": self.ref_id,
        }


@dataclass(frozen=True, slots=True)
class Action:
    type: Literal["action"] = "action"
    verb: str = ""
    lemma: str = ""
    subject: SemanticNode = None
    object: SemanticNode = None
    indirect_object: SemanticNode = None
    complements: tuple[SemanticNode, ...] = ()
    modifiers: tuple[SemanticNode, ...] = ()
    relationships: tuple[Relationship, ...] = ()
    negated: bool = False
    modality: Modality = "none"
    tense: str | None = None
    voice: str = "active"
    mood: str = "declarative"
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "verb": self.verb,
            "lemma": self.lemma or self.verb,
            "subject": to_dict(self.subject),
            "object": to_dict(self.object),
            "indirect_object": to_dict(self.indirect_object),
            "complements": [to_dict(c) for c in self.complements],
            "modifiers": [to_dict(m) for m in self.modifiers],
            "relationships": [r.to_dict() for r in self.relationships],
            "negated": self.negated,
            "modality": self.modality,
            "tense": self.tense,
            "voice": self.voice,
            "mood": self.mood,
        }


@dataclass(frozen=True, slots=True)
class Comparison:
    type: Literal["comparison"] = "comparison"
    operator: str = ""
    left: SemanticNode = None
    right: SemanticNode = None
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "operator": self.operator,
            "left": to_dict(self.left),
            "right": to_dict(self.right),
        }


@dataclass(frozen=True, slots=True)
class Negation:
    type: Literal["negation"] = "negation"
    scope: SemanticNode = None
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {"type": self.type, "scope": to_dict(self.scope)}


@dataclass(frozen=True, slots=True)
class Condition:
    type: Literal["condition"] = "condition"
    if_clause: SemanticNode = None
    then_clause: SemanticNode = None
    else_clause: SemanticNode = None
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "if": to_dict(self.if_clause),
            "then": to_dict(self.then_clause),
            "else": to_dict(self.else_clause),
        }


@dataclass(frozen=True, slots=True)
class Conjunction:
    type: Literal["conjunction"] = "conjunction"
    items: tuple[SemanticNode, ...] = ()
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {"type": self.type, "items": [to_dict(i) for i in self.items]}


@dataclass(frozen=True, slots=True)
class Disjunction:
    type: Literal["disjunction"] = "disjunction"
    items: tuple[SemanticNode, ...] = ()
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {"type": self.type, "items": [to_dict(i) for i in self.items]}


@dataclass(frozen=True, slots=True)
class Alternative:
    type: Literal["alternative"] = "alternative"
    items: tuple[SemanticNode, ...] = ()
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {"type": self.type, "items": [to_dict(i) for i in self.items]}


@dataclass(frozen=True, slots=True)
class Sequence:
    type: Literal["sequence"] = "sequence"
    items: tuple[SemanticNode, ...] = ()
    ordered: bool = True
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "items": [to_dict(i) for i in self.items],
            "ordered": self.ordered,
        }


@dataclass(frozen=True, slots=True)
class Constraint:
    type: Literal["constraint"] = "constraint"
    name: str = ""
    value: SemanticNode = None
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {"type": self.type, "name": self.name, "value": to_dict(self.value)}


@dataclass(frozen=True, slots=True)
class Sentence:
    type: Literal["sentence"] = "sentence"
    node: SemanticNode = None
    mood: str = "declarative"
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {"type": self.type, "node": to_dict(self.node), "mood": self.mood}


@dataclass(frozen=True, slots=True)
class NarrativeSentence:
    """A discourse-preserving NCE sentence."""

    type: Literal["narrative_sentence"] = "narrative_sentence"
    surface: str = ""
    kind: str = "narration"
    speaker: str | None = None
    addressee: str | None = None
    sources: tuple[str, ...] = ()
    references: tuple[str, ...] = ()
    resolved_references: tuple[tuple[str, str], ...] = ()
    features: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "surface": self.surface,
            "kind": self.kind,
            "speaker": self.speaker,
            "addressee": self.addressee,
            "sources": list(self.sources),
            "references": list(self.references),
            "resolved_references": [list(item) for item in self.resolved_references],
            "features": list(self.features),
        }


@dataclass(frozen=True, slots=True)
class Document:
    type: Literal["document"] = "document"
    sentences: tuple[SemanticNode, ...] = ()
    span: SourceSpan | None = field(default=None, compare=False, repr=False)

    def to_dict(self) -> dict[str, Any]:
        return {"type": self.type, "sentences": [to_dict(s) for s in self.sentences]}


def to_dict(node: Any) -> Any:
    if node is None or isinstance(node, (str, int, float, bool)):
        return node
    if hasattr(node, "to_dict"):
        return node.to_dict()
    if isinstance(node, tuple):
        return [to_dict(item) for item in node]
    if isinstance(node, list):
        return [to_dict(item) for item in node]
    if isinstance(node, dict):
        return {k: to_dict(v) for k, v in node.items()}
    raise TypeError(f"Unsupported AST node: {type(node)!r}")
