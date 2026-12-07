from library_lending.authors.unit_of_work import AbstractAuthorUnitOfWork
from library_lending.users.unit_of_work import AbstractUserUnitOfWork
from tests.fakes.author_repository import InMemoryAuthorRepository
from tests.fakes.user_repository import InMemoryUserRepository

class FakeUnitOfWork(AbstractAuthorUnitOfWork, AbstractUserUnitOfWork):
    authors     : InMemoryAuthorRepository  # tell tools the exact fake type
    users       : InMemoryUserRepository

    def __init__(self) -> None:
        self.authors                    = InMemoryAuthorRepository()
        self.users                      = InMemoryUserRepository()
        self.committed          : bool  = False
        self._saved_authors             = self.authors.snapshot()       # holds the current state of the table, so that if first commit fails, we get the correct data by rollback
        self._saved_users               = self.users.snapshot()

    def __enter__(self) -> "FakeUnitOfWork":
        
        # we set teh commited to false, so that if we forgot to commit and leaves the with lock, than rollback will delete all the unsaved/uncommited changes 
        self.committed = False
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
    # The fake has no session.close() to throw away uncommitted work,
    # so rollback is the only thing that does it. Always run it.
        self.rollback()

    def commit (self) -> None:
        self._saved_authors = self.authors.snapshot()
        self._saved_users = self.users.snapshot()
        self.committed = True

    def rollback(self) -> None:
        self.authors.restore(self._saved_authors)
        self.users.restore(self._saved_users)