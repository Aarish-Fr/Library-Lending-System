"""This file implements the repository interface"""

from sqlalchemy import Select, select, func
from sqlalchemy.orm import Session

from library_lending.authors.repository import AbstractAuthorRepository, AuthorFilters, AuthorSortBy
from library_lending.authors.models import Author
from library_lending.core.sorting import SortOrder

class SqlAuthorRepository(AbstractAuthorRepository):
    def __init__ (self, session: Session) -> None:
        self.session = session

    # the leading underscope means that this is a private method.
    def _apply_filters(self, stmt: Select, filters: AuthorFilters) -> Select:
        if filters.exact_name is not None:
            stmt = stmt.where(Author.name == filters.exact_name)

        if filters.bio_contains is not None:
            stmt = stmt.where(
                Author.bio.icontains(filters.bio_contains, autoescape = True)
            )

        return stmt

    def add(self, author: Author) -> Author:
        self.session.add(author)
        self.session.flush()        # flush help us get the author id of newly added author without commiting
        return author

    def get(self, author_id: int) -> Author | None:
        return self.session.get(Author, author_id)

    def list_page(
            self, 
            limit       : int, 
            offset      : int, 
            filters      : AuthorFilters = AuthorFilters(), 
            sort_by     : AuthorSortBy = AuthorSortBy.id, 
            sort_order  : SortOrder = SortOrder.asc
        ) -> list[Author]:

        sort_columns = {
            AuthorSortBy.id   : Author.id,
            AuthorSortBy.name : Author.name
        }

        sort_col = sort_columns[sort_by]

        # step 1: Apply Filters
        stmt = self._apply_filters(select(Author), filters)

        # Step 2: Apply Sorting
        if sort_order == SortOrder.desc:
            stmt = stmt.order_by(sort_col.desc(), Author.id.desc())
        else:
            stmt = stmt.order_by(sort_col.asc(), Author.id.asc())

        # Step 3: Apply limit & offset
        stmt = stmt.limit(limit).offset(offset)

        return list(self.session.scalars(stmt).all())

    def count(self, filters: AuthorFilters = AuthorFilters()) -> int:
        # Step 1: Build the count statement
        stmt = select(func.count()).select_from(Author)    

        # Step 2: add filters
        stmt = self._apply_filters(stmt, filters)

        return self.session.scalar(stmt) or 0       # 0 is a safety net, if somthing went wrong, instead of crashing it returns 0

    def list_after(
            self, 
            limit           : int, 
            cursor_id       : int | None = None, 
            filters          : AuthorFilters = AuthorFilters()
        ) -> list[Author]:
        stmt = self._apply_filters(select(Author), filters)

        if cursor_id is not None:
            stmt = stmt.where(Author.id > cursor_id)

        stmt = stmt.order_by(Author.id.asc()).limit(limit)

        return list(self.session.scalars(stmt).all())

    def delete(self, author: Author) -> None:
        self.session.delete(author)

