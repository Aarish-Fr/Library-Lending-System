from abc import ABC, abstractmethod

from library_lending.users.models import User

class AbstractUserRepository(ABC):
    @abstractmethod
    def add(self, user: User) -> User:
        """
            Adds a new User to the repository
        """
        raise NotImplementedError

    @abstractmethod
    def get_by_email(self, email: str) -> User | None:
        """
            Retireve the user using email, used for logging
        """
        raise NotImplementedError

    @abstractmethod
    def get(self, user_id: int) -> User | None:
        """
            retrieve the user using user_id. use in validating a token
        """
        raise NotImplementedError