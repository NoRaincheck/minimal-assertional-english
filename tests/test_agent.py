"""Phase 4 agentic retry loop with a fake, deterministic LLM."""

from __future__ import annotations

import pytest

from minimal_assertional_english import (
    MAEError,
    QuantifiedNoun,
    Triple,
    Variable,
    extract_mae,
    run_agentic_extraction,
)


def test_extract_mae_strips_markdown_and_prose() -> None:
    raw = """Here is the extraction:
```mae
John sees a dog.
Fido is happy.
```
Hope that helps.
"""
    assert extract_mae(raw) == "John sees a dog.\nFido is happy."


def test_agent_retries_after_flat_scope_violation() -> None:
    replies = [
        "Every man sees a dog.",
        "Sorry. Every man sees X1. X1 is a dog.",
    ]
    prompts: list[str] = []

    def fake_llm(prompt: str) -> str:
        prompts.append(prompt)
        return replies[len(prompts) - 1]

    result = run_agentic_extraction("Every man sees a dog.", fake_llm)
    assert result.attempts == 2
    assert len(result.errors) == 1
    assert "Scope Ambiguity" in result.errors[0]
    assert result.triples == (
        Triple(QuantifiedNoun("forall", "man"), "see", Variable("X1")),
        Triple(Variable("X1"), "is", QuantifiedNoun("exists", "dog")),
    )
    assert "previous output was rejected" in prompts[1]
    assert "Scope Ambiguity" in prompts[1]


def test_agent_succeeds_first_try() -> None:
    result = run_agentic_extraction("John likes Fido.", lambda _: "John likes Fido.")
    assert result.attempts == 1
    assert result.errors == ()
    assert result.mae == "John likes Fido."


def test_agent_feeds_back_agreement_and_anaphora_failures() -> None:
    replies = [
        "John wait.",
        "A man waits. He is happy.",
        "John waits. X1 is happy.",
    ]
    prompts: list[str] = []

    def fake_llm(prompt: str) -> str:
        prompts.append(prompt)
        return replies[len(prompts) - 1]

    result = run_agentic_extraction("John waits. The man is happy.", fake_llm)
    assert result.attempts == 3
    assert len(result.errors) == 2
    assert "Agreement Violation" in result.errors[0]
    assert "Statelessness Violation" in result.errors[1]
    assert "Agreement Violation" in prompts[1]
    assert "Statelessness Violation" in prompts[2]


def test_agent_raises_after_max_attempts() -> None:
    def fake_llm(_: str) -> str:
        return "Every man sees a dog."

    with pytest.raises(MAEError, match="after 2 attempts"):
        run_agentic_extraction("Every man sees a dog.", fake_llm, max_attempts=2)
