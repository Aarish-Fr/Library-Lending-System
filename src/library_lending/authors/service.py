from dataclasses import dataclass
from typing import Any

from library_lending.authors.models import Author
from library_lending.authors.errors import AuthorNotFound, InvalidAuthorFieldsError
from library_lending.authors.repository import AuthorFilters, AuthorSortBy
from library_lending.authors.unit_of_work import AbstractAuthorUnitOfWork
from library_lending.core.sorting import SortOrder

# restricting which fields can be change through the UPDATE busniess logic
_UPDATEABLE_FIELDS = frozenset({"name", "bio"})

# since a method can return only a single thing, so instead of making use of tuple or a dict, which are vulnerable to error, we go with dataclasses
# each class is what is demaned by each of the different pagination, rest of the missing things will get handled by the router
@dataclass(frozen=True)
class AuthorPage:
    items           : list[Author]
    total_items     : int

@dataclass(frozen=True)
class AuthorCursorPage:
    items           : list[Author]
    has_next_item   : bool

class AuthorService:
    def __init__(self, uow: AbstractAuthorUnitOfWork) -> None:      # since uow will be accessd by all the methods, so we instantiate the object in the initalizer
        self.uow = uow

    def create_author(self, name: str, bio: str | None =None) -> Author:
        author = Author(name = name, bio = bio)

        with self.uow:                      # __enter__ method get initiated, a session has been created
            self.uow.authors.add(author)    # since the repository object is stored in the uow [authors: AbstractAuthorRepository], we can access repo methods
            self.uow.commit()
            return author                   # __exit__ method get initiated. rollback() get run

    def get_author(self, author_id: int) -> Author:
        with self.uow:
            author = self.uow.authors.get(author_id)

            if author is None:
                raise AuthorNotFound(author_id)

            return author

    def list_authors(
            self, 
            limit       : int, 
            offset      : int,
            filters      : AuthorFilters = AuthorFilters(),
            sort_by     : AuthorSortBy = AuthorSortBy.id,
            sort_order  : SortOrder = SortOrder.asc
        ) -> AuthorPage:

        with self.uow:

            # collecting the list of authors which the repository send inside an items list varibale
            fetched_authors = self.uow.authors.list_page(
                limit       = limit,
                offset      = offset,
                filters      = filters,
                sort_by     = sort_by,
                sort_order  = sort_order
            )

            # counting the total number of authors we have (with/without filters depending if client send any filters)
            total_items = self.uow.authors.count(filters)

            return AuthorPage(
                items       = fetched_authors,
                total_items = total_items
            )
        
    def list_authors_cursor(
            self, 
            limit           : int, 
            cursor_id       : int | None = None, 
            filters          : AuthorFilters = AuthorFilters()
        ) -> AuthorCursorPage:

        with self.uow:
            fetched_authors = self.uow.authors.list_after(
                limit       = limit + 1,        # asking for one extra row, if it comes means another item exist
                cursor_id   = cursor_id,
                filters      = filters
            )

            return AuthorCursorPage(
                items           = fetched_authors[:limit],
                has_next_item   = len(fetched_authors) > limit
            )

    def update_author(
            self,
            author_id       : int,
            fields_to_update : dict[str, Any]   
    ) -> Author:

        # performing SET operation: return fields which are in the left but not in the right
        invalid_fields = fields_to_update.keys() - _UPDATEABLE_FIELDS

        if invalid_fields:
            raise InvalidAuthorFieldsError(invalid_fields)

        with self.uow:
            author = self.uow.authors.get(author_id)

            if author is None:
                raise AuthorNotFound(author_id)

            for key, val in fields_to_update.items():
                setattr(author, key, val)

            self.uow.commit()

            return author

    def delete_author(self, author_id: int) -> None:
        with self.uow:
            author = self.uow.authors.get(author_id)

            if author is None:
                raise AuthorNotFound(author_id)

            self.uow.authors.delete(author)
            self.uow.commit()
