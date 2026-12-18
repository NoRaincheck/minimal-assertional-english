"""Parse the example NCE domains and show structured output."""

from __future__ import annotations

import json
from pathlib import Path

from natural_controlled_english import (
    DOMAIN_VERBS,
    ControlledEnglish,
    KnowledgeBase,
    emitter,
    parse_nce,
    parse_statements,
    verify_nce_round_trip,
)

HERE = Path(__file__).parent

EXAMPLES = [
    ("core", "core.nce", ()),
    ("complex", "complex.nce", ()),
    ("culinary", "culinary.nce", DOMAIN_VERBS["culinary"]),
    ("dnd", "dnd.nce", DOMAIN_VERBS["dnd"]),
    ("guardrails", "guardrails.nce", DOMAIN_VERBS["guardrails"]),
    ("pride-and-prejudice", "pride-and-prejudice-chapter1.nce", ()),
]


def main() -> None:
    for domain, name, extra_verbs in EXAMPLES:
        text = (HERE / name).read_text(encoding="utf-8")
        if domain == "pride-and-prejudice":
            # Literary NCE is a document-level mode, not the assertion
            # grammar used by the domain examples.
            document = ControlledEnglish().parse(text)
            print(
                f"===== {domain.upper()} ({len(document.sentences)} paragraphs) ====="
            )
            print(json.dumps(document.to_dict(), indent=2))
            print()
            continue
        statements = parse_statements(text, extra_verbs=extra_verbs)
        triples = parse_nce(text, extra_verbs=extra_verbs)
        kb = KnowledgeBase(triples)
        print(
            f"===== {domain.upper()} ({len(statements)} statements / {len(triples)} triples) ====="
        )
        print(emitter.emit_nce(statements))
        print("--- json ---")
        print(emitter.emit_json(triples))
        print("--- datalog ---")
        print(emitter.emit_datalog(triples))
        print("--- inferred ---")
        print(emitter.emit_json(kb.infer()))
        print("--- round trip:", verify_nce_round_trip(text, extra_verbs=extra_verbs))
        print()


if __name__ == "__main__":
    main()
