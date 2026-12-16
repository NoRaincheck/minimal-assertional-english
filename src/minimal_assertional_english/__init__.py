"""Minimal Assertional English: a deterministic, atomic, flat-scope parser."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from .agent import AgentResult, build_prompt, extract_mae, run_agentic_extraction
from .emitters import MAEEmitter, emitter, verify_round_trip
from .errors import (
    AmbiguityError,
    AnaphoraError,
    FlatScopeError,
    InvalidVerbError,
    InvalidWordError,
    MAEError,
    MAESyntaxError,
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
    MAEParser,
    assert_unambiguous,
    count_parses,
    parse_mae,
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
    "FlatScopeError",
    "Imperative",
    "InvalidVerbError",
    "InvalidWordError",
    "Item",
    "KnowledgeBase",
    "MAEEmitter",
    "MAEError",
    "MAEParser",
    "MAESyntaxError",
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
    "extract_mae",
    "parse_mae",
    "parse_statements",
    "parse_tree",
    "run_agentic_extraction",
    "to_triples",
    "verify_round_trip",
]


def main(argv: Sequence[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Parse Minimal Assertional English")
    ap.add_argument("text", nargs="?", help="MAE text (reads stdin when omitted)")
    ap.add_argument("--domain", choices=sorted(DOMAIN_VERBS), default="all")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--json", action="store_true", help="emit SPO JSON")
    group.add_argument("--datalog", action="store_true", help="emit Datalog facts")
    group.add_argument("--mae", action="store_true", help="emit canonical MAE")
    group.add_argument("--infer", action="store_true", help="emit inferred facts")
    args = ap.parse_args(argv)

    text = args.text if args.text is not None else sys.stdin.read()
    triples = parse_mae(text, extra_verbs=DOMAIN_VERBS[args.domain])
    if args.datalog:
        print(emitter.emit_datalog(triples))
    elif args.mae:
        print(emitter.emit_mae(triples))
    elif args.infer:
        print(emitter.emit_json(KnowledgeBase(triples).infer()))
    else:
        print(emitter.emit_json(triples))


if __name__ == "__main__":
    main()
