from library_lending.users.repository import AbstractUserRepository
from library_lending.core.unit_of_work import AbstractUnitOfWork

class AbstractUserUnitOfWork(AbstractUnitOfWork):
    users   : AbstractUserRepository