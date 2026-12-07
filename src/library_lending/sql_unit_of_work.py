from sqlalchemy.orm import Session, sessionmaker

from library_lending.authors.unit_of_work import AbstractAuthorUnitOfWork
from library_lending.authors.sql_repository import SqlAuthorRepository
from library_lending.users.unit_of_work import AbstractUserUnitOfWork
from library_lending.users.sql_repository import SqlUserRepository

class SqlUnitOfWork(AbstractAuthorUnitOfWork, AbstractUserUnitOfWork):

    def __init__ (self, session_factory: sessionmaker[Session]) -> None:
        # this just hold a session making machine. it doesnt generate any session yet.
        self.session_factory = session_factory
        self.session    : Session | None = None

    def __enter__(self) -> "SqlUnitOfWork":
        # runs when the with block starts
        self.session = self.session_factory()               # creates the session
        self.authors = SqlAuthorRepository(self.session)    # creates the repo, the repo shares the same session which this class created
        self.users   = SqlUserRepository(self.session)
        
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        
        try:
            # rollback only when exception occurs.
            if exc_type is not None:
                self.rollback()

        finally:
            if self.session is not None:
                self.session.close()    # close() also discards any uncommited changes in the memory. 
                self.session = None

    def commit(self) -> None:
        if self.session is not None:
            self.session.commit()

    def rollback(self) -> None:
        if self.session is not None:
            self.session.rollback()
        