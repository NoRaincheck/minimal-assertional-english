"""Deterministic queries and sound universal-instantiation inference over triples."""

from __future__ import annotations

from collections.abc import Iterable

from .emitters import MAEEmitter
from .nodes import Constant, Node, QuantifiedNoun, Triple, Variable

_emitter = MAEEmitter()


def _plain(node: Node | None) -> str | None:
    if node is None:
        return None
    if isinstance(node, QuantifiedNoun):
        return node.noun
    if isinstance(node, (Constant, Variable)):
        return node.name
    return str(node)


def _matches(spec: str, node: Node | None) -> bool:
    if node is None:
        return False
    return spec in {_emitter.format_node(node), _plain(node)}  # type: ignore[arg-type]


class KnowledgeBase:
    """A small fact store with pattern queries and forward-chained inference."""

    def __init__(self, triples: Iterable[Triple]) -> None:
        self.triples: tuple[Triple, ...] = tuple(triples)

    def ask(
        self,
        *,
        subject: str | None = None,
        predicate: str | None = None,
        object: str | None = None,
    ) -> list[Triple]:
        return [
            t
            for t in self.triples
            if (subject is None or _matches(subject, t.subject))
            and (predicate is None or t.predicate == predicate)
            and (object is None or _matches(object, t.object))
        ]

    def entities(self) -> set[str]:
        found: set[str] = set()
        for t in self.triples:
            for node in (t.subject, t.object):
                if isinstance(node, (Constant, Variable)):
                    found.add(_emitter.format_node(node))
        return found

    def infer(self, *, max_rounds: int = 10) -> list[Triple]:
        """Derive facts by universally instantiating 'every' subjects.

        Given 'Every goblin is green.' and 'Goblin1 is a goblin.', derive
        'Goblin1 is green.' No existential facts are invented (unsound).
        """
        known = set(self.triples)
        derived: list[Triple] = []
        for _ in range(max_rounds):
            new: list[Triple] = []
            for rule in self.triples:
                if (
                    not isinstance(rule.subject, QuantifiedNoun)
                    or rule.subject.quantifier != "forall"
                ):
                    continue
                noun = rule.subject.noun
                for instance in (*self.triples, *derived):
                    if instance.predicate != "is":
                        continue
                    if not isinstance(instance.subject, (Constant, Variable)):
                        continue
                    if _plain(instance.object) != noun:
                        continue
                    candidate = Triple(instance.subject, rule.predicate, rule.object)
                    if candidate not in known and candidate not in new:
                        new.append(candidate)
            if not new:
                break
            known.update(new)
            derived.extend(new)
        return derived

    def closure(self) -> KnowledgeBase:
        return KnowledgeBase([*self.triples, *self.infer()])
