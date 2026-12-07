from library_lending.core.unit_of_work import AbstractUnitOfWork
from library_lending.authors.repository import AbstractAuthorRepository

class AbstractAuthorUnitOfWork(AbstractUnitOfWork):
    authors     : AbstractAuthorRepository