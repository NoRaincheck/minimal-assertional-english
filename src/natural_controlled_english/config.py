"""Configuration and resource limits for controlled English processing."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class Limits:
    max_input_chars: int = 20_000
    max_parse_trees: int = 64
    max_interpretations: int = 64
    max_depth: int = 64
    max_nodes: int = 10_000


@dataclass(frozen=True, slots=True)
class ControlledEnglishConfig:
    extensions: tuple[str, ...] = ()
    limits: Limits = field(default_factory=Limits)
    # Domain verbs extend the declarative NCE lexicon.
    extra_verbs: tuple[str, ...] = ()
    # NCE is strict by default. Literary mode enables discourse-friendly input.
    allow_pronouns: bool = False
    allow_definite_article: bool = False
    allow_open_verbs: bool = False
    mode: str = "nce"  # "nce" or "literary"


DEFAULT_CONFIG = ControlledEnglishConfig()
