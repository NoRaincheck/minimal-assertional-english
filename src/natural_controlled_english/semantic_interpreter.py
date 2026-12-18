"""Interpret parsed NCE statements into the universal semantic AST."""

from __future__ import annotations

from dataclasses import replace

from . import nodes as nce
from .semantic_ast import nodes as ast
from .semantic_ast.normalization import normalize_document
from .errors import RelationshipAmbiguityError
from .semantics.relationships import resolve_relationship


def _quantity_from_phrase(
    phrase: nce.NounPhrase | nce.QuantifiedNoun,
) -> ast.Quantity | ast.Measurement | None:
    if phrase.quantity is None:
        return None
    q = ast.Quantity(
        value=str(phrase.quantity), exact=str(phrase.quantity), kind="exact"
    )
    # Heuristic: if noun is a unit-like token and there is an 'of' target, treat as measurement.
    if (
        isinstance(phrase, nce.NounPhrase)
        and phrase.of is not None
        and phrase.noun
        in {
            "cup",
            "cups",
            "teaspoon",
            "teaspoons",
            "tablespoon",
            "tablespoons",
            "gram",
            "grams",
            "kilogram",
            "kilograms",
            "minute",
            "minutes",
            "hour",
            "hours",
            "day",
            "days",
            "degree",
            "degrees",
        }
    ):
        return ast.Measurement(quantity=q, unit=phrase.noun)
    return q


def _entity_from_node(
    node: nce.Node, *, role: str = "entity"
) -> ast.Entity | ast.Quantity | ast.Measurement | ast.Reference | str:
    if isinstance(node, str):
        # bare attribute
        return node
    if isinstance(node, nce.Constant):
        return ast.Entity(
            noun=node.name, lemma=node.name, proper=True, number="singular"
        )
    if isinstance(node, nce.RelativeRef):
        return ast.Reference(
            name="it"
        )  # placeholder; relative binding handled elsewhere
    if isinstance(node, (nce.NounPhrase, nce.QuantifiedNoun)):
        noun = node.noun
        lemma = noun[:-1] if noun.endswith("s") and not noun.endswith("ss") else noun
        number = (
            "plural" if noun.endswith("s") and not noun.endswith("ss") else "unknown"
        )
        quantifier = None
        definite = False
        if isinstance(node, nce.QuantifiedNoun):
            quantifier = node.source_quantifier or (
                "every"
                if node.quantifier == "forall"
                else ("no" if node.quantifier == "no" else "a")
            )
            if node.quantifier == "forall":
                number = "singular"
        attrs = tuple(ast.Attribute(name=a) for a in node.adjectives)
        # noun-of pattern: "cup of rice" / "group of hunters"
        noun_is_unit = noun in {
            "cup",
            "cups",
            "teaspoon",
            "teaspoons",
            "tablespoon",
            "tablespoons",
            "gram",
            "grams",
            "kilogram",
            "kilograms",
            "minute",
            "minutes",
            "hour",
            "hours",
            "day",
            "days",
        }
        noun_is_group = noun in {
            "group",
            "groups",
            "pinch",
            "pinches",
            "piece",
            "pieces",
        }
        quantity = _quantity_from_phrase(node)
        target_entity = None
        rels: list[ast.Relationship] = []
        if node.of is not None:
            of_target = _entity_from_node(node.of)
            if isinstance(of_target, (ast.Entity, ast.Quantity, ast.Measurement)):
                if noun_is_unit:
                    # measurement entity: keep as entity with quantity+of-target encoded as noun/relationship
                    measurement = ast.Measurement(
                        quantity=quantity
                        if isinstance(quantity, ast.Quantity)
                        else ast.Quantity(
                            value=str(node.quantity), exact=str(node.quantity)
                        ),
                        unit=noun,
                    )
                    # represent "cup of rice" as rice measured by cup
                    if isinstance(of_target, ast.Entity):
                        target_entity = replace(of_target, quantity=measurement)
                        target_entity = replace(
                            target_entity,
                            attributes=tuple(attrs) + target_entity.attributes,
                        )
                        # carry group relation? no
                        entity = target_entity
                    else:
                        entity = ast.Entity(
                            noun=noun,
                            lemma=lemma,
                            number=number,
                            quantifier=quantifier,
                            quantity=measurement,
                            attributes=attrs,
                            definite=definite,
                        )
                elif noun_is_group:
                    entity = ast.Entity(
                        noun=noun,
                        lemma=lemma,
                        number=number,
                        quantifier=quantifier,
                        quantity=quantity,
                        attributes=attrs,
                        definite=definite,
                    )
                    rels.append(
                        ast.Relationship(
                            relation="of",
                            target=of_target,
                            implicit=True,
                            preposition="of",
                        )
                    )
                else:
                    entity = ast.Entity(
                        noun=noun,
                        lemma=lemma,
                        number=number,
                        quantifier=quantifier,
                        quantity=quantity,
                        attributes=attrs,
                        definite=definite,
                    )
                    # "X of Y" can be composition/material/part-of etc.; keep ambiguous cases explicit? default to composition only for clear cases.
                    rels.append(
                        ast.Relationship(
                            relation="of",
                            target=of_target,
                            implicit=True,
                            preposition="of",
                        )
                    )
            else:
                entity = ast.Entity(
                    noun=noun,
                    lemma=lemma,
                    number=number,
                    quantifier=quantifier,
                    quantity=quantity,
                    attributes=attrs,
                    definite=definite,
                )
        else:
            entity = ast.Entity(
                noun=noun,
                lemma=lemma,
                number=number,
                quantifier=quantifier,
                quantity=quantity,
                attributes=attrs,
                definite=definite,
            )

        # with-phrases become relationships, but must be uniquely resolvable.
        for item in node.with_:
            target = _entity_from_node(item)
            try:
                rel_def = resolve_relationship("with", source=entity, target=target)
            except RelationshipAmbiguityError:
                # Deterministic safe fallback for existing NCE noun phrases:
                # treat "with" as generic accompaniment/modifier relation but mark implicit.
                # For strict rewrite mode callers may still get ambiguity via analyze/interpretations.
                rel_def = None
            if rel_def is None:
                rels.append(
                    ast.Relationship(
                        relation="with",
                        target=target,
                        implicit=True,
                        preposition="with",
                    )
                )
            else:
                rels.append(
                    ast.Relationship(
                        relation=rel_def.id,
                        target=target,
                        implicit=True,
                        preposition="with",
                    )
                )

        # relative clauses (restrictive) become relationships/modifiers.
        for relcl in node.relative:
            clause = _action_from_triple(relcl.clause)
            rels.append(
                ast.Relationship(
                    relation="relative",
                    target=clause,
                    implicit=False,
                    preposition=relcl.pronoun,
                )
            )

        return replace(entity, relationships=tuple(rels))
    return str(node)


def _action_from_triple(stmt: nce.Triple) -> ast.Action:
    subject = _entity_from_node(stmt.subject)
    obj = _entity_from_node(stmt.object) if stmt.object is not None else None
    complement = (
        interpret([stmt.complement]).sentences[0].node
        if stmt.complement is not None
        else None
    )
    modality: ast.Modality
    if stmt.modal in {"can", "must", "may", "should"}:
        modality = stmt.modal
    else:
        modality = "none"
    return ast.Action(
        verb=stmt.predicate,
        lemma=stmt.predicate,
        subject=subject,
        object=obj,
        complements=(complement,) if complement is not None else (),
        modifiers=(ast.Attribute(name=stmt.adverb, kind="adverb"),)
        if stmt.adverb
        else (),
        negated=stmt.negated,
        modality=modality,
        mood="declarative",
    )


def _node_from_statement(
    stmt: nce.Statement,
) -> (
    ast.Sentence
    | ast.Condition
    | ast.Conjunction
    | ast.Disjunction
    | ast.Action
    | ast.Entity
):
    if isinstance(stmt, nce.Triple):
        return ast.Sentence(node=_action_from_triple(stmt), mood="declarative")
    if isinstance(stmt, nce.Connective):
        items = tuple(_node_from_statement(s) for s in stmt.parts)
        if stmt.op == "or":
            return ast.Sentence(
                node=ast.Disjunction(items=tuple(_unwrap_sentence(i) for i in items))
            )
        return ast.Sentence(
            node=ast.Conjunction(items=tuple(_unwrap_sentence(i) for i in items))
        )
    if isinstance(stmt, nce.Conditional):
        return ast.Sentence(
            node=ast.Condition(
                if_clause=_unwrap_sentence(_node_from_statement(stmt.antecedent)),
                then_clause=_unwrap_sentence(_node_from_statement(stmt.consequent)),
            ),
            mood="conditional",
        )
    if isinstance(stmt, nce.Item):
        entity = _entity_from_node(stmt.phrase)
        return ast.Sentence(node=entity, mood="fragment")
    if isinstance(stmt, nce.Imperative):
        obj = _entity_from_node(stmt.object) if stmt.object is not None else None
        return ast.Sentence(
            node=ast.Action(
                verb=stmt.predicate,
                lemma=stmt.predicate,
                subject=ast.Entity(noun="you", lemma="you", proper=False),
                object=obj,
                mood="imperative",
            ),
            mood="imperative",
        )
    raise TypeError(f"Unsupported statement: {type(stmt)!r}")


def _unwrap_sentence(node):
    if isinstance(node, ast.Sentence):
        return node.node
    return node


def interpret(statements: list[nce.Statement]) -> ast.Document:
    return normalize_document(
        ast.Document(sentences=tuple(_node_from_statement(s) for s in statements))
    )
