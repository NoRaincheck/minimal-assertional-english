# Documentation

This project has two related language surfaces. They should not be read as
two competing specifications.

## Start with the language target

[`NATURAL_ENGLISH_SPEC.md`](../NATURAL_ENGLISH_SPEC.md) is the normative
language target. It describes the natural-English-first subset this project is
working towards: readable prose, recursive structure, discourse context,
dialogue, relationships, quantification, and deterministic interpretation.

The target is intentionally broader than the strict parser that exists today.
The specification says what the language should mean and what the finished
system must guarantee. It does not imply that every section is already
implemented.

## Then check the current boundary

[`nce-implementation.md`](nce-implementation.md) is the implementation status
document. It records what the public `ControlledEnglish` facade currently
accepts, what metadata it preserves, and which vertical slices remain.

[`spec.md`](spec.md) is the reference for the strict, assertion-oriented NCE
dialect. It is useful when writing short machine-readable assertions or when
working with the legacy `parse_nce()` and emitter APIs. It is not the complete
natural-English target.

[`plan.md`](plan.md) records the earlier unique-parse design work for the
controlled grammar. Treat it as architectural history and an implementation
roadmap, not as an alternative language contract.

## The central distinction

Natural English is the authoring goal. Determinism is the semantic constraint.
The project should accept prose that an English-speaking author would naturally
write, but it must reject an input when its meaning cannot be established
uniquely. When the runtime cannot yet model a construction compositionally, the
implementation document must say so instead of silently claiming full support.
