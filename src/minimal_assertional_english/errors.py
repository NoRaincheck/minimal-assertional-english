"""MAE errors. All inherit ValueError, as specified in PLAN.md Phase 4."""


class MAEError(ValueError):
    """Base class for MAE parse and semantic errors."""


class MAESyntaxError(MAEError):
    """Input does not conform to the MAE grammar."""


class ScopeAmbiguityError(MAEError):
    """Quantifier order would require scope tracking (flat scope violation)."""


class FlatScopeError(ScopeAmbiguityError):
    """A sentence contains both a quantified subject and quantified object."""


class AnaphoraError(MAEError):
    """A pronoun or other context-dependent reference violates MAE statelessness."""


class AgreementError(MAEError):
    """Finite verb form does not agree with MAE's singular subjects."""


class NumberError(AgreementError):
    """A plural or ambiguously-numbered noun was used."""
