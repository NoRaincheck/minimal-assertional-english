"""Emitter output and parse -> emit -> parse round trips."""

from __future__ import annotations

import json

from natural_controlled_english import (
    DOMAIN_VERBS,
    emitter,
    parse_nce,
    verify_nce_round_trip,
)


def test_emit_triples() -> None:
    triples = parse_nce("John see a dog. Server1 is happy.")
    assert emitter.emit_triples(triples) == [
        {
            "subject": "const:john",
            "predicate": "see",
            "object": "exists:dog",
        },
        {
            "subject": "const:server1",
            "predicate": "is",
            "object": "attr:happy",
        },
    ]


def test_emit_json_is_valid_json() -> None:
    records = json.loads(emitter.emit_json(parse_nce("John like Fido.")))
    assert records == [
        {"subject": "const:john", "predicate": "like", "object": "const:fido"}
    ]


def test_emit_datalog() -> None:
    output = emitter.emit_datalog(parse_nce("Every man walk. John see a dog."))
    assert "walk(Q1)." in output
    assert "man(Q1). % forall man" in output
    assert "sees" not in output
    assert "see(c_john, Q2)." in output


def test_emit_nce_round_trip() -> None:
    text = "John see a dog. Every man walk. Server1 is happy. Fido is a dog."
    assert verify_nce_round_trip(text)
    emitted = emitter.emit_nce(parse_nce(text))
    assert len(emitted.splitlines()) == 4
    assert parse_nce(emitted) == parse_nce(text)
    assert emitted.startswith("John see a dog.\nEvery man walk.")


def test_emit_nce_preserves_copula_form_without_agreement_checks() -> None:
    text = "Every dogs are happy."
    assert verify_nce_round_trip(text)
    assert emitter.emit_nce(parse_nce(text)) == text


def test_domain_round_trips() -> None:
    samples = {
        "default": "John see Fido.",
        "culinary": "Chef mix Ingredient1.",
        "dnd": "Hero1 attack Goblin1.",
        "tabletop": "Alex choose Trait1.",
        "guardrails": "Assistant follow Policy1.",
        "all": "Hero1 attack Goblin1.",
    }
    for domain, verbs in DOMAIN_VERBS.items():
        assert verify_nce_round_trip(samples[domain], extra_verbs=verbs)
