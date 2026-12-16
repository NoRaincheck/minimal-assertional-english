"""MAE errors. All inherit ValueError, as specified in PLAN.md Phase 4."""


class MAEError(ValueError):
    """Base class for MAE parse and semantic errors."""


class MAESyntaxError(MAEError):
    """Input does not conform to the MAE grammar."""


class AmbiguityError(MAEError):
    """Input has more than one parse tree, or a scope decision was deferred."""


class ScopeAmbiguityError(MAEError):
    """Quantifier order would require scope tracking (flat scope violation)."""


class FlatScopeError(ScopeAmbiguityError):
    """A sentence contains both a quantified subject and quantified object."""


class AnaphoraError(MAEError):
    """A pronoun or other context-dependent reference violates MAE statelessness."""


class InvalidVerbError(MAEError):
    """A verb is outside the closed, base-form MAE lexicon."""


class VariableError(MAEError):
    """A variable-like name was used instead of an explicit proper noun."""


class InvalidWordError(MAEError):
    """A common MAE word is absent from the selected English WordNet."""


class WordNetUnavailableError(MAEError):
    """The configured English WordNet lexicon is not installed locally."""
