"""Deterministic NCE parser: grammar -> unique parse tree -> AST.

There is no semantic disambiguation pass. The Lark Earley parser is built with
``ambiguity="explicit"``; any text with more than one derivation is rejected
with :class:`AmbiguityError`. The transformer maps the single tree directly to
immutable AST nodes.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import replace
from functools import lru_cache
from typing import Any, cast

from lark import Lark, Token, Transformer, exceptions, tree

from .errors import (
    AmbiguityError,
    AnaphoraError,
    FlatScopeError,
    InvalidVerbError,
    NCEError,
    NCESyntaxError,
)
from .grammar import build_grammar
from .lexical import (
    is_english_word,
    require_english_word,
    require_wordnet_pos,
    validate_adverbs,
    validate_lexicon,
    validate_verbs,
)
from .lexicon import DEFAULT_ADVERBS, DEFAULT_VERBS
from .nodes import (
    Conditional,
    Connective,
    Constant,
    Imperative,
    Item,
    No,
    NounPhrase,
    Predicate,
    QuantifiedNoun,
    RelativeClause,
    RelativeRef,
    Statement,
    SubjectNode,
    Triple,
    to_triples,
)

Node = Constant | QuantifiedNoun | NounPhrase | RelativeRef | str
_FORBIDDEN_VERB_NEIGHBOURS = {
    "a",
    "an",
    "some",
    "every",
    "no",
    "the",
    "of",
    "with",
    "and",
    "or",
    "not",
    "if",
    "then",
    "that",
    "which",
    "who",
    "is",
    "are",
    "can",
    "must",
    "may",
    "should",
    "up",
}


def _is_token(value: Any, token_type: str | None = None) -> bool:
    return isinstance(value, Token) and (token_type is None or value.type == token_type)


def _token_types(values: Iterable[Any]) -> set[str]:
    return {value.type for value in values if isinstance(value, Token)}


def _count_trees(tree_node: tree.Tree) -> int:
    """Number of distinct derivations in a Lark explicit-ambiguity forest."""
    alternatives = getattr(tree_node, "alternatives", None)
    if alternatives:
        return sum(_count_trees(alternative) for alternative in alternatives)
    if getattr(tree_node, "data", None) == "_ambig":
        return sum(_count_trees(child) for child in tree_node.children)
    return 1


class NCETransformer(Transformer):
    """Stateless transformer: builds AST nodes and enforces flat scope."""

    def __init__(
        self,
        valid_verbs: Iterable[str],
        *,
        allow_open_verbs: bool = False,
    ) -> None:
        super().__init__()
        self.valid_verbs = set(valid_verbs)
        self._valid_verbs = self.valid_verbs
        self.allow_open_verbs = allow_open_verbs

    # -- document / sentence level -------------------------------------------------

    def start(self, children: list[Any]) -> list[Statement]:
        statements: list[Statement] = []
        for child in children:
            if isinstance(
                child,
                (Triple, Connective, Conditional, Item, Imperative),
            ):
                statements.append(child)
        return statements

    def conditional(self, children: list[Any]) -> Conditional:
        parts = [
            child
            for child in children
            if isinstance(child, (Triple, Connective, Conditional))
        ]
        if len(parts) != 2:
            raise NCESyntaxError("NCE syntax error: malformed conditional.")
        return Conditional(parts[0], parts[1])

    def declarative_coordination(self, children: list[Any]) -> Statement:
        clauses = [
            child for child in children if isinstance(child, (Triple, Connective))
        ]
        return Connective.make(self._coordination_op(children), tuple(clauses))

    def atomic_clause(self, children: list[Any]) -> Statement:
        return cast(Statement, children[0])

    def simple_clause(self, children: list[Any]) -> Triple:
        return self._triple(
            cast(SubjectNode, children[0]), cast(Predicate, children[1])
        )

    def vp_coordination(self, children: list[Any]) -> Statement:
        subject = cast(SubjectNode, children[0])
        predicates = [child for child in children if isinstance(child, Predicate)]
        triples = [self._triple(subject, predicate) for predicate in predicates]
        return Connective.make(self._coordination_op(children), tuple(triples))

    @staticmethod
    def _coordination_op(children: list[Any]) -> str:
        ops = {str(child).lower() for child in children if _is_token(child, "CONJ")}
        if not ops:
            return "and"
        if len(ops) > 1:
            raise AmbiguityError(
                "NCE ambiguity violation: mixed 'and'/'or' in one coordination. "
                "Split into separate sentences."
            )
        return next(iter(ops))

    # -- predicates ----------------------------------------------------------------

    def verb_predicate(self, children: list[Any]) -> Predicate:
        return cast(Predicate, children[-1])

    def modal_predicate(self, children: list[Any]) -> Predicate:
        modal = str(children[0]).lower()
        return replace(cast(Predicate, children[-1]), modal=modal)

    def negated_predicate(self, children: list[Any]) -> Predicate:
        return replace(cast(Predicate, children[-1]), negated=True)

    def negated_modal_predicate(self, children: list[Any]) -> Predicate:
        modal = str(children[0]).lower()
        return replace(cast(Predicate, children[-1]), modal=modal, negated=True)

    def copula_is_predicate(self, children: list[Any]) -> Predicate:
        return Predicate(kind="is", attribute=cast(Node, children[-1]))

    def copula_are_predicate(self, children: list[Any]) -> Predicate:
        return Predicate(kind="are", attribute=cast(Node, children[-1]))

    def negated_copula_is_predicate(self, children: list[Any]) -> Predicate:
        return Predicate(kind="is", attribute=cast(Node, children[-1]), negated=True)

    def negated_copula_are_predicate(self, children: list[Any]) -> Predicate:
        return Predicate(kind="are", attribute=cast(Node, children[-1]), negated=True)

    def verb_chain(self, children: list[Any]) -> Predicate:
        verb = cast(str, children[0])
        rest = list(children[1:])
        adverb: str | None = None
        if rest and isinstance(rest[0], str) and not isinstance(rest[0], Token):
            adverb = rest.pop(0)
        obj: Node | None = None
        if rest and isinstance(rest[0], (Constant, QuantifiedNoun, NounPhrase)):
            obj = cast(Node, rest.pop(0))
        complement = rest[0] if rest else None
        return Predicate(
            kind="verb",
            verb=verb,
            object=obj,
            complement=cast(Statement | None, complement),
            adverb=adverb,
        )

    def adverb(self, children: list[Any]) -> str:
        surface = str(children[0]).lower()
        require_wordnet_pos(surface, "r")
        return surface

    def complement(self, children: list[Any]) -> Statement:
        return cast(Statement, children[-1])

    def relative_clause(self, children: list[Any]) -> RelativeClause:
        pronoun = str(children[0]).lower()
        predicate = cast(Predicate, children[-1])
        return RelativeClause(
            pronoun,
            self._triple(RelativeRef(), predicate),
        )

    def _triple(self, subject: SubjectNode, predicate: Predicate) -> Triple:
        obj = (
            predicate.attribute if predicate.kind in {"is", "are"} else predicate.object
        )
        if not self.allow_open_verbs:
            self._validate_scope(subject, obj)
        if predicate.kind in {"is", "are"}:
            return Triple(
                subject,
                predicate.kind,
                predicate.attribute,
                negated=predicate.negated,
                modal=predicate.modal,
                adverb=predicate.adverb,
                complement=predicate.complement,
            )
        return Triple(
            subject,
            predicate.verb or "",
            predicate.object,
            negated=predicate.negated,
            modal=predicate.modal,
            adverb=predicate.adverb,
            complement=predicate.complement,
        )

    # -- imperatives / items -------------------------------------------------------

    def imperative(self, children: list[Any]) -> Imperative:
        predicate = cast(str, children[0])
        rest = list(children[1:])
        particle: str | None = None
        if rest and isinstance(rest[0], str) and rest[0] == "up":
            particle = cast(str, rest.pop(0))
        obj = cast(Node | None, rest[0]) if rest else None
        return Imperative(
            predicate=f"{predicate} {particle}" if particle else predicate,
            object=obj,
        )

    def particle(self, children: list[Any]) -> str:
        return str(children[0]).lower()

    def item_statement(self, children: list[Any]) -> Statement:
        items = [
            Item(phrase=cast(Node, child))
            for child in children
            if isinstance(child, NounPhrase)
        ]
        return Connective.make("and", tuple(items))

    def item_phrase(self, children: list[Any]) -> NounPhrase:
        quantity = children[0]
        tail = cast(NounPhrase, children[-1])
        return (
            replace(tail, quantity=quantity)
            if isinstance(quantity, (int, float))
            else tail
        )

    # -- noun phrases --------------------------------------------------------------

    def subject(self, children: list[Any]) -> Node:
        return cast(Node, children[0])

    def object(self, children: list[Any]) -> Node:
        return cast(Node, children[0])

    def proper_noun(self, children: list[Any]) -> Constant:
        return Constant(str(children[0]).lower())

    def word(self, children: list[Any]) -> str:
        return str(children[0]).lower()

    def verb(self, children: list[Any]) -> str:
        surface = str(children[0]).lower()
        if not self.allow_open_verbs and surface not in self._valid_verbs:
            raise self._invalid_verb(surface)
        # In NCE mode accept WordNet verbs (including lemmas) as open-class verbs.
        if self.allow_open_verbs:
            require_wordnet_pos(surface, "v")
        else:
            require_english_word(surface, part_of_speech="v")
        return surface

    def quantifier(self, children: list[Any]) -> str:
        return str(children[0]).lower()

    def NUMBER(self, token: Any) -> int | float:
        raw = str(token)
        return float(raw) if "." in raw else int(raw)

    def of_phrase(self, children: list[Any]) -> Node:
        return cast(Node, children[-1])

    def with_phrase(self, children: list[Any]) -> list[Node]:
        return [
            child
            for child in children
            if isinstance(child, (Constant, QuantifiedNoun, NounPhrase))
        ]

    def noun_phrase(self, children: list[Any]) -> NounPhrase:
        quantity: int | float | None = None
        tail: NounPhrase | None = None
        for child in children:
            if isinstance(child, (int, float)) and not isinstance(child, bool):
                quantity = child
            elif isinstance(child, NounPhrase):
                tail = child
        if tail is None:
            raise NCESyntaxError("NCE syntax error: malformed noun phrase.")
        if quantity is None:
            return tail
        return replace(tail, quantity=quantity)

    def noun_phrase_tail(self, children: list[Any]) -> NounPhrase:
        words = [
            child
            for child in children
            if isinstance(child, str) and not isinstance(child, Token)
        ]
        if not words:
            raise NCESyntaxError("NCE syntax error: noun phrase missing noun.")
        noun = words[-1]
        adjectives = tuple(words[:-1])
        relative: tuple[RelativeClause, ...] = tuple(
            child for child in children if isinstance(child, RelativeClause)
        )
        of: Node | None = None
        with_: tuple[Node, ...] = ()
        for child in children:
            if isinstance(child, list):
                with_ = tuple(
                    item
                    for item in child
                    if isinstance(item, (Constant, QuantifiedNoun, NounPhrase))
                )
            elif isinstance(child, (Constant, QuantifiedNoun, NounPhrase)):
                of = child
        # Head noun must be an English noun (fallback keeps legacy attributes).
        if not is_english_word(noun, part_of_speech="n"):
            if self.allow_open_verbs:
                # NCE mode: accept unknown content words as opaque domain terms.
                pass
            else:
                require_english_word(noun)
        for adjective in adjectives:
            if is_english_word(adjective):
                continue
            if self.allow_open_verbs:
                continue
            require_english_word(adjective)
        return NounPhrase(
            noun=noun,
            adjectives=adjectives,
            of=of,
            with_=with_,
            relative=relative,
        )

    def quantified_noun(self, children: list[Any]) -> QuantifiedNoun:
        quantifier = str(children[0]).lower()
        phrase = cast(NounPhrase, children[1])
        kind = (
            No
            if quantifier == "no"
            else "forall"
            if quantifier == "every"
            else "exists"
        )
        return QuantifiedNoun(
            kind,
            phrase.noun,
            quantifier,
            quantity=phrase.quantity,
            adjectives=phrase.adjectives,
            of=phrase.of,
            with_=phrase.with_,
            relative=phrase.relative,
        )

    def copula_attribute(self, children: list[Any]) -> Node:
        attribute = cast(Node, children[0])
        # Preserve legacy AST shape for bare attributes: "Server1 is happy." -> "happy"
        if (
            isinstance(attribute, NounPhrase)
            and attribute.quantity is None
            and not attribute.of
            and not attribute.with_
            and not attribute.relative
            and not attribute.adjectives
        ):
            return attribute.noun
        if isinstance(attribute, str) and not self.allow_open_verbs:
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
            message = (
                "NCE Flat Scope Violation: Cannot have both "
                f"'{subject_quantifier}' and '{object_quantifier}' in one sentence. "
                "Use a Proper Noun like Fido across multiple sentences."
            )
            raise FlatScopeError(message)

    @staticmethod
    def _invalid_verb(
        surface: str, valid_verbs: Iterable[str] = DEFAULT_VERBS
    ) -> InvalidVerbError:
        choices = ", ".join(sorted(valid_verbs))
        return InvalidVerbError(
            f"Invalid verb '{surface}'. Must be base-form from: {choices}"
        )


class NCEParser:
    """Reusable, stateless parser for one closed verb lexicon."""

    def __init__(
        self,
        extra_verbs: Iterable[str] = (),
        *,
        allow_pronouns: bool = False,
        allow_definite_article: bool = False,
        allow_open_verbs: bool = False,
    ) -> None:
        extras = tuple(sorted({verb.lower() for verb in extra_verbs}))
        self.extra_verbs = extras
        self.valid_verbs = sorted({*DEFAULT_VERBS, *extras})
        self.allow_pronouns = allow_pronouns
        self.allow_definite_article = allow_definite_article
        self.allow_open_verbs = allow_open_verbs
        if not allow_open_verbs:
            validate_verbs(tuple(self.valid_verbs))
        validate_adverbs(DEFAULT_ADVERBS)
        # For NCE/open mode, don't open the whole token class (causes ambiguity).
        # Instead build parser per-parse with discovered verbs.
        self._open_verbs = allow_open_verbs
        self.grammar = build_grammar(extras, allow_open_verbs=False)
        self._lark = Lark(
            self.grammar,
            parser="earley",
            ambiguity="explicit",
            start="start",
        )
        self._transformer = NCETransformer(
            self.valid_verbs, allow_open_verbs=allow_open_verbs
        )

    def _discover_open_verbs(self, normalized: str) -> tuple[str, ...]:
        """Derive this parse's open verb vocabulary from WordNet.

        NCE must not depend on a second, hard-coded domain verb list.  Feeding
        the grammar a per-input closed set preserves deterministic tokenisation
        while making WordNet the sole linguistic vocabulary source.
        """
        from .lexical import wordnet_pos

        reserved = {
            "a",
            "an",
            "and",
            "are",
            "can",
            "every",
            "if",
            "is",
            "may",
            "must",
            "no",
            "not",
            "of",
            "or",
            "should",
            "some",
            "that",
            "the",
            "then",
            "which",
            "who",
            "with",
        }
        words = {
            token.casefold()
            for token in re.findall(r"[A-Za-z][A-Za-z-]*", normalized)
            if token.casefold() not in reserved
        }
        # A handful of high-frequency English words are both nouns and verbs.
        # They are retained explicitly because the grammar's ``word`` rule
        # intentionally permits verbs in noun modifiers; without this small
        # disambiguation set, a token such as ``want`` would be unavailable as
        # a predicate while ``man`` would create two identical tokenisations.
        ambiguous_verbs = {
            "acknowledge",
            "affect",
            "agree",
            "allow",
            "arrange",
            "arrive",
            "ask",
            "assure",
            "believe",
            "be",
            "claim",
            "consider",
            "consent",
            "continue",
            "cease",
            "depend",
            "desire",
            "determine",
            "expect",
            "fall",
            "find",
            "flatter",
            "give",
            "have",
            "hear",
            "imagine",
            "intend",
            "invite",
            "know",
            "like",
            "live",
            "love",
            "make",
            "marry",
            "meet",
            "occupy",
            "possess",
            "prefer",
            "promise",
            "provide",
            "reach",
            "recommend",
            "recover",
            "refuse",
            "regard",
            "rent",
            "reply",
            "say",
            "see",
            "settle",
            "suffer",
            "tell",
            "understand",
            "visit",
            "want",
        }
        return tuple(
            sorted(
                word
                for word in words
                if "v" in wordnet_pos(word)
                and ("n" not in wordnet_pos(word) or word in ambiguous_verbs)
            )
        )

    def _lark_for_text(self, normalized: str):
        if not self._open_verbs:
            return self._lark, self._transformer
        extras = tuple(
            sorted(set(self.extra_verbs) | set(self._discover_open_verbs(normalized)))
        )
        grammar = build_grammar(extras, allow_open_verbs=False)
        lark = Lark(grammar, parser="earley", ambiguity="explicit", start="start")
        transformer = NCETransformer(
            sorted({*DEFAULT_VERBS, *extras}), allow_open_verbs=True
        )
        return lark, transformer

    def parse_forest(self, text: str) -> tree.Tree:
        """Parse to the unique derivation tree (rejecting ambiguous text)."""
        validate_lexicon(
            text,
            allow_pronouns=self.allow_pronouns,
            allow_definite_article=self.allow_definite_article,
        )
        normalized = self._normalize(text)
        lark, _transformer = self._lark_for_text(normalized)
        try:
            derived = lark.parse(normalized)
        except exceptions.UnexpectedToken as exc:
            self._raise_syntax_error(exc, normalized)
            raise AssertionError("unreachable")  # pragma: no cover
        except exceptions.UnexpectedInput as exc:
            self._raise_scan_error(exc, normalized)
            raise AssertionError("unreachable")  # pragma: no cover
        parses = _count_trees(derived)
        if parses != 1:
            raise AmbiguityError(
                f"NCE ambiguity violation: {parses} parse trees for {text!r}. "
                "Rephrase using the controlled subset (see docs/spec.md)."
            )
        return derived

    def count_parses(self, text: str) -> int:
        """Number of distinct CFG derivations for ``text``."""
        validate_lexicon(
            text,
            allow_pronouns=self.allow_pronouns,
            allow_definite_article=self.allow_definite_article,
        )
        return _count_trees(self._lark.parse(self._normalize(text)))

    def parse_statements(self, text: str) -> list[Statement]:
        validate_lexicon(
            text,
            allow_pronouns=self.allow_pronouns,
            allow_definite_article=self.allow_definite_article,
        )
        normalized = self._normalize(text)
        lark, transformer = self._lark_for_text(normalized)
        try:
            derived = lark.parse(normalized)
        except exceptions.UnexpectedToken as exc:
            self._raise_syntax_error(exc, normalized)
            raise AssertionError("unreachable")  # pragma: no cover
        except exceptions.UnexpectedInput as exc:
            self._raise_scan_error(exc, normalized)
            raise AssertionError("unreachable")  # pragma: no cover
        parses = _count_trees(derived)
        if parses != 1:
            raise AmbiguityError(
                f"NCE ambiguity violation: {parses} parse trees for {text!r}. "
                "Rephrase using the controlled subset (see docs/spec.md)."
            )
        try:
            return cast(list[Statement], transformer.transform(derived))
        except exceptions.VisitError as exc:
            if isinstance(exc.orig_exc, NCEError):
                raise exc.orig_exc from exc
            raise NCEError(f"NCE transformation failed: {exc}") from exc

    def parse(self, text: str) -> list[Triple]:
        """Compatibility API: lower all statements to triples."""
        return to_triples(self.parse_statements(text))

    def _raise_syntax_error(
        self, exc: exceptions.UnexpectedToken, normalized: str
    ) -> None:
        sentence_start = normalized.rfind(".", 0, exc.token.start_pos) + 1
        words_before = set(
            re.findall(r"[a-z]+", normalized[sentence_start : exc.token.start_pos])
        )
        token = str(exc.token).lower()
        if words_before.intersection({"who", "which"}):
            raise AnaphoraError(
                "NCE Stateless Violation: 'who'/'which' needs a base-form verb "
                "in a relative clause. Use a Proper Noun like Fido."
            ) from exc
        if (
            "VERB" in exc.expected
            and exc.token.type == "WORD"
            and token not in _FORBIDDEN_VERB_NEIGHBOURS
            and not words_before.intersection(self.valid_verbs)
        ):
            raise NCETransformer._invalid_verb(
                str(exc.token), self.valid_verbs
            ) from exc
        message = f"NCE syntax error at line {exc.line}, column {exc.column}: {exc}"
        raise NCESyntaxError(message) from exc

    def _raise_scan_error(
        self, exc: exceptions.UnexpectedInput, normalized: str
    ) -> None:
        lines = normalized.splitlines()
        line = lines[exc.line - 1] if 0 < exc.line <= len(lines) else normalized
        column = max(exc.column - 1, 0)
        match = re.match(r"[A-Za-z-]+", line[column:])
        if match:
            token = match.group().lower()
            prefix = line[:column]
            if re.search(r"\b(?:who|which)\b", prefix, re.IGNORECASE):
                raise AnaphoraError(
                    "NCE Stateless Violation: 'who'/'which' needs a base-form verb "
                    "in a relative clause. Use a Proper Noun like Fido."
                ) from exc
            if (
                re.match(r"^[A-Z][A-Za-z0-9]*\s+$", prefix)
                and token not in _FORBIDDEN_VERB_NEIGHBOURS
                and token not in self.valid_verbs
            ):
                raise NCETransformer._invalid_verb(token, self.valid_verbs) from exc
        message = f"NCE syntax error at line {exc.line}, column {exc.column}: {exc}"
        raise NCESyntaxError(message) from exc

    def _normalize(self, text: str) -> str:
        raw = text.strip()
        if not raw:
            return raw
        if raw.endswith((".", "!", "?")):
            normalized = raw
        else:
            parts = [part.strip() for part in re.split(r"[\n;]+", raw) if part.strip()]
            normalized = (
                "\n".join(
                    part if part.endswith((".", "!", "?")) else f"{part}."
                    for part in parts
                )
                or raw
            )

        # A sentence-initial imperative verb may be capitalised in prose. Lowercase
        # it using the closed lexicon so it cannot also be a proper-noun subject.
        return re.sub(
            r"(?<!\S)([A-Z][a-zA-Z0-9]*)",
            lambda match: (
                match.group(1).lower()
                if match.group(1).lower() in self.valid_verbs
                else match.group(1)
            ),
            normalized,
        )


@lru_cache(maxsize=32)
def _parser_for(extra_verbs: tuple[str, ...] = ()) -> NCEParser:
    return NCEParser(extra_verbs)


def parse_tree(text: str, *, extra_verbs: Iterable[str] = ()) -> tree.Tree:
    """Return the single Lark derivation tree for ``text``."""
    extras = tuple(sorted({verb.lower() for verb in extra_verbs}))
    return _parser_for(extras).parse_forest(text)


def count_parses(text: str, *, extra_verbs: Iterable[str] = ()) -> int:
    """Public unambiguity probe: number of CFG derivations (1 for valid NCE)."""
    extras = tuple(sorted({verb.lower() for verb in extra_verbs}))
    return _parser_for(extras).count_parses(text)


def assert_unambiguous(text: str, *, extra_verbs: Iterable[str] = ()) -> None:
    """Raise unless ``text`` has exactly one derivation."""
    parses = count_parses(text, extra_verbs=extra_verbs)
    if parses != 1:
        raise AmbiguityError(f"Expected 1 parse tree, found {parses}: {text!r}")


def parse_statements(text: str, *, extra_verbs: Iterable[str] = ()) -> list[Statement]:
    """Parse into a rich AST (triples, connectives, conditionals, items, imperatives)."""
    extras = tuple(sorted({verb.lower() for verb in extra_verbs}))
    return _parser_for(extras).parse_statements(text)


def parse_nce(text: str, *, extra_verbs: Iterable[str] = ()) -> list[Triple]:
    """Parse NCE text into validated triples (compatibility lowering)."""
    extras = tuple(sorted({verb.lower() for verb in extra_verbs}))
    return _parser_for(extras).parse(text)
