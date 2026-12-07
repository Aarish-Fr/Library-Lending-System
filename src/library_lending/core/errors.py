class DomainError(Exception):
    def __init__(self, message : str):
        self.message = message
        super().__init__(self.message)

class NotFoundError(DomainError):
    """404: Resource does not exist."""


class ConflictError(DomainError):
    """409: Resource state conflict (e.g., duplicate unique field)."""


class BusinessRuleViolation(DomainError):
    """422: Request is well-formed, but violates a domain business rule."""

class BadRequestError(DomainError):
    """400: Malformed or tempered client input (eg: invalid cursor)"""

class AuthenticationError(DomainError):
    """401: Missing, invalid or expired credentials"""