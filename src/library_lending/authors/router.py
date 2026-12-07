from fastapi import APIRouter, Depends, Query, Request, status

from library_lending.authors.schemas import AuthorCreate, AuthorUpdate, AuthorResponse
from library_lending.authors.service import AuthorService
from library_lending.authors.repository import AuthorFilters, AuthorSortBy
from library_lending.core.pagination import (
    PaginatedResponse,
    CursorPaginatedResponse,
    cursor_encode,
    cursor_decode,
    build_offset_links,
    build_cursor_link
)
from library_lending.core.sorting import SortOrder
from library_lending.dependencies import get_author_service

router = APIRouter(prefix="/authors", tags=["Authors"])

@router.post("", status_code = status.HTTP_201_CREATED)
def create_author(
    data        : AuthorCreate,
    service     : AuthorService = Depends(get_author_service)   # we used depends because service is not an parameter passed through http request
) -> AuthorResponse:
    
    author = service.create_author(name = data.name, bio = data.bio)
    return AuthorResponse.model_validate(author)

@router.get("")
def list_authors(
    request         : Request,
    limit           : int = Query(default=20, ge=1, le=100, description="items per page"),
    offset          : int = Query(default=0, ge=0, description="items to skip"),
    exact_name      : str | None = Query(default=None, max_length=100),
    bio_contains    : str | None = Query(default=None, max_length=150),
    sort_by         : AuthorSortBy = Query(default=AuthorSortBy.id),
    sort_order      : SortOrder = Query(SortOrder.asc),
    service         : AuthorService = Depends(get_author_service)
) -> PaginatedResponse[AuthorResponse]:

    filters = AuthorFilters(exact_name = exact_name, bio_contains = bio_contains)

    result = service.list_authors(
        limit       = limit,
        offset      = offset,
        filters      = filters,
        sort_by     = sort_by,
        sort_order  = sort_order
    )

    next_url, prev_url = build_offset_links(
        request.url, limit=limit, offset=offset, total_items=result.total_items
    )

    return PaginatedResponse[AuthorResponse](
        items       = [AuthorResponse.model_validate(author) for author in result.items],        # we are using list comprehension here because the PaginatedResponse expects a pydantic AuthorResponse (ie: Generic[T]), and the result.items returns a list of authors, but model_validate only works for single entity so we loop through each author, change it into pydantic model and put it into the itmes list
        total       = result.total_items,
        limit       = limit,
        offset      = offset,
        next_url    = next_url,
        prev_url    = prev_url
    )

@router.get("/cursor")
def list_authors_cursor(
    request         : Request,
    limit           : int = Query(default = 20, ge=1, le=100, description="items per page"),
    cursor          : str | None = Query(default=None, description="token from the previous page"),
    exact_name      : str | None = Query(default=None, max_length=100),
    bio_contains    : str | None = Query(default=None, max_length=150),
    service         : AuthorService = Depends(get_author_service)
) -> CursorPaginatedResponse[AuthorResponse]:

    cursor_id = cursor_decode(cursor) if cursor is not None else None
    filters = AuthorFilters(exact_name=exact_name, bio_contains=bio_contains)

    result = service.list_authors_cursor(
        limit       = limit,
        cursor_id   = cursor_id,
        filters      = filters 
    )

    next_cursor = cursor_encode(result.items[-1].id) if result.has_next_item else None
    next_url    = build_cursor_link(request.url, limit=limit, next_cursor=next_cursor)

    return CursorPaginatedResponse[AuthorResponse](
        items           = [AuthorResponse.model_validate(author) for author in result.items],
        limit           = limit,
        next_cursor     = next_cursor,
        next_url        = next_url
    )

@router.get("/{author_id}")
def get_author(
    author_id: int, 
    service : AuthorService = Depends(get_author_service)
) -> AuthorResponse:

    author = service.get_author(author_id)

    return AuthorResponse.model_validate(author)

@router.patch("/{author_id}")
def update_author(
    author_id   : int,
    data        : AuthorUpdate,
    service     : AuthorService = Depends(get_author_service)        
) -> AuthorResponse:

    fields_to_update = data.model_dump(exclude_unset=True)      # model_dump converts the Pydantic into a plain DIct, exculde_unset only keeps those fields which the user send and remove those which are none
    author = service.update_author(author_id=author_id, fields_to_update=fields_to_update)

    return AuthorResponse.model_validate(author)

@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_author(
    author_id   : int,
    service     : AuthorService = Depends(get_author_service)
) -> None:
    service.delete_author(author_id)



