"""Natural Controlled English: a deterministic, atomic, flat-scope parser."""

from __future__ import annotations

from collections.abc import Sequence

from .agent import AgentResult, build_prompt, extract_nce, run_agentic_extraction
from .api import ControlledEnglish
from .emitters import NCEEmitter, emitter, verify_nce_round_trip
from .errors import (
    AmbiguityError,
    AnaphoraError,
    FlatScopeError,
    InvalidVerbError,
    InvalidWordError,
    NCEError,
    NCESyntaxError,
    ScopeAmbiguityError,
    VariableError,
    WordNetUnavailableError,
)
from .lexicon import (
    CULINARY_VERBS,
    DEFAULT_VERBS,
    DND_VERBS,
    DOMAIN_VERBS,
    GUARDRAIL_VERBS,
    SYSTEM_PROMPT,
    TABLETOP_VERBS,
)
from .nodes import (
    Conditional,
    Connective,
    Constant,
    Imperative,
    Item,
    NounPhrase,
    Predicate,
    QuantifiedNoun,
    RelativeClause,
    RelativeRef,
    Statement,
    Triple,
    to_triples,
)
from .parser import (
    NCEParser,
    assert_unambiguous,
    count_parses,
    parse_nce,
    parse_statements,
    parse_tree,
)
from .query import KnowledgeBase

__all__ = [
    "CULINARY_VERBS",
    "DEFAULT_VERBS",
    "DND_VERBS",
    "DOMAIN_VERBS",
    "GUARDRAIL_VERBS",
    "SYSTEM_PROMPT",
    "TABLETOP_VERBS",
    "AgentResult",
    "AmbiguityError",
    "AnaphoraError",
    "Conditional",
    "Connective",
    "Constant",
    "ControlledEnglish",
    "FlatScopeError",
    "Imperative",
    "InvalidVerbError",
    "InvalidWordError",
    "Item",
    "KnowledgeBase",
    "NCEEmitter",
    "NCEError",
    "NCEParser",
    "NCESyntaxError",
    "NounPhrase",
    "Predicate",
    "QuantifiedNoun",
    "RelativeClause",
    "RelativeRef",
    "ScopeAmbiguityError",
    "Statement",
    "Triple",
    "VariableError",
    "WordNetUnavailableError",
    "assert_unambiguous",
    "build_prompt",
    "count_parses",
    "emitter",
    "extract_nce",
    "parse_nce",
    "parse_statements",
    "parse_tree",
    "run_agentic_extraction",
    "to_triples",
    "verify_nce_round_trip",
]


def main(argv: Sequence[str] | None = None) -> None:
    from .cli import main as cli_main

    cli_main(argv)


if __name__ == "__main__":
    main()
