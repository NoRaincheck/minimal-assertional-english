"""Deterministic MAE parser: grammar -> parse tree -> AST -> semantic validation."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from functools import lru_cache
from typing import Any, cast

from lark import Lark, Transformer, exceptions

from .errors import AgreementError, FlatScopeError, MAEError, MAESyntaxError
from .grammar import build_grammar, third_person, verb_forms
from .lexical import validate_lexicon
from .nodes import Constant, QuantifiedNoun, SubjectNode, Triple, Variable

Node = Constant | Variable | QuantifiedNoun | str


class MAETransformer(Transformer):
    """Stateless transformer: builds triples and enforces flat scope."""

    def __init__(self, forms: Mapping[str, str]) -> None:
        super().__init__()
        self._forms = dict(forms)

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
        return [Triple(subject, "is", cast(Node, children[2]))]

    def copula_is(self, children: list[Any]) -> str:
        return str(children[0])

    def subject(self, children: list[Node]) -> Node:
        return children[0]

    def object(self, children: list[Node]) -> Node:
        return children[0]

    def proper_noun(self, children: list[Any]) -> Constant:
        return Constant(str(children[0]).lower())

    def identifier(self, children: list[Any]) -> Variable:
        return Variable(str(children[0]))

    def common_noun(self, children: list[Any]) -> str:
        return str(children[0])

    def verb(self, children: list[Any]) -> str:
        surface = str(children[0])
        try:
            base = self._forms[surface]
        except KeyError as exc:
            msg = f"Unknown MAE verb: {surface!r}"
            raise MAEError(msg) from exc
        if surface == base:
            msg = (
                f"MAE Agreement Violation: finite verb {surface!r} is base form. "
                f"MAE subjects are singular; use {third_person(base)!r}."
            )
            raise AgreementError(msg)
        return base

    def quantifier(self, children: list[Any]) -> str:
        return str(children[0]).lower()

    def quantified_noun(self, children: list[Any]) -> QuantifiedNoun:
        quantifier, noun = str(children[0]), str(children[1])
        kind = "forall" if quantifier == "every" else "exists"
        return QuantifiedNoun(kind, noun)

    def attribute(self, children: list[Node]) -> Node:
        return children[0]

    @staticmethod
    def _validate_scope(subject: Node, obj: Node | None) -> None:
        if isinstance(subject, QuantifiedNoun) and isinstance(obj, QuantifiedNoun):
            msg = (
                "MAE Scope Ambiguity: quantifier order is undefined when a sentence "
                f"has both a quantified subject ({subject.quantifier} {subject.noun}) "
                f"and quantified object ({obj.quantifier} {obj.noun}); it cannot be "
                "decided by a CFG. Use an Identifier across sentences, e.g. "
                "'Every man sees X1. X1 is a dog.'"
            )
            raise FlatScopeError(msg)


class MAEParser:
    """Reusable, stateless-across-calls parser for one closed verb lexicon."""

    def __init__(self, extra_verbs: Iterable[str] = ()) -> None:
        extras = tuple(sorted({v.lower() for v in extra_verbs}))
        self.extra_verbs = extras
        self.grammar = build_grammar(extras)
        self._lark = Lark(self.grammar, parser="lalr", start="start")
        self._transformer = MAETransformer(verb_forms(extras))

    def parse(self, text: str) -> list[Triple]:
        validate_lexicon(text, extra_verbs=self.extra_verbs)
        try:
            tree = self._lark.parse(text)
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
