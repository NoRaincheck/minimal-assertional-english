"""Realistic multi-domain inputs: recipe, D&D playthrough, LLM guardrails."""

from __future__ import annotations

from pathlib import Path

import pytest

from minimal_assertional_english import DOMAIN_VERBS, KnowledgeBase, emitter, parse_mae

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


@pytest.mark.parametrize("domain", ["culinary", "dnd", "guardrails"])
def test_example_files_parse_with_domain_lexicon(domain: str) -> None:
    text = (EXAMPLES / f"{domain}.mae").read_text()
    triples = parse_mae(text, extra_verbs=DOMAIN_VERBS[domain])
    assert len(triples) >= 10
    assert all(t.predicate for t in triples)


def test_recipe_ingredients_and_steps() -> None:
    text = (EXAMPLES / "culinary.mae").read_text()
    kb = KnowledgeBase(parse_mae(text, extra_verbs=DOMAIN_VERBS["culinary"]))
    assert kb.ask(subject="const:ingredient1", predicate="is")
    assert kb.ask(subject="const:ingredient1", predicate="is", object="flour")
    assert emitter.format_node(kb.ask(predicate="mix")[0].object) == "const:ingredient1"
    assert (
        emitter.format_node(kb.ask(predicate="heat")[0].object) == "const:ingredient3"
    )
    assert "const:chef" in kb.entities()


def test_dnd_playthrough_inferences() -> None:
    text = (EXAMPLES / "dnd.mae").read_text()
    kb = KnowledgeBase(parse_mae(text, extra_verbs=DOMAIN_VERBS["dnd"]))
    assert emitter.format_node(kb.ask(predicate="attack")[0].subject) == "const:hero1"
    inferred = kb.infer()
    assert {"subject": "const:hero1", "predicate": "is", "object": "attr:brave"} in [
        {
            "subject": emitter.format_node(t.subject),
            "predicate": t.predicate,
            "object": emitter.format_node(t.object) if t.object else None,
        }
        for t in inferred
    ]
    assert any(
        t.predicate == "guard" and emitter.format_node(t.subject) == "const:goblin1"
        for t in inferred
    )
    # Inference is sound: no existential fact is conjured for "some"/"a".
    assert not any(t.predicate == "bake" for t in inferred)


def test_guardrail_inference() -> None:
    text = (EXAMPLES / "guardrails.mae").read_text()
    kb = KnowledgeBase(parse_mae(text, extra_verbs=DOMAIN_VERBS["guardrails"]))
    assert any(
        emitter.format_node(t.subject) == "const:answer2" and t.object == "helpful"
        for t in kb.infer()
    )
    assert kb.ask(subject="const:assistant", predicate="avoid")
    assert kb.ask(predicate="follow")


def test_knowledge_base_ask_accepts_node_and_plain_names() -> None:
    kb = KnowledgeBase(parse_mae("John like Fido."))
    assert kb.ask(subject="const:john") == kb.ask(subject="john")
    assert kb.ask(object="const:fido") == kb.ask(object="fido")
