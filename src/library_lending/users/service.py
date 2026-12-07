from library_lending.users.models import User
from library_lending.users.errors import InvalidCredentialsError, EmailAlreadyExistsError, InvalidTokenError
from library_lending.users.security import hash_password, verify_password, create_access_token, decode_access_token
from library_lending.users.unit_of_work import AbstractUserUnitOfWork

class UserService:
    def __init__(self, uow: AbstractUserUnitOfWork) -> None:
        self.uow = uow

    def register(self, email: str, password: str) -> User:
        hashed = hash_password(password)

        with self.uow:
            if self.uow.users.get_by_email(email) is not None:
                raise EmailAlreadyExistsError(email)

            user = User(email=email, hashed_password=hashed)
            self.uow.users.add(user)
            self.uow.commit()
            return user

    def login(self, email: str, password: str) -> str:
        with self.uow:
            user = self.uow.users.get_by_email(email)

            if user is None or not verify_password(password, user.hashed_password):
                raise InvalidCredentialsError()

            token = create_access_token(user.id)
            return token

    def authenticate_token(self, token: str) -> User:
        user_id = decode_access_token(token)

        with self.uow:
            user = self.uow.users.get(user_id)
            if user is None:
                raise InvalidTokenError()
            
            return user