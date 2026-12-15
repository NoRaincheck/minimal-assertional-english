"""Deterministic MAE parser: grammar -> parse tree -> AST -> semantic validation."""

from __future__ import annotations

import re
from collections.abc import Iterable
from functools import lru_cache
from typing import Any, cast

from lark import Lark, Transformer, exceptions

from .errors import FlatScopeError, InvalidVerbError, MAEError, MAESyntaxError
from .grammar import build_grammar
from .lexical import require_english_word, validate_lexicon, validate_verbs
from .lexicon import DEFAULT_VERBS
from .nodes import Constant, QuantifiedNoun, SubjectNode, Triple

Node = Constant | QuantifiedNoun | str


class MAETransformer(Transformer):
    """Stateless transformer: builds triples and enforces flat scope."""

    def __init__(self, valid_verbs: Iterable[str]) -> None:
        super().__init__()
        self._valid_verbs = set(valid_verbs)

    def start(self, sentences: list[list[Triple]]) -> list[Triple]:
        return [triple for group in sentences for triple in group]

    def transitive(self, children: list[Any]) -> list[Triple]:
        subject = cast(SubjectNode, children[0])
        predicate = cast(str, children[1])
        obj = cast(Node, children[2])
        self._validate_scope(subject, obj)
        return [Triple(subject, predicate, obj)]

    def intransitive(self, children: list[Any]) -> list[Triple]:
        subject = cast(SubjectNode, children[0])
        return [Triple(subject, cast(str, children[1]), None)]

    def copula(self, children: list[Any]) -> list[Triple]:
        subject = cast(SubjectNode, children[0])
        copula = str(children[1]).lower()
        attribute = cast(Node, children[2])
        self._validate_scope(subject, attribute)
        return [Triple(subject, copula, attribute)]

    def subject(self, children: list[Node]) -> Node:
        return children[0]

    def object(self, children: list[Node]) -> Node:
        return children[0]

    def proper_noun(self, children: list[Any]) -> Constant:
        return Constant(str(children[0]).lower())

    def common_noun(self, children: list[Any]) -> str:
        return str(children[0])

    def verb(self, children: list[Any]) -> str:
        surface = str(children[0])
        if surface not in self._valid_verbs:
            raise self._invalid_verb(surface)
        require_english_word(surface, part_of_speech="v")
        return surface

    def quantifier(self, children: list[Any]) -> str:
        return str(children[0]).lower()

    def quantified_noun(self, children: list[Any]) -> QuantifiedNoun:
        quantifier, noun = str(children[0]), str(children[1])
        require_english_word(noun, part_of_speech="n")
        kind = "forall" if quantifier == "every" else "exists"
        return QuantifiedNoun(kind, noun, str(children[0]).lower())

    def attribute(self, children: list[Node]) -> Node:
        attribute = children[0]
        if isinstance(attribute, str):
            require_english_word(attribute)
        return attribute

    @staticmethod
    def _validate_scope(subject: Node, obj: Node | None) -> None:
        if isinstance(subject, QuantifiedNoun) and isinstance(obj, QuantifiedNoun):
            subject_quantifier = subject.source_quantifier or (
                "every" if subject.quantifier == "forall" else "some"
            )
            object_quantifier = obj.source_quantifier or (
                "every" if obj.quantifier == "forall" else "some"
            )
            msg = (
                "MAE Flat Scope Violation: Cannot have both "
                f"'{subject_quantifier}' and '{object_quantifier}' in one sentence. "
                "Use a Proper Noun like Fido across multiple sentences."
            )
            raise FlatScopeError(msg)

    @staticmethod
    def _invalid_verb(
        surface: str, valid_verbs: Iterable[str] = DEFAULT_VERBS
    ) -> InvalidVerbError:
        choices = ", ".join(sorted(valid_verbs))
        return InvalidVerbError(
            f"Invalid verb '{surface}'. Must be base-form from: {choices}"
        )


class MAEParser:
    """Reusable, stateless-across-calls parser for one closed verb lexicon."""

    def __init__(self, extra_verbs: Iterable[str] = ()) -> None:
        extras = tuple(sorted({v.lower() for v in extra_verbs}))
        self.extra_verbs = extras
        self.valid_verbs = sorted({*DEFAULT_VERBS, *extras})
        validate_verbs(tuple(self.valid_verbs))
        self.grammar = build_grammar(extras)
        self._lark = Lark(self.grammar, parser="lalr", start="start")
        self._transformer = MAETransformer(self.valid_verbs)

    def parse(self, text: str) -> list[Triple]:
        validate_lexicon(text)
        try:
            tree = self._lark.parse(text)
        except exceptions.UnexpectedToken as exc:
            sentence_start = text.rfind(".", 0, exc.token.start_pos) + 1
            words_before_token = set(
                re.findall(r"[a-z]+", text[sentence_start : exc.token.start_pos])
            )
            if (
                "VERB" in exc.expected
                and exc.token.type == "COMMON_NOUN"
                and str(exc.token).lower() not in {"a", "an", "some", "every"}
                and not words_before_token.intersection(self.valid_verbs)
            ):
                raise MAETransformer._invalid_verb(
                    str(exc.token), self.valid_verbs
                ) from exc
            msg = f"MAE syntax error at line {exc.line}, column {exc.column}: {exc}"
            raise MAESyntaxError(msg) from exc
        except exceptions.UnexpectedInput as exc:
            msg = f"MAE syntax error at line {exc.line}, column {exc.column}: {exc}"
            raise MAESyntaxError(msg) from exc
        try:
            return self._transformer.transform(tree)
        except exceptions.VisitError as exc:
            # Lark wraps transformer exceptions; expose MAE errors to callers.
            if isinstance(exc.orig_exc, MAEError):
                raise exc.orig_exc from exc
            raise MAEError(f"MAE transformation failed: {exc}") from exc


@lru_cache(maxsize=32)
def _parser_for(extra_verbs: tuple[str, ...] = ()) -> MAEParser:
    return MAEParser(extra_verbs)


def parse_mae(text: str, *, extra_verbs: Iterable[str] = ()) -> list[Triple]:
    """Parse MAE text into validated triples. Equivalent to PLAN.md's parse_mae."""
    extras = tuple(sorted({v.lower() for v in extra_verbs}))
    return _parser_for(extras).parse(text)
