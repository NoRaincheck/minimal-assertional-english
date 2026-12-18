"""Controlled English / MAE errors.

All errors inherit ValueError for backward compatibility with existing MAE code.
"""


class ControlledEnglishError(ValueError):
    """Base class for controlled English parse/semantic errors."""

    def __init__(
        self,
        message: str = "",
        *,
        text: str | None = None,
        start: int | None = None,
        end: int | None = None,
        expression: str | None = None,
        category: str | None = None,
        candidates: list[dict] | None = None,
        expected: list[str] | None = None,
        failed_constraints: list[str] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.text = text
        self.start = start
        self.end = end
        self.expression = expression
        self.category = category or self.__class__.__name__
        self.candidates = candidates or []
        self.expected = expected or []
        self.failed_constraints = failed_constraints or []

    def to_dict(self) -> dict:
        data = {"error": self.__class__.__name__, "message": self.message}
        for key in (
            "text",
            "start",
            "end",
            "expression",
            "category",
            "candidates",
            "expected",
            "failed_constraints",
        ):
            value = getattr(self, key)
            if value:
                data[key] = value
        return data


# Backward-compatible alias
MAEError = ControlledEnglishError


class LexicalError(ControlledEnglishError):
    pass


class UnknownWordError(LexicalError):
    pass


# Backward-compatible names
InvalidWordError = UnknownWordError


class UnknownPhraseError(LexicalError):
    pass


class SyntaxError_(ControlledEnglishError):
    pass


# Name used in code/tests
MAESyntaxError = SyntaxError_


class SemanticError(ControlledEnglishError):
    pass


class InvalidQuantityError(SemanticError):
    pass


class InvalidUnitError(SemanticError):
    pass


class AmbiguityError(ControlledEnglishError):
    pass


class LexicalAmbiguityError(AmbiguityError):
    pass


class RelationshipAmbiguityError(AmbiguityError):
    pass


class AttachmentAmbiguityError(AmbiguityError):
    pass


class ReferenceAmbiguityError(AmbiguityError):
    pass


class ScopeAmbiguityError(AmbiguityError):
    pass


class FlatScopeError(ScopeAmbiguityError):
    pass


class ValidationError(ControlledEnglishError):
    pass


class AnaphoraError(ValidationError):
    pass


class InvalidVerbError(ValidationError):
    pass


class VariableError(ValidationError):
    pass


class ExtensionError(ControlledEnglishError):
    pass


class ExtensionConflictError(ExtensionError):
    pass


class ExplicitRenderingError(ControlledEnglishError):
    pass


class RoundTripError(ControlledEnglishError):
    pass


class ResourceLimitError(ControlledEnglishError):
    pass


class WordNetUnavailableError(ControlledEnglishError):
    pass
