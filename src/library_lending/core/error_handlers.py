from typing import Any
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from library_lending.core.errors import (
    BadRequestError,
    NotFoundError,
    ConflictError,
    BusinessRuleViolation,
    AuthenticationError,
    DomainError
)

# Mapping python DomainError classes to relevant status code. because as they are in pure python, they dont know which status_code to show when they are raised
_ERROR_STATUS_CODES:    dict[type[DomainError], int] = {
    NotFoundError           : 404,
    BadRequestError         : 400,
    ConflictError            : 409,
    BusinessRuleViolation   : 422,
    AuthenticationError     : 401
}

def _status_for (exc: DomainError) -> int:
    # __mro__ is Method Respolution Order
    # it is a tuple that list the class entire family tree,
    # starting from the child and moving upto the the parent
    for cls in type(exc).__mro__:
        if cls in _ERROR_STATUS_CODES:
            return _ERROR_STATUS_CODES[cls]

    # safety net: if an unrecognised error got raised which is not in _ERROR_STATUS_CODES dict, we savely raised 500 status code
    return 500

# Custom error envelope
def _error_response(
        status_code     : int,
        message         : str,
        detail          : Any = None,
        headers         : dict[str, str] | None = None
) -> JSONResponse:
    return JSONResponse(
        status_code     = status_code,
        content         = {
            "success"       : False,
            "status_code"   : status_code,
            "message"       : message,
            "detail"        : detail
        },
        headers         = headers
    )

# Custom error-envolpe for Domain Errors from our service and core:
# since fastapi and starllete error_handlers are written as async, so we we also write them as async
async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
    #if someone try to access a protected route without token/invalid_token/expired_token, the endpoint will response with WWW-Authenticate because the error_handler will attach it to the response
    headers = {"WWW-Authenticate": "Bearer"} if isinstance(exc, AuthenticationError) else None
    return _error_response(_status_for(exc), exc.message, headers=headers)

# Catches the error before our router get exectued. it check for invalid url, or invalid API calls which doesnt exist
async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    return _error_response(exc.status_code, str(exc.detail), headers = exc.headers)

# Catches Pydnatic schema erros, query and path parameters errors
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:

    # error return by pydantic is not human readable, it is designed for machines. so we make it clean
    simplified_error = [
        # loc looks like ("body", "author", "name") or ("query", "limit").
        # [1:] drops the first part ("body"/"query"/"path"), and the rest is joined
        # with dots, so author.name and publisher.name stay distinguishable.
        # str() is needed because list positions are integers: ("body", "items", 0, "name").
        {
            "field" : ".".join(str(loc_part) for loc_part in err["loc"][1:]),  # excluding the first part as it is body
            "error" : err["msg"]
        }
        for err in exc.errors()
    ]

    return _error_response(422, "Invalid input data", detail=simplified_error)

# registering all these custom handlers to fastapi app when called from main.py:
def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DomainError, domain_error_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)