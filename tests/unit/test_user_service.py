import pytest

from library_lending.users.models import User
from library_lending.users.errors import EmailAlreadyExistsError, InvalidCredentialsError, InvalidTokenError
from library_lending.users.service import UserService
from library_lending.users.security import verify_password, decode_access_token, create_access_token
from tests.fakes.unit_of_work import FakeUnitOfWork

@pytest.fixture
def uow() -> FakeUnitOfWork:
    return FakeUnitOfWork()

@pytest.fixture
def service(uow: FakeUnitOfWork) -> UserService:
    return UserService(uow)

def test_register_returns_user_with_hashed_password(
        service     : UserService,
        uow         : FakeUnitOfWork
    ) -> None:

    user_email      = "test@gmail.com"
    user_password   = "Password-1234"
    
    user = service.register(user_email, user_password)

    assert user.id              == 1
    assert user.email           == user_email
    assert user.hashed_password != user_password
    assert verify_password(user_password, user.hashed_password) is True
    assert uow.committed is True

def test_register_duplicate_email_raises_error(
        service     : UserService,
        uow         : FakeUnitOfWork
    ) -> None:
    user = service.register("test@gmail.com", "Password-1234")

    with pytest.raises(EmailAlreadyExistsError):
        service.register("test@gmail.com", "Password-1234")

    assert uow.committed is False

def test_login_returns_token_for_valid_credentials(service: UserService ) -> None:
    user = service.register("test@gmail.com", "Password-1234")
    token = service.login("test@gmail.com", "Password-1234")

    assert decode_access_token(token) == user.id

def test_login_wrong_password_raises_error(service: UserService) -> None:
    user = service.register("test@gmail.com", "Password-1234")

    with pytest.raises(InvalidCredentialsError):
        service.login("test@gmail.com", "Password-12345")

def test_login_unknown_email_raises(service: UserService) -> None:
    with pytest.raises(InvalidCredentialsError):
        service.login("test@gmail.com", "Password-1234")

def test_valid_token_returns_user(service: UserService) -> None:
    user = service.register("test@gmail.com", "Password-1234")
    token = service.login("test@gmail.com", "Password-1234")
    authenticated_user = service.authenticate_token(token)

    assert authenticated_user.id == user.id
    assert authenticated_user.email == user.email

def test_valid_token_of_unknown_user_raises_error(service: UserService) -> None:
    service.register("test@gmail.com", "Password-1234")
    token = create_access_token(999)

    with pytest.raises(InvalidTokenError):
        service.authenticate_token(token)

def test_invalid_token_raises_error(service: UserService) -> None:
    with pytest.raises(InvalidTokenError):
        service.authenticate_token("abcdefghijklmnopqurstuwxyz")