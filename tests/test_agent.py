"""Phase 4 agentic retry loop with a fake, deterministic LLM."""

from __future__ import annotations

import pytest

from minimal_assertional_english import (
    Constant,
    MAEError,
    QuantifiedNoun,
    Triple,
    extract_mae,
    run_agentic_extraction,
)


def test_extract_mae_strips_markdown_and_prose() -> None:
    raw = """Here is the extraction:
```mae
John see a dog.
Fido is happy.
```
Hope that helps.
"""
    assert extract_mae(raw) == "John see a dog.\nFido is happy."


def test_extract_mae_keeps_plural_copula_sentences() -> None:
    assert extract_mae("Every dogs are happy.") == "Every dogs are happy."


def test_agent_retries_after_flat_scope_violation() -> None:
    replies = [
        "Every man see a dog.",
        "Sorry. Every man see Fido. Fido is a dog.",
    ]
    prompts: list[str] = []

    def fake_llm(prompt: str) -> str:
        prompts.append(prompt)
        return replies[len(prompts) - 1]

    result = run_agentic_extraction("Every man see a dog.", fake_llm)
    assert result.attempts == 2
    assert len(result.errors) == 1
    assert "Flat Scope Violation" in result.errors[0]
    assert result.triples == (
        Triple(QuantifiedNoun("forall", "man"), "see", Constant("fido")),
        Triple(Constant("fido"), "is", QuantifiedNoun("exists", "dog")),
    )
    assert "previous output was rejected" in prompts[1]
    assert "Flat Scope Violation" in prompts[1]


def test_agent_succeeds_first_try() -> None:
    result = run_agentic_extraction("John like Fido.", lambda _: "John like Fido.")
    assert result.attempts == 1
    assert result.errors == ()
    assert result.mae == "John like Fido."


def test_agent_prompt_includes_configured_domain_verbs() -> None:
    prompts: list[str] = []

    def fake_llm(prompt: str) -> str:
        prompts.append(prompt)
        return "Chef mix Ingredient1."

    run_agentic_extraction("Chef mixes an ingredient.", fake_llm, extra_verbs=("mix",))
    assert "Additional allowed domain verbs: mix." in prompts[0]


def test_agent_feeds_back_verb_and_anaphora_failures() -> None:
    replies = [
        "John waits.",
        "A man wait. He is happy.",
        "John wait. Fido is happy.",
    ]
    prompts: list[str] = []

    def fake_llm(prompt: str) -> str:
        prompts.append(prompt)
        return replies[len(prompts) - 1]

    result = run_agentic_extraction("John waits. The man is happy.", fake_llm)
    assert result.attempts == 3
    assert len(result.errors) == 2
    assert "Invalid verb 'waits'" in result.errors[0]
    assert "Stateless Violation" in result.errors[1]
    assert "Invalid verb 'waits'" in prompts[1]
    assert "Stateless Violation" in prompts[2]


def test_agent_raises_after_max_attempts() -> None:
    def fake_llm(_: str) -> str:
        return "Every man see a dog."

    with pytest.raises(MAEError, match="after 2 attempts"):
        run_agentic_extraction("Every man see a dog.", fake_llm, max_attempts=2)
