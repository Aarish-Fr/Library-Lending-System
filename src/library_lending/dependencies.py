from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from library_lending.sql_unit_of_work import SqlUnitOfWork
from library_lending.core.database import SessionFactory
from library_lending.authors.service import AuthorService
from library_lending.users.models import User
from library_lending.users.errors import InvalidTokenError
from library_lending.users.service import UserService

# this func creates the sqluow object.
# Note: it just creates an empty box, it doesnt open database connection.
def get_uow() -> SqlUnitOfWork:
    return SqlUnitOfWork(SessionFactory)

# this func takes the newly created uow, and plugs it into the Author service and handsover the ready-to-use service to router
def get_author_service(uow: SqlUnitOfWork = Depends(get_uow)) -> AuthorService:
    return AuthorService(uow)

def get_user_service(uow: SqlUnitOfWork = Depends(get_uow)) -> UserService:
    return UserService(uow)

# it extract the token out of the client request.
# __call__ function takes the incoming request and fastapi passes that request automatically 
# it returns the credentials obejct which has .scheme(Bearer) and .credentials(token)
bearer_scheme = HTTPBearer(auto_error=False)

def get_current_user(
    credentials     : HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    service         : UserService = Depends(get_user_service)
) -> User:
    if credentials is None:
        raise InvalidTokenError()

    token = credentials.credentials

    return service.authenticate_token(token)