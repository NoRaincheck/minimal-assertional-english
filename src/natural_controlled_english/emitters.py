"""Emitters that turn validated NCE statements into backend-ready representations."""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping

from .nodes import (
    Conditional,
    Connective,
    Constant,
    Imperative,
    Item,
    Node,
    NounPhrase,
    QuantifiedNoun,
    RelativeRef,
    Statement,
    Triple,
)
from .parser import parse_statements


class NCEEmitter:
    """Deterministic emitters for knowledge graphs, Datalog, JSON and NCE."""

    def emit_triples(self, triples: Iterable[Triple]) -> list[Mapping[str, str | None]]:
        """Subject-predicate-object records for graphs / vector databases."""
        return [
            {
                "subject": self.format_node(t.subject),
                "predicate": t.predicate,
                "object": self.format_node(t.object) if t.object is not None else None,
            }
            for t in triples
        ]

    def emit_statements(
        self, statements: Iterable[Statement]
    ) -> list[Mapping[str, object]]:
        """Structured records for rich AST statements (connectives, conditionals, ...)."""
        records: list[Mapping[str, object]] = []
        for stmt in statements:
            if isinstance(stmt, Triple):
                records.append(
                    {
                        "type": "triple",
                        "subject": self.format_node(stmt.subject),
                        "predicate": stmt.predicate,
                        "object": self.format_node(stmt.object)
                        if stmt.object is not None
                        else None,
                        "negated": stmt.negated,
                        "modal": stmt.modal,
                        "adverb": stmt.adverb,
                    }
                )
            elif isinstance(stmt, Connective):
                records.append(
                    {
                        "type": stmt.op,
                        "parts": self.emit_statements(stmt.parts),
                    }
                )
            elif isinstance(stmt, Conditional):
                records.append(
                    {
                        "type": "if",
                        "antecedent": self.emit_statements([stmt.antecedent]),
                        "consequent": self.emit_statements([stmt.consequent]),
                    }
                )
            elif isinstance(stmt, Item):
                records.append(
                    {
                        "type": "item",
                        "phrase": self.format_node(stmt.phrase),
                    }
                )
            elif isinstance(stmt, Imperative):
                records.append(
                    {
                        "type": "imperative",
                        "subject": self.format_node(stmt.subject)
                        if stmt.subject is not None
                        else "const:command",
                        "predicate": stmt.predicate,
                        "object": self.format_node(stmt.object)
                        if stmt.object is not None
                        else None,
                    }
                )
        return records

    def emit_json(self, triples: Iterable[Triple]) -> str:
        return json.dumps(self.emit_triples(triples), indent=2)

    def emit_datalog(self, triples: Iterable[Triple]) -> str:
        """Datalog/Prolog facts; flat quantifiers become typed helper facts."""
        lines: list[str] = []
        counter = 0

        def term(node: Node) -> str:
            nonlocal counter
            if isinstance(node, Constant):
                return f"c_{node.name}"
            if isinstance(node, QuantifiedNoun):
                counter += 1
                name = f"Q{counter}"
                lines.append(f"{node.noun}({name}). % {node.quantifier} {node.noun}")
                return name
            if isinstance(node, NounPhrase):
                counter += 1
                name = f"N{counter}"
                label = node.noun
                if node.quantity is not None:
                    lines.append(f"quantity({name}, {node.quantity}).")
                for adj in node.adjectives:
                    lines.append(f"modifier({name}, {adj}).")
                lines.append(f"{label}({name}).")
                if node.of is not None:
                    lines.append(f"of({name}, {term(node.of)}).")
                for item in node.with_:
                    lines.append(f"with({name}, {term(item)}).")
                return name
            if isinstance(node, RelativeRef):
                return "Rel"
            return str(node)

        for t in triples:
            subject = term(t.subject)
            modifiers = [
                f"modal:{t.modal}" if t.modal else "",
                f"adverb:{t.adverb}" if t.adverb else "",
                "negated" if t.negated else "",
            ]
            annotations = ", ".join(part for part in modifiers if part)
            if annotations:
                lines.append(f"% {annotations}")
            pred = t.predicate
            if t.object is not None:
                lines.append(f"{pred}({subject}, {term(t.object)}).")
            else:
                lines.append(f"{pred}({subject}).")
            if t.complement is not None:
                lines.append(f"% that-clause: {self.emit_nce([t.complement])}")
        return "\n".join(lines)

    def emit_nce(self, statements: Iterable[Statement]) -> str:
        """Render statements back to canonical controlled-English sentences."""
        return "\n".join(
            self._statement_text(stmt, initial=True) for stmt in statements
        )

    def _statement_text(
        self, stmt: Statement, *, initial: bool = False, punct: bool = True
    ) -> str:
        if isinstance(stmt, Connective):
            text = f" {stmt.op} ".join(
                self._statement_text(part, punct=False) for part in stmt.parts
            )
            return self._finish(text, initial, punct)
        if isinstance(stmt, Conditional):
            text = (
                f"if {self._statement_text(stmt.antecedent, punct=False)} "
                f"then {self._statement_text(stmt.consequent, punct=False)}"
            )
            return self._finish(text, initial, punct)
        if isinstance(stmt, Item):
            return self._finish(
                self._surface(stmt.phrase, initial=initial), initial, punct
            )
        if isinstance(stmt, Imperative):
            predicate = stmt.predicate.capitalize() if initial else stmt.predicate
            text = (
                predicate
                if stmt.object is None
                else f"{predicate} {self._surface(stmt.object)}"
            )
            return self._finish(text, initial, punct)
        t = stmt
        subject = self._surface(t.subject, initial=initial)
        if t.predicate == "is" and t.object == "item":
            return self._finish(subject, initial, punct)
        return self._finish(f"{subject} {self._predicate_text(t)}", initial, punct)

    @staticmethod
    def _finish(text: str, initial: bool, punct: bool) -> str:
        if initial:
            text = text[:1].upper() + text[1:] if text else text
        return f"{text}." if punct else text

    def _predicate_text(self, t: Triple) -> str:
        parts: list[str] = []
        if t.predicate in {"is", "are"}:
            parts.append(t.predicate)
            if t.negated:
                parts.append("not")
        else:
            if t.modal:
                parts.append(t.modal)
            if t.negated:
                parts.append("not")
            parts.append(t.predicate)
        if t.adverb:
            parts.append(t.adverb)
        if t.object is not None:
            parts.append(self._surface(t.object))
        if t.complement is not None:
            parts.append(f"that {self._statement_text(t.complement, punct=False)}")
        return " ".join(parts)

    def _surface(self, node: Node, *, initial: bool = False) -> str:
        if isinstance(node, Constant):
            return node.name.capitalize()
        if isinstance(node, QuantifiedNoun):
            quantifier = (
                "every"
                if node.quantifier == "forall"
                else ("no" if node.quantifier == "no" else "a")
            )
            if initial:
                quantifier = quantifier.capitalize()
            return f"{quantifier} {self._phrase_text(node.noun, node.quantity, node.adjectives, node.of, node.with_, node.relative)}"
        if isinstance(node, NounPhrase):
            text = self._phrase_text(
                node.noun,
                node.quantity,
                node.adjectives,
                node.of,
                node.with_,
                node.relative,
            )
            if initial:
                return text[:1].upper() + text[1:] if text else text
            return text
        if isinstance(node, RelativeRef):
            return ""
        return str(node)

    def _phrase_text(
        self,
        noun: str,
        quantity: float | None,
        adjectives: tuple[str, ...],
        of: Node | None,
        with_: tuple[Node, ...],
        relative: tuple = (),
    ) -> str:
        parts: list[str] = []
        if quantity is not None:
            parts.append(
                str(int(quantity))
                if isinstance(quantity, float) and quantity.is_integer()
                else str(quantity)
            )
        parts.extend(adjectives)
        parts.append(noun)
        text = " ".join(parts)
        if of is not None:
            text += f" of {self._surface(of)}"
        for clause in relative:
            predicate = clause.clause
            verb_text = " ".join(
                part
                for part in (
                    "not" if predicate.negated else "",
                    predicate.modal or "",
                    predicate.predicate,
                    predicate.adverb or "",
                    self._surface(predicate.object)
                    if predicate.object is not None
                    else "",
                )
                if part
            )
            text += f" {clause.pronoun} {verb_text}"
        if with_:
            text += " with " + " and ".join(self._surface(item) for item in with_)
        return text

    @staticmethod
    def format_node(node: Node | None) -> str:
        if node is None:
            return ""
        if isinstance(node, Constant):
            return f"const:{node.name}"
        if isinstance(node, QuantifiedNoun):
            return f"{node.quantifier}:{node.noun}"
        if isinstance(node, NounPhrase):
            parts: list[str] = []
            if node.quantity is not None:
                parts.append(str(node.quantity))
            parts.extend(node.adjectives)
            parts.append(node.noun)
            return "noun:" + " ".join(parts)
        if isinstance(node, RelativeRef):
            return "rel:rel"
        return f"attr:{node}"


emitter = NCEEmitter()


def verify_nce_round_trip(text: str, *, extra_verbs: Iterable[str] = ()) -> bool:
    """True iff parse -> emit -> parse yields identical statements."""
    statements = parse_statements(text, extra_verbs=extra_verbs)
    reparsed = parse_statements(emitter.emit_nce(statements), extra_verbs=extra_verbs)
    return statements == reparsed
