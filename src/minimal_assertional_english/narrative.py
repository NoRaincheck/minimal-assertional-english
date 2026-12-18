"""Discourse-preserving front end for the natural NCE chapter subset."""

from __future__ import annotations

import re

from .ast import nodes as ast

_NAME = r"(?:Mr|Mrs|Miss|Lady|Sir)\.? [A-Z][a-z]+|[A-Z][a-z]+"
_NAMES = re.compile(_NAME)
_PRONOUNS = re.compile(
    r"\b(?:I|you|he|she|him|her|they|them|it|this|that|these|those|my|your|our|their|his|hers|its|we|us)\b",
    re.IGNORECASE,
)


def _clean_name(name: str) -> str:
    return re.sub(r"\.$", "", name).strip()


def _metadata(surface: str, previous_speaker: str | None) -> ast.NarrativeSentence:
    quoted = '"' in surface
    question = "?" in surface
    exclamation = "!" in surface
    kind = "dialogue" if quoted else "narration"
    if question:
        kind = "question"
    elif exclamation:
        kind = "exclamation" if quoted else "narration"

    speaker = None
    report = re.search(
        rf"\b(?P<name>{_NAME})\s+(?:replied|asked|said|returned|cried|insisted|answered|observed|promised|remarked)\b",
        surface,
    )
    if report:
        speaker = _clean_name(report.group("name"))
    elif quoted and previous_speaker:
        speaker = previous_speaker

    sources = tuple(
        dict.fromkeys(_clean_name(m.group(0)) for m in _NAMES.finditer(surface))
    )
    references = tuple(
        dict.fromkeys(m.group(0).lower() for m in _PRONOUNS.finditer(surface))
    )
    features: list[str] = []
    lowered = surface.lower()
    for marker, feature in (
        ("according to", "attribution"),
        ("because", "cause"),
        ("in order to", "purpose"),
        ("before", "temporal_deadline"),
        ("whenever", "habitual_condition"),
        ("even if", "counterfactual"),
        ("so ", "degree"),
        ("must ", "obligation"),
        ("may ", "permission"),
        ("likely", "epistemic_probability"),
        ("promise", "commitment"),
    ):
        if marker in lowered:
            features.append(feature)
    return ast.NarrativeSentence(
        surface=surface,
        kind=kind,
        speaker=speaker,
        sources=sources,
        references=references,
        features=tuple(features),
    )


def parse_narrative(text: str) -> ast.Document:
    paragraphs = [
        " ".join(line.strip() for line in block.splitlines()).strip()
        for block in re.split(r"\n\s*\n", text.strip())
        if block.strip() and not block.lstrip().startswith("#")
    ]
    sentences: list[ast.NarrativeSentence] = []
    speaker: str | None = None
    for paragraph in paragraphs:
        item = _metadata(paragraph, speaker)
        if item.speaker:
            speaker = item.speaker
        sentences.append(item)
    return ast.Document(sentences=tuple(sentences))


def looks_like_literary_nce(text: str) -> bool:
    stripped = text.strip()
    return (
        len(stripped) > 180
        and "\n\n" in stripped
        and bool(re.search(r"[\"?]", stripped))
    )
