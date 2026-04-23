class DomainException(Exception):
    """Base para todas las excepciones de negocio."""


class NotFoundError(DomainException):
    pass


class ConflictError(DomainException):
    pass


class UnauthorizedError(DomainException):
    pass


class ValidationError(DomainException):
    pass


class InsufficientFundsError(DomainException):
    pass