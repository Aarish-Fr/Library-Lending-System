'''This is an interface'''

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum

from library_lending.authors.models import Author
from library_lending.core.sorting import SortOrder

class AuthorSortBy(str, Enum):
    id          = "id"
    name        = "name"

# dataclass is a decorator which automatically build read-only data container
# you dont have to write the init and self.
# frozen=True make the object immutable (not changable)
@dataclass(frozen=True)
class AuthorFilters:
    exact_name      : str | None = None
    bio_contains    : str | None = None

class AbstractAuthorRepository (ABC):
    @abstractmethod
    def add(self, author: Author) -> Author:
        """
        Adds a new author to the repository.
        The returned author object is guaranteed to have its 'id' populated (flushed).
        """
        raise NotImplementedError

    @abstractmethod
    def get(self, author_id: int) -> Author | None:
        """Retrieves an author by ID. Returns None if not found."""
        raise NotImplementedError

    @abstractmethod
    def list_page(
        self, 
        limit       : int, 
        offset      : int,
        filters      : AuthorFilters = AuthorFilters(),
        sort_by     : AuthorSortBy = AuthorSortBy.id,
        sort_order  : SortOrder = SortOrder.asc
    ) -> list[Author]:
        """
        Returns a paginated list of authors.
        
        Contract:
        - exact_name must be a strict equality match (==).
        - bio_contains must be a case-insensitive partial match (ILIKE).
        - Ordering MUST include Author.id as a secondary tie-breaker to guarantee 
        deterministic pagination when sorting by a non-unique field (like name).
        """
        raise NotImplementedError

    @abstractmethod
    def count(
        self, 
        filters      : AuthorFilters = AuthorFilters()
    ) -> int:
        """Counts the total authors matching the given filters."""
        raise NotImplementedError

    @abstractmethod
    def list_after(
        self, 
        limit       : int,
        cursor_id   : int, 
        filters      : AuthorFilters = AuthorFilters()
    ) -> list[Author]:
        """
        Returns a cursor-paginated list of authors, strictly ordered by Author.id ASC.
        
        Contract:
        - If cursor_id is None, returns results from the very beginning.
        - Sorting parameters are not supported here, as stable cursors rely on the PK.
        - The Service is responsible for passing `limit + 1` to detect a next page.
        This repository method fetches exactly the limit it is given.
        """
        raise NotImplementedError

    @abstractmethod
    def delete(self, author: Author) -> None:
        """Removes the given author from the repository."""
        raise NotImplementedError