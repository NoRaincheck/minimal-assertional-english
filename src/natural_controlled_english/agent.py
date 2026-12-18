"""Phase 4 integration: deterministic retry loop around an LLM extractor."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field

from .errors import (
    AnaphoraError,
    InvalidVerbError,
    InvalidWordError,
    NCEError,
    ScopeAmbiguityError,
    VariableError,
)
from .lexicon import SYSTEM_PROMPT
from .nodes import Triple
from .parser import parse_nce

LLM = Callable[[str], str]

# Words that never occur in NCE; used to tell prose from a rejected assertion.
_PROSE_MARKERS = frozenset(
    {
        "the",
        "that",
        "this",
        "these",
        "those",
        "with",
        "from",
        "because",
        "and",
        "but",
        "was",
        "were",
        "have",
        "has",
        "had",
        "will",
        "would",
        "could",
        "should",
        "named",
    }
)
_FEEDBACK_ERRORS = (
    AnaphoraError,
    InvalidVerbError,
    InvalidWordError,
    ScopeAmbiguityError,
    VariableError,
)


@dataclass(frozen=True, slots=True)
class AgentResult:
    triples: tuple[Triple, ...]
    nce: str
    attempts: int
    errors: tuple[str, ...] = field(default_factory=tuple)


def extract_nce(raw: str, *, extra_verbs: Iterable[str] = ()) -> str:
    """Keep NCE sentences from an LLM reply, stripping prose and fences.

    A sentence is kept when it parses, or when it hits a semantic failure that
    the LLM can fix (verbs, variables, anaphora, scope). Pure prose is dropped.
    """
    kept: list[str] = []
    cleaned = "\n".join(
        line for line in raw.splitlines() if not line.strip().startswith(("```", "#"))
    )
    for stripped in (s.strip() for s in re.split(r"(?<=\.)\s+|\n+", cleaned)):
        if not stripped.endswith("."):
            continue
        if _PROSE_MARKERS.intersection(re.findall(r"[a-z]+", stripped.lower())):
            continue
        try:
            parse_nce(stripped, extra_verbs=extra_verbs)
        except _FEEDBACK_ERRORS:
            kept.append(stripped)
        except NCEError:
            continue
        else:
            kept.append(stripped)
    return "\n".join(kept)


def build_prompt(
    user_input: str,
    errors: tuple[str, ...],
    *,
    extra_verbs: Iterable[str] = (),
) -> str:
    prompt = SYSTEM_PROMPT
    domain_verbs = sorted(set(extra_verbs))
    if domain_verbs:
        prompt += "\nAdditional allowed domain verbs: " + ", ".join(domain_verbs) + "."
    if errors:
        prompt += "\nThe previous output was rejected:\n" + "\n".join(
            f"- {error}" for error in errors
        )
        prompt += "\nReturn corrected NCE only."
    return f"{prompt}\n\nUSER INPUT:\n{user_input}\n\nNCE OUTPUT:"


def run_agentic_extraction(
    user_input: str,
    llm: LLM,
    *,
    extra_verbs: Iterable[str] = (),
    max_attempts: int = 3,
) -> AgentResult:
    """Call llm(prompt), parse its NCE, and feed failures back for a retry.

    The LLM is injected, so the retry logic itself is fully deterministic and
    unit-testable without network access.
    """
    if max_attempts < 1:
        msg = "max_attempts must be at least 1"
        raise ValueError(msg)
    verbs = tuple(extra_verbs)
    errors: list[str] = []
    last_nce = ""
    for attempt in range(1, max_attempts + 1):
        last_nce = extract_nce(
            llm(build_prompt(user_input, tuple(errors), extra_verbs=verbs)),
            extra_verbs=verbs,
        )
        try:
            triples = parse_nce(last_nce, extra_verbs=verbs)
        except NCEError as exc:
            errors.append(str(exc))
            continue
        return AgentResult(tuple(triples), last_nce, attempt, tuple(errors))
    msg = f"LLM failed to produce valid NCE after {max_attempts} attempts: {errors[-1]}"
    raise NCEError(msg)
