"""Emitters that turn validated MAE triples into backend-ready representations."""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping

from .grammar import third_person
from .nodes import Constant, Node, QuantifiedNoun, Triple, Variable
from .parser import parse_mae


class MAEEmitter:
    """Deterministic emitters for knowledge graphs, Datalog, JSON and MAE."""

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
            if isinstance(node, Variable):
                return node.name
            if isinstance(node, QuantifiedNoun):
                counter += 1
                name = f"Q{counter}"
                lines.append(f"{node.noun}({name}). % {node.quantifier} {node.noun}")
                return name
            return str(node)

        for t in triples:
            subject = term(t.subject)
            pred = t.predicate
            if t.object is not None:
                lines.append(f"{pred}({subject}, {term(t.object)}).")
            else:
                lines.append(f"{pred}({subject}).")
        return "\n".join(lines)

    def emit_mae(self, triples: Iterable[Triple]) -> str:
        """Round-trip back to canonical MAE, useful for parse/emit verification."""
        sentences: list[str] = []

        def surface(node: Node, *, initial: bool = False) -> str:
            if isinstance(node, Constant):
                return node.name.capitalize()
            if isinstance(node, Variable):
                return node.name
            if isinstance(node, QuantifiedNoun):
                quantifier = "every" if node.quantifier == "forall" else "a"
                if initial:
                    quantifier = quantifier.capitalize()
                return f"{quantifier} {node.noun}"
            return str(node)

        for t in triples:
            subject = surface(t.subject, initial=True)
            if t.object is None:
                sentences.append(f"{subject} {third_person(t.predicate)}.")
            elif t.predicate == "is":
                sentences.append(f"{subject} is {surface(t.object)}.")
            else:
                sentences.append(
                    f"{subject} {third_person(t.predicate)} {surface(t.object)}."
                )
        return "\n".join(sentences)

    @staticmethod
    def format_node(node: Node | None) -> str:
        if node is None:
            return ""
        if isinstance(node, Constant):
            return f"const:{node.name}"
        if isinstance(node, Variable):
            return f"var:{node.name}"
        if isinstance(node, QuantifiedNoun):
            return f"{node.quantifier}:{node.noun}"
        return f"attr:{node}"


emitter = MAEEmitter()


def verify_round_trip(text: str, *, extra_verbs: Iterable[str] = ()) -> bool:
    """True iff parse -> emit_mae -> parse yields an identical triple list."""
    triples = parse_mae(text, extra_verbs=extra_verbs)
    reparsed = parse_mae(emitter.emit_mae(triples), extra_verbs=extra_verbs)
    return triples == reparsed
