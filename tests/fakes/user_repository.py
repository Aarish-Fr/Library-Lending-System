import copy
from datetime import datetime, timezone
from library_lending.users.models import User
from library_lending.users.repository import AbstractUserRepository

class InMemoryUserRepository(AbstractUserRepository):

    def __init__(self) -> None:
        self._storage    : dict[int, User] = {}
        self._next_id    : int = 1

    def add(self, user : User) -> User:
        if user.id is None:
            user.id = self._next_id
            self._next_id += 1

        if user.created_at is None:
            user.created_at = datetime.now(timezone.utc)

        self._storage[user.id] = user

        return user

    def get(self, user_id: int) -> User | None:
        return self._storage.get(user_id)

    def get_by_email(self, email: str) -> User | None:
        for user in self._storage.values():
            if user.email == email:
                return user
        return None

    def snapshot(self) -> dict[int, User]:
        return copy.deepcopy(self._storage)

    def restore(self, snapshot: dict[int, User]) -> None:
        self._storage = copy.deepcopy(snapshot)