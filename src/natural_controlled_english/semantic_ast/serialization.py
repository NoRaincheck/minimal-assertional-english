"""AST <-> dict serialization."""

from __future__ import annotations

from typing import Any

from . import nodes as n

_REGISTRY = {
    "quantity": n.Quantity,
    "measurement": n.Measurement,
    "attribute": n.Attribute,
    "reference": n.Reference,
    "relationship": n.Relationship,
    "entity": n.Entity,
    "action": n.Action,
    "comparison": n.Comparison,
    "negation": n.Negation,
    "condition": n.Condition,
    "conjunction": n.Conjunction,
    "disjunction": n.Disjunction,
    "alternative": n.Alternative,
    "sequence": n.Sequence,
    "constraint": n.Constraint,
    "sentence": n.Sentence,
    "narrative_sentence": n.NarrativeSentence,
    "document": n.Document,
}


def to_dict(node: Any) -> Any:
    return n.to_dict(node)


def from_dict(data: Any) -> Any:
    if data is None or isinstance(data, (str, int, float, bool)):
        return data
    if isinstance(data, list):
        return [from_dict(item) for item in data]
    if not isinstance(data, dict):
        raise TypeError(f"Unsupported AST payload: {type(data)!r}")
    kind = data.get("type")
    if kind not in _REGISTRY:
        return {k: from_dict(v) for k, v in data.items()}
    cls = _REGISTRY[kind]
    payload = {k: from_dict(v) for k, v in data.items() if k != "type"}
    # normalize common aliases
    if kind == "condition":
        payload = {
            "if_clause": payload.pop("if", payload.get("if_clause")),
            "then_clause": payload.pop("then", payload.get("then_clause")),
            "else_clause": payload.pop("else", payload.get("else_clause")),
        }
    if kind == "entity":
        attrs = payload.get("attributes", ())
        payload["attributes"] = tuple(
            n.Attribute(**a)
            if isinstance(a, dict) and a.get("type") == "attribute"
            else a
            for a in attrs
        )
        payload["relationships"] = tuple(payload.get("relationships", ()))
        payload["modifiers"] = tuple(payload.get("modifiers", ()))
    if kind in {"action"}:
        payload["complements"] = tuple(payload.get("complements", ()))
        payload["modifiers"] = tuple(payload.get("modifiers", ()))
        payload["relationships"] = tuple(payload.get("relationships", ()))
    if kind in {"conjunction", "disjunction", "alternative", "sequence"}:
        payload["items"] = tuple(payload.get("items", ()))
    if kind == "document":
        payload["sentences"] = tuple(payload.get("sentences", ()))
    if kind == "measurement" and isinstance(payload.get("quantity"), dict):
        payload["quantity"] = from_dict(payload["quantity"])
    return cls(**payload)
