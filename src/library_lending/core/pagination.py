import base64
from typing import Generic, TypeVar
from pydantic import BaseModel
from starlette.datastructures import URL

from library_lending.core.errors import BadRequestError

class InvalidCursorError(BadRequestError):
    def __init__(self) -> None:
        super().__init__("Invalid cursor token.")

# the below T is a "Type-Variable". it is a placeholder which tell that whenever you see
# a T, know that i will place a actual class in its place later.
T = TypeVar("T")

class PaginatedResponse(BaseModel, Generic[T]):
    items       : list[T]
    total       : int
    limit       : int
    offset      : int
    next_url    : str | None = None
    prev_url    : str | None = None

class CursorPaginatedResponse(BaseModel, Generic[T]):
    items       : list[T]
    limit       : int
    next_cursor : str | None = None
    next_url    : str | None = None

def cursor_encode(db_id: int) -> str:
    encoded_bytes = base64.urlsafe_b64encode(str(db_id).encode("utf-8"))
    return encoded_bytes.decode("utf-8")

def cursor_decode(token: str) -> int:
    try:
        decoded_bytes = base64.urlsafe_b64decode(token.encode("utf-8"))
        cursor_id = int(decoded_bytes.decode("utf-8"))

        if cursor_id <= 0:
            raise ValueError("Cursor ID must be a positive integer")
        return cursor_id
    except ValueError:
        raise InvalidCursorError() from None  # This from none ensures that the rest of the errors which falls into the category of ValueError must not scream with message of invalidCursor 

def build_offset_links(
        url         : URL,
        limit       : int,
        offset      : int,
        total_items : int
) -> tuple[str | None, str | None]:

    next_url = None
    if offset + limit < total_items:
        next_url = str(url.include_query_params(limit = limit, offset = offset + limit))

    prev_url = None
    if offset > 0:
        prev_url = str(url.include_query_params(limit = limit, offset = max(0, offset - limit)))

    return next_url, prev_url

def build_cursor_link(
        url         : URL,
        limit       : int,
        next_cursor : str | None 
) -> str | None:

    if next_cursor is None:
        return None

    return str(url.include_query_params(limit = limit, cursor = next_cursor))
