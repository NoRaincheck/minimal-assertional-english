"""Render universal semantic AST nodes to controlled English.

This is a deterministic renderer for the currently supported AST subset.
"""

from __future__ import annotations

from .semantic_ast import nodes as ast


def _cap(text: str) -> str:
    return text[:1].upper() + text[1:] if text else text


def _render_quantity(node: ast.Quantity | ast.Measurement | None) -> str:
    if node is None:
        return ""
    if isinstance(node, ast.Measurement):
        q = _render_quantity(node.quantity)
        unit = node.unit or ""
        return " ".join(p for p in [q, unit] if p).strip()
    if node.kind == "range" and node.lower and node.upper:
        return f"{node.lower} to {node.upper}"
    if node.kind == "at_least" and node.value:
        return f"at least {node.value}"
    if node.kind == "at_most" and node.value:
        return f"no more than {node.value}"
    if node.approximate and node.value:
        return f"approximately {node.value}"
    return node.value or node.exact or ""


def render_node(node, *, mode: str = "canonical") -> str:
    if node is None:
        return ""
    if isinstance(node, str):
        return node
    if isinstance(node, ast.Document):
        parts = [render_node(s, mode=mode) for s in node.sentences]
        separator = (
            "\n\n"
            if any(isinstance(s, ast.NarrativeSentence) for s in node.sentences)
            else "\n"
        )
        return separator.join(p for p in parts if p)
    if isinstance(node, ast.Sentence):
        text = render_node(node.node, mode=mode)
        if not text:
            return ""
        if node.mood == "imperative":
            return _cap(text) + "."
        return _cap(text) + "."
    if isinstance(node, ast.NarrativeSentence):
        return node.surface
    if isinstance(node, ast.Condition):
        cond = render_node(node.if_clause, mode=mode)
        then = render_node(node.then_clause, mode=mode)
        text = f"If {cond}, then {then}"
        if node.else_clause is not None:
            text += f"; otherwise, {render_node(node.else_clause, mode=mode)}"
        return text
    if isinstance(node, ast.Conjunction):
        return " and ".join(render_node(i, mode=mode) for i in node.items)
    if isinstance(node, ast.Disjunction):
        return " or ".join(render_node(i, mode=mode) for i in node.items)
    if isinstance(node, ast.Sequence):
        return " then ".join(render_node(i, mode=mode) for i in node.items)
    if isinstance(node, ast.Negation):
        return f"not {render_node(node.scope, mode=mode)}"
    if isinstance(node, ast.Entity):
        return _render_entity(node, mode=mode)
    if isinstance(node, ast.Action):
        return _render_action(node, mode=mode)
    if isinstance(node, ast.Relationship):
        marker = node.relation
        if mode == "explicit":
            from .semantics.relationships import _BY_ID

            rel = _BY_ID.get(node.relation)
            if rel and rel.explicit_forms:
                marker = rel.explicit_forms[0]
            elif node.preposition:
                marker = node.preposition
        elif node.implicit and node.preposition:
            marker = node.preposition
        return f"{marker} {render_node(node.target, mode=mode)}".strip()
    if isinstance(node, ast.Quantity):
        return _render_quantity(node)
    if isinstance(node, ast.Measurement):
        return _render_quantity(node)
    if isinstance(node, ast.Reference):
        return node.name
    if isinstance(node, ast.Attribute):
        return str(node.name)
    return str(node)


def _article_for(noun: str) -> str:
    return "an" if noun[:1].lower() in "aeiou" else "a"


def _render_entity(node: ast.Entity, *, mode: str) -> str:
    parts: list[str] = []
    # quantity/measurement
    if isinstance(node.quantity, (ast.Measurement, ast.Quantity)):
        parts.append(_render_quantity(node.quantity))
    # determiner/quantifier
    quant = node.quantifier
    if quant and not parts:
        parts.append(quant)
    elif not quant and not parts and not node.proper and node.number != "plural":
        # avoid adding article when quantity already acts as determiner
        pass
    for attr in node.attributes:
        parts.append(attr.name if isinstance(attr, ast.Attribute) else str(attr))
    parts.append(node.noun if not node.proper else node.noun.capitalize())
    text = " ".join(p for p in parts if p).strip()
    if node.proper:
        # keep proper noun capitalization; remove accidental article
        return node.noun[:1].upper() + node.noun[1:]
    # attach relationships
    for rel in node.relationships:
        if rel.relation == "relative":
            # render relative clause
            if isinstance(rel.target, ast.Action):
                text += f" that {_render_action(rel.target, mode=mode, include_subject=False)}"
            else:
                text += f" that {render_node(rel.target, mode=mode)}"
        else:
            text += " " + render_node(rel, mode=mode)
    # add article for bare singular common entities in some cases
    if (
        not node.proper
        and not quant
        and not isinstance(node.quantity, (ast.Quantity, ast.Measurement))
        and node.number != "plural"
    ):
        # no article by default; caller/context can decide
        pass
    return text


def _render_action(node: ast.Action, *, mode: str, include_subject: bool = True) -> str:
    parts: list[str] = []
    if include_subject and node.subject is not None:
        parts.append(render_node(node.subject, mode=mode))

    verb = node.verb
    modal = node.modality
    if node.mood == "imperative":
        parts.append(verb)
    else:
        # simple present / base form as used by NCE
        if modal != "none":
            parts.append(modal)
            if node.negated:
                parts.append("not")
            parts.append(verb)
        else:
            if node.negated:
                # copula special-case
                if verb in {"is", "are"}:
                    parts.append(verb)
                    parts.append("not")
                else:
                    parts.append("do")
                    parts.append("not")
                    parts.append(verb)
            else:
                parts.append(verb)
    if node.mood == "imperative" and not include_subject:
        parts.append(node.verb)
    if node.object is not None:
        parts.append(render_node(node.object, mode=mode))
    for comp in node.complements:
        # A sentential complement is introduced by ``that`` in the source
        # grammar.  Keep that marker in canonical and natural output so the
        # rendered text remains parseable and round-trips semantically.
        # The current AST stores complement clauses as their contained action
        # (rather than retaining a separate clause wrapper), so every action
        # complement here originated after the grammar's ``that`` marker.
        parts.append(f"that {render_node(comp, mode=mode)}")
    for rel in node.relationships:
        parts.append(render_node(rel, mode=mode))
    return " ".join(p for p in parts if p).strip()
