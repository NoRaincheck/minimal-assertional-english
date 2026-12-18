# Logic parsing walkthrough

This is an executable walkthrough of the library's general logic-parsing
workflow. It uses a small rule set about scouts rather than testing one parser
method in isolation:

1. parse controlled-English assertions into triples;
1. inspect the resulting logical facts;
1. query explicit facts with `KnowledgeBase`;
1. apply sound universal-instantiation inference; and
1. emit the facts as Datalog for another logic tool.

The example is deliberately deterministic. A quantified rule does not invent a
scout; the separate `Scout1 is a scout.` assertion supplies the instance that
allows the rule to fire.

The Python block below is collected by `pytest-codeblock`. It is marked as an
integration test because it exercises the public parser, knowledge-base,
inference, and emitter together. It is excluded from the default test run;
run it explicitly with:

```sh
uv run pytest -m integration tests/integration/logic/README.md -q
```

<!-- pytestmark: integration -->

```python name=test_logic_parsing_walkthrough
from natural_controlled_english import KnowledgeBase, emitter, parse_nce


# The input is a tiny rule-and-facts knowledge base. The base-form verbs and
# the explicit proper name are part of NCE's intentionally restricted syntax.
knowledge = parse_nce("Every scout is brave. Scout1 is a scout.")

# Parsing produces typed triples, retaining the quantified rule and the named
# instance instead of flattening the text into untyped strings.
assert len(knowledge) == 2
assert knowledge[0].predicate == "is"
assert knowledge[1].subject.name == "scout1"

facts = KnowledgeBase(knowledge)

# Queries see only what was explicitly stated so far.
assert len(facts.ask(subject="scout1", predicate="is", object="brave")) == 0
assert len(facts.ask(subject="scout1", predicate="is", object="scout")) == 1

# Inference instantiates the universal rule for the known Scout1 instance.
derived = facts.infer()
assert len(derived) == 1
assert derived[0].subject.name == "scout1"
assert derived[0].predicate == "is"
assert derived[0].object == "brave"

# A closure combines the original assertions and derived consequences, so
# downstream code can query the completed local theory.
closed = facts.closure()
assert len(closed.ask(subject="scout1", predicate="is", object="brave")) == 1

# The same typed facts can be exported to a logic-oriented representation.
datalog = emitter.emit_datalog(knowledge)
assert "scout(Q" in datalog
assert "is(Q" in datalog
assert "is(c_scout1" in datalog
```
