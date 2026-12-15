"""Emitter output and parse -> emit -> parse round trips."""

from __future__ import annotations

import json

from minimal_assertional_english import (
    DOMAIN_VERBS,
    emitter,
    parse_mae,
    verify_round_trip,
)


def test_emit_triples() -> None:
    triples = parse_mae("John sees a dog. Entity1 is happy.")
    assert emitter.emit_triples(triples) == [
        {
            "subject": "const:john",
            "predicate": "see",
            "object": "exists:dog",
        },
        {
            "subject": "var:Entity1",
            "predicate": "is",
            "object": "attr:happy",
        },
    ]


def test_emit_json_is_valid_json() -> None:
    records = json.loads(emitter.emit_json(parse_mae("John likes Fido.")))
    assert records == [
        {"subject": "const:john", "predicate": "like", "object": "const:fido"}
    ]


def test_emit_datalog() -> None:
    output = emitter.emit_datalog(parse_mae("Every man walks. John sees a dog."))
    assert "walk(Q1)." in output
    assert "man(Q1). % forall man" in output
    assert "sees" not in output  # predicates are normalized to base form
    assert "see(c_john, Q2)." in output


def test_emit_mae_round_trip() -> None:
    text = "John sees a dog. Every man walks. Entity1 is happy. Fido is a dog."
    assert verify_round_trip(text)
    emitted = emitter.emit_mae(parse_mae(text))
    assert len(emitted.splitlines()) == 4
    assert parse_mae(emitted) == parse_mae(text)
    assert emitted.startswith("John sees a dog.\nEvery man walks.")


def test_domain_round_trips() -> None:
    samples = {
        "default": "John sees Fido.",
        "culinary": "Chef mixes I1.",
        "dnd": "Hero1 attacks Goblin1.",
        "guardrails": "Assistant follows Policy1.",
        "all": "Hero1 attacks Goblin1.",
    }
    for domain, verbs in DOMAIN_VERBS.items():
        assert verify_round_trip(samples[domain], extra_verbs=verbs)
