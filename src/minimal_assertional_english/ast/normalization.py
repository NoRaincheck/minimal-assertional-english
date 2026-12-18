"""Canonical AST normalization and semantic deduplication."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

from .nodes import (
    Action,
    Attribute,
    Conjunction,
    Disjunction,
    Document,
    Entity,
    Quantity,
    Relationship,
    Sentence,
    Sequence,
)


def _norm_text(value: str | None) -> str | None:
    if value is None:
        return None
    return " ".join(value.strip().lower().split())


def normalize(node: Any) -> Any:
    if node is None or isinstance(node, (str, int, float, bool)):
        return node.lower().strip() if isinstance(node, str) else node
    if isinstance(node, Document):
        sentences = tuple(normalize(s) for s in node.sentences)
        return Document(sentences=dedupe(sentences))
    if isinstance(node, Sentence):
        return Sentence(node=normalize(node.node), mood=node.mood)
    if isinstance(node, Entity):
        attrs = []
        for a in node.attributes:
            if isinstance(a, Attribute):
                attrs.append(
                    Attribute(name=_norm_text(a.name) or "", value=a.value, kind=a.kind)
                )
            elif isinstance(a, str):
                attrs.append(_norm_text(a) or "")
        rels = tuple(sorted((normalize(r) for r in node.relationships), key=repr))
        mods = tuple(normalize(m) for m in node.modifiers)
        noun = _norm_text(node.noun) or ""
        return Entity(
            noun=noun,
            lemma=_norm_text(node.lemma) or noun,
            number=node.number,
            quantifier=_norm_text(node.quantifier),
            quantity=normalize(node.quantity),
            attributes=tuple(sorted(attrs, key=repr)),
            relationships=rels,
            modifiers=mods,
            definite=node.definite,
            proper=node.proper,
            ref_id=node.ref_id,
            sense=node.sense,
        )
    if isinstance(node, Relationship):
        return Relationship(
            relation=_norm_text(node.relation) or "",
            target=normalize(node.target),
            direction=node.direction,
            implicit=node.implicit,
            preposition=_norm_text(node.preposition),
        )
    if isinstance(node, Action):
        rels = tuple(sorted((normalize(r) for r in node.relationships), key=repr))
        return Action(
            verb=_norm_text(node.verb) or "",
            lemma=_norm_text(node.lemma) or (_norm_text(node.verb) or ""),
            subject=normalize(node.subject),
            object=normalize(node.object),
            indirect_object=normalize(node.indirect_object),
            complements=tuple(normalize(c) for c in node.complements),
            modifiers=tuple(normalize(m) for m in node.modifiers),
            relationships=rels,
            negated=node.negated,
            modality=node.modality,
            tense=node.tense,
            voice=node.voice,
            mood=node.mood,
        )
    if isinstance(node, Quantity):
        return Quantity(
            value=_norm_text(node.value),
            exact=_norm_text(node.exact) or _norm_text(node.value),
            lower=_norm_text(node.lower),
            upper=_norm_text(node.upper),
            approximate=node.approximate,
            kind=node.kind,
        )
    if isinstance(node, (Conjunction, Disjunction, Sequence)):
        items = tuple(normalize(i) for i in node.items)
        # conjunction/disjunction are commutative in this semantic layer only when unordered by design
        if isinstance(node, (Conjunction, Disjunction)):
            items = tuple(sorted(items, key=repr))
        return replace(node, items=items)
    # generic dataclass fallback
    if hasattr(node, "__dataclass_fields__"):
        changes = {}
        for name in node.__dataclass_fields__:
            if name == "span" or name in {"raw", "source_quantifier", "sense"}:
                continue
            val = getattr(node, name)
            if isinstance(val, tuple):
                changes[name] = tuple(normalize(v) for v in val)
            elif isinstance(val, list):
                changes[name] = [normalize(v) for v in val]
            else:
                changes[name] = normalize(val)
        try:
            return replace(node, **changes)
        except TypeError:
            return node
    return node


def dedupe(items: tuple[Any, ...] | list[Any]) -> tuple[Any, ...]:
    seen: list[Any] = []
    for item in items:
        if item not in seen:
            seen.append(item)
    return tuple(seen)


def normalize_document(node: Any) -> Any:
    return normalize(node)
