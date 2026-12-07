from library_lending.core.errors import NotFoundError, BusinessRuleViolation

class AuthorNotFound(NotFoundError):
    def __init__ (self, author_id : int):
        self.author_id = author_id
        super().__init__(f"Author with id {author_id} was not found.")

class InvalidAuthorFieldsError(BusinessRuleViolation):
    def __init__(self, fields: set[str] | list[str]) -> None:
        self.fields = sorted(fields)
        super().__init__(f"Cannot update fields: {self.fields}")