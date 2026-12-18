"""Parse the example MAE domains and show structured output."""

from __future__ import annotations

from pathlib import Path

from minimal_assertional_english import (
    DOMAIN_VERBS,
    KnowledgeBase,
    emitter,
    parse_mae,
    parse_statements,
    verify_round_trip,
)

HERE = Path(__file__).parent

EXAMPLES = [
    ("core", "core.mae", ()),
    ("complex", "complex.mae", ()),
    ("culinary", "culinary.mae", DOMAIN_VERBS["culinary"]),
    ("dnd", "dnd.mae", DOMAIN_VERBS["dnd"]),
    ("guardrails", "guardrails.mae", DOMAIN_VERBS["guardrails"]),
    ("pride-and-prejudice", "pride-and-prejudice.mae", ()),
]


def main() -> None:
    for domain, name, extra_verbs in EXAMPLES:
        text = (HERE / name).read_text(encoding="utf-8")
        statements = parse_statements(text, extra_verbs=extra_verbs)
        triples = parse_mae(text, extra_verbs=extra_verbs)
        kb = KnowledgeBase(triples)
        print(
            f"===== {domain.upper()} ({len(statements)} statements / {len(triples)} triples) ====="
        )
        print(emitter.emit_mae(statements))
        print("--- json ---")
        print(emitter.emit_json(triples))
        print("--- datalog ---")
        print(emitter.emit_datalog(triples))
        print("--- inferred ---")
        print(emitter.emit_json(kb.infer()))
        print("--- round trip:", verify_round_trip(text, extra_verbs=extra_verbs))
        print()


if __name__ == "__main__":
    main()
