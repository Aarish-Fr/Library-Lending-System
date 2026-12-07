from sqlalchemy import select
from sqlalchemy.orm import Session

from library_lending.users.models import User
from library_lending.users.repository import AbstractUserRepository

class SqlUserRepository(AbstractUserRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, user: User) -> User:
        self.session.add(user)
        self.session.flush()
        return user

    def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)

        return self.session.scalar(stmt)

    def get(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)