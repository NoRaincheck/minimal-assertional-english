"""Parse all three example domains, emit logic and show deterministic inferences."""

from __future__ import annotations

from pathlib import Path

from minimal_assertional_english import (
    DOMAIN_VERBS,
    KnowledgeBase,
    emitter,
    parse_mae,
    verify_round_trip,
)

HERE = Path(__file__).parent

DOMAINS = ("culinary", "dnd", "guardrails")


def main() -> None:
    for domain in DOMAINS:
        text = (HERE / f"{domain}.mae").read_text(encoding="utf-8")
        triples = parse_mae(text, extra_verbs=DOMAIN_VERBS[domain])
        kb = KnowledgeBase(triples)
        print(f"===== {domain.upper()} ({len(triples)} triples) =====")
        print(emitter.emit_json(triples))
        print("--- datalog ---")
        print(emitter.emit_datalog(triples))
        print("--- inferred ---")
        print(emitter.emit_json(kb.infer()))
        print(
            "--- parse/emit round trip:",
            verify_round_trip(text, extra_verbs=DOMAIN_VERBS[domain]),
        )
        print()


if __name__ == "__main__":
    main()
