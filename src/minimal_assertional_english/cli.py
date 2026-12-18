"""Command-line interface for parsing, validation, analysis and rewriting."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from .api import ControlledEnglish
from .lexicon import DOMAIN_VERBS


def _read_text(arg: str | None) -> str:
    if arg is not None:
        return arg
    return sys.stdin.read()


def main(argv: Sequence[str] | None = None) -> None:
    # Backward-compatible mode: `minimal-assertional-english "Text" --json/--datalog/--mae/--infer`
    raw = list(argv) if argv is not None else sys.argv[1:]
    if raw and raw[0] not in {
        "parse",
        "validate",
        "analyze",
        "rewrite",
        "canonicalize",
    }:
        _legacy_main(raw)
        return

    ap = argparse.ArgumentParser(prog="minimal-assertional-english")
    ap.add_argument(
        "command", choices=["parse", "validate", "analyze", "rewrite", "canonicalize"]
    )
    ap.add_argument(
        "text", nargs="?", help="Text to process (reads stdin when omitted)"
    )
    ap.add_argument("--domain", choices=sorted(DOMAIN_VERBS), default="all")
    ap.add_argument(
        "--mode", choices=["natural", "explicit", "canonical"], default="explicit"
    )
    ap.add_argument("--json", action="store_true", help="Emit JSON where applicable")
    args = ap.parse_args(raw)

    text = _read_text(args.text)
    ce = ControlledEnglish(config=_default_config(args.domain))

    if args.command == "parse":
        ast = ce.parse(text)
        print(json.dumps(ast.to_dict(), indent=2))
        return
    if args.command == "validate":
        result = ce.validate(text)
        print(json.dumps(result.to_dict(), indent=2))
        raise SystemExit(0 if result.ok else 1)
    if args.command == "analyze":
        print(json.dumps(ce.analyze(text), indent=2))
        return
    if args.command == "rewrite":
        print(ce.rewrite(text, mode=args.mode))
        return
    if args.command == "canonicalize":
        print(ce.canonicalize(text))
        return


def _default_config(domain: str):
    from .config import ControlledEnglishConfig

    return ControlledEnglishConfig(extra_verbs=tuple(DOMAIN_VERBS[domain]))


def _legacy_main(argv: Sequence[str]) -> None:
    # Preserve old interface used by existing tests/scripts.
    from . import KnowledgeBase, emitter, parse_mae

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
