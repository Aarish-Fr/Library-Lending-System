from library_lending.core.errors import ConflictError, AuthenticationError

class EmailAlreadyExistsError(ConflictError):
    def __init__(self, email: str) -> None:
        self.email = email
        super().__init__(f"user with email '{email}' already exist.")

class InvalidCredentialsError(AuthenticationError):
    def __init__(self) -> None:
        super().__init__("Invalid email or password.")

class InvalidTokenError(AuthenticationError):
    def __init__(self):
        super().__init__("Invalid or expired access token.")