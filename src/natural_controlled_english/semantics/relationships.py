"""Semantic relationship registry and deterministic resolution."""

from __future__ import annotations

from dataclasses import dataclass

from ..errors import RelationshipAmbiguityError


@dataclass(frozen=True, slots=True)
class RelationDef:
    id: str
    explicit_forms: tuple[str, ...]
    implicit_forms: tuple[str, ...]
    source_kinds: tuple[str, ...] = ("action", "entity")
    target_kinds: tuple[str, ...] = ("entity", "measurement", "quantity")
    canonical_form: str = "{relation} {target}"
    preposition_bias: tuple[str, ...] = ()


RELATIONSHIPS: tuple[RelationDef, ...] = (
    RelationDef(
        "instrument",
        ("using", "by means of"),
        ("with",),
        ("action",),
        ("entity",),
        "using {target}",
        ("with",),
    ),
    RelationDef(
        "possession",
        ("carrying",),
        ("with",),
        ("entity",),
        ("entity",),
        "carrying {target}",
        ("with",),
    ),
    RelationDef(
        "ownership", ("owned by",), (), ("entity",), ("entity",), "owned by {target}"
    ),
    RelationDef(
        "contents",
        ("containing",),
        ("with", "of"),
        ("entity",),
        ("entity", "quantity", "measurement"),
        "containing {target}",
        ("with", "of"),
    ),
    RelationDef(
        "composition",
        ("consisting of",),
        ("of",),
        ("entity",),
        ("entity",),
        "consisting of {target}",
        ("of",),
    ),
    RelationDef(
        "combination",
        ("combined with", "together with"),
        ("with",),
        ("entity", "action"),
        ("entity",),
        "combined with {target}",
        ("with",),
    ),
    RelationDef(
        "accompaniment",
        ("accompanied by",),
        ("with",),
        ("action", "entity"),
        ("entity",),
        "accompanied by {target}",
        ("with",),
    ),
    RelationDef(
        "material",
        ("made of",),
        ("of",),
        ("entity",),
        ("entity",),
        "made of {target}",
        ("of",),
    ),
    RelationDef(
        "origin",
        ("originating from",),
        ("from",),
        ("entity", "action"),
        ("entity",),
        "originating from {target}",
        ("from",),
    ),
    RelationDef(
        "source",
        ("obtained from",),
        ("from",),
        ("entity", "action"),
        ("entity",),
        "obtained from {target}",
        ("from",),
    ),
    RelationDef(
        "destination",
        ("travelling to",),
        ("to",),
        ("action", "entity"),
        ("entity",),
        "travelling to {target}",
        ("to",),
    ),
    RelationDef(
        "location",
        ("located at",),
        ("at", "in", "on"),
        ("entity", "action"),
        ("entity",),
        "located at {target}",
        ("at", "in", "on"),
    ),
    RelationDef(
        "containment",
        ("located within",),
        ("in", "within"),
        ("entity",),
        ("entity",),
        "located within {target}",
        ("in", "within"),
    ),
    RelationDef(
        "protection",
        ("guarded by",),
        ("by",),
        ("entity",),
        ("entity",),
        "guarded by {target}",
        ("by",),
    ),
    RelationDef(
        "cause",
        ("because of",),
        ("because of",),
        ("action",),
        ("entity", "action"),
        "because of {target}",
    ),
    RelationDef(
        "purpose",
        ("in order to",),
        ("to",),
        ("action",),
        ("action",),
        "in order to {target}",
        ("to",),
    ),
    RelationDef(
        "duration",
        ("for a duration of",),
        ("for",),
        ("action",),
        ("measurement", "quantity"),
        "for a duration of {target}",
        ("for",),
    ),
    RelationDef(
        "termination",
        ("until",),
        ("until",),
        ("action",),
        ("action", "entity", "measurement"),
        "until {target}",
        ("until",),
    ),
    RelationDef(
        "precedence",
        ("before",),
        ("before",),
        ("action", "sentence"),
        ("action", "sentence"),
        "before {target}",
        ("before",),
    ),
    RelationDef(
        "succession",
        ("after",),
        ("after",),
        ("action", "sentence"),
        ("action", "sentence"),
        "after {target}",
        ("after",),
    ),
    RelationDef(
        "sequence",
        ("followed by",),
        (),
        ("action", "entity"),
        ("action", "entity"),
        "followed by {target}",
    ),
    RelationDef(
        "exclusion",
        ("excluding",),
        ("without",),
        ("entity", "action"),
        ("entity",),
        "excluding {target}",
        ("without",),
    ),
    RelationDef(
        "exception",
        ("except",),
        ("except",),
        ("entity", "action"),
        ("entity",),
        "except {target}",
        ("except",),
    ),
    RelationDef(
        "comparison_gt",
        ("greater than",),
        (),
        ("quantity", "measurement"),
        ("quantity", "measurement"),
        "greater than {target}",
    ),
    RelationDef(
        "comparison_lt",
        ("less than",),
        (),
        ("quantity", "measurement"),
        ("quantity", "measurement"),
        "less than {target}",
    ),
)

_BY_ID = {r.id: r for r in RELATIONSHIPS}
_EXPLICIT = {form: r for r in RELATIONSHIPS for form in r.explicit_forms}


def relation_for_explicit(marker: str) -> RelationDef | None:
    return _EXPLICIT.get(" ".join(marker.lower().split()))


def _source_kind(source: object) -> str:
    name = type(source).__name__.lower()
    if "action" in name or "triple" in name or "imperative" in name:
        return "action"
    if "quantity" in name:
        return "quantity"
    if "measurement" in name:
        return "measurement"
    return "entity"


def _target_kind(target: object) -> str:
    name = type(target).__name__.lower()
    if "measurement" in name:
        return "measurement"
    if "quantity" in name:
        return "quantity"
    if "action" in name or "triple" in name:
        return "action"
    return "entity"


def candidates_for_preposition(
    preposition: str, *, source: object, target: object
) -> list[RelationDef]:
    prep = preposition.lower()
    source_kind = _source_kind(source)
    target_kind = _target_kind(target)
    out: list[RelationDef] = []
    for rel in RELATIONSHIPS:
        if prep not in rel.implicit_forms:
            continue
        if source_kind not in rel.source_kinds:
            continue
        if target_kind not in rel.target_kinds and "entity" not in rel.target_kinds:
            continue
        out.append(rel)
    return out


def resolve_relationship(
    preposition: str,
    *,
    source: object,
    target: object,
    text: str | None = None,
) -> RelationDef:
    """Resolve an implicit relationship deterministically or raise ambiguity.

    This is intentionally conservative: when multiple relations remain possible,
    we fail explicitly rather than guessing.
    """
    candidates = candidates_for_preposition(preposition, source=source, target=target)
    if not candidates:
        # Deterministic fallback for unknown/unmodeled prepositions: preserve as generic relation.
        return RelationDef(
            preposition.lower(),
            (),
            (preposition.lower(),),
            (_source_kind(source),),
            (_target_kind(target),),
            f"{preposition.lower()} {{target}}",
            (preposition.lower(),),
        )

    # Narrow by simple deterministic heuristics based on typed targets/sources.
    target_kind = _target_kind(target)
    source_kind = _source_kind(source)
    narrowed = candidates
    if preposition.lower() == "for" and target_kind in {"quantity", "measurement"}:
        narrowed = [r for r in candidates if r.id == "duration"]
    elif preposition.lower() == "by" and source_kind == "entity":
        narrowed = [r for r in candidates if r.id == "protection"]
    elif preposition.lower() == "by" and source_kind == "action":
        narrowed = [r for r in candidates if r.id in {"instrument", "protection"}]
    elif preposition.lower() == "with" and target_kind in {"quantity", "measurement"}:
        narrowed = [r for r in candidates if r.id == "contents"]
    elif preposition.lower() == "with" and source_kind == "action":
        narrowed = [
            r
            for r in candidates
            if r.id in {"instrument", "combination", "accompaniment"}
        ]
    elif preposition.lower() == "with" and source_kind == "entity":
        narrowed = [
            r
            for r in candidates
            if r.id in {"possession", "contents", "accompaniment", "combination"}
        ]
    elif preposition.lower() == "of" and target_kind in {
        "quantity",
        "measurement",
        "entity",
    }:
        narrowed = [
            r for r in candidates if r.id in {"composition", "contents", "material"}
        ]
    elif preposition.lower() in {"in", "within", "at", "on"}:
        narrowed = [r for r in candidates if r.id in {"containment", "location"}]

    # Final deterministic picks for common unambiguous cases.
    if (
        len(narrowed) > 1
        and preposition.lower() == "with"
        and source_kind == "action"
        and target_kind == "entity"
    ):
        # Action + concrete tool-like noun phrase is usually instrument; still ambiguous in general.
        # Only auto-pick instrument when target is a plain entity and source is action and no other explicit cue exists.
        # keep ambiguous
        pass
    if len(narrowed) > 1 and preposition.lower() == "of":
        # "cup of rice" style composition/content is represented explicitly as noun-of in syntax.
        narrowed = [narrowed[0]]

    if len(narrowed) == 1:
        return narrowed[0]

    # If all narrowed candidates map to same canonical relation id family, collapse.
    ids = {r.id for r in narrowed}
    if len(ids) == 1:
        return narrowed[0]

    raise RelationshipAmbiguityError(
        f"Ambiguous relationship for preposition '{preposition}'.",
        text=text,
        expression=preposition,
        candidates=[
            {
                "relationship": r.id,
                "rewrite": r.canonical_form.format(target="{target}"),
            }
            for r in narrowed
        ],
    )
