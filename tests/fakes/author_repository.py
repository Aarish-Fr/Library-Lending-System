import copy

from library_lending.authors.repository import AbstractAuthorRepository, AuthorFilters, AuthorSortBy
from library_lending.authors.models import Author
from library_lending.core.sorting import SortOrder

class InMemoryAuthorRepository(AbstractAuthorRepository):
    '''Test doubles. never imported by production'''

    # A dictionary for mapping each sort option to the function which does it
    _SORT_KEYS = {
        AuthorSortBy.id     : lambda author: author.id,                 # lambda is a in-line function
        AuthorSortBy.name   : lambda author: (author.name, author.id)
    }

    def __init__ (self) -> None:
        self._storage   : dict[int, Author] = {}
        self._next_id   : int = 1

    def _matches_filters (self, author: Author, filters: AuthorFilters) -> bool:
        if filters.exact_name is not None and author.name != filters.exact_name:
            return False

        if filters.bio_contains is not None:
            if author.bio is None:      # checking this so that if bio is none, than we dont put .lower() to it as it will raise an error
                return False
            if filters.bio_contains.lower() not in author.bio.lower():
                return False
            
        return True

    def add(self, author) -> Author:
        if author.id is None:
            author.id = self._next_id
            self._next_id += 1

        self._storage[author.id] = author
        
        return author

    def get(self, author_id) -> Author | None:
        return self._storage.get(author_id)

    def list_page(
            self, 
            limit       : int, 
            offset      : int, 
            filters      : AuthorFilters = AuthorFilters(), 
            sort_by     : AuthorSortBy = AuthorSortBy.id, 
            sort_order  : SortOrder = SortOrder.asc
        ) -> list[Author]:

        filtered_authors = [author for author in self._storage.values() if self._matches_filters(author, filters)]

        reverse = (sort_order == SortOrder.desc)

        filtered_authors.sort(key = self._SORT_KEYS[sort_by], reverse = reverse)

        return filtered_authors[offset: offset + limit]

    def count(self, filters: AuthorFilters = AuthorFilters()) -> int:
        return sum(1 for author in self._storage.values() if self._matches_filters(author, filters))

    def list_after(
            self, 
            limit       : int, 
            cursor_id   : int | None = None, 
            filters      : AuthorFilters = AuthorFilters()
        ) -> list[Author]:

        filtered_authors = [
            author for author in self._storage.values()
            if 
            (self._matches_filters(author, filters)) and (cursor_id is None or author.id > cursor_id)
        ]

        filtered_authors.sort(key = lambda author: author.id)

        return filtered_authors[:limit]

    def delete(self, author: Author) -> None:
        if author.id in self._storage:
            del self._storage[author.id]

    # ==============================================================

    # these methods serve the purpose of capturing the state of the memory 
    # mimicking the behaviour of SQL commit and rollback

    def snapshot(self) -> dict[int, Author]:

        # return the exact copy of the _storage dict (DB_table)
        # copy.copy()       -> copies the outer part, but the inner part is shared. example: [[1,2],[3,4]], with copy.copy, if append to direct list like .append([3,4], the orginal will be unaffected, but b[0].append(), this will be reflected to both the orignal one as well as the copied)
        # copy.deepcopy()   -> copies both the outer part as well as the inner part
        return copy.deepcopy(self._storage)

    def restore(self, snapshot: dict[int, Author]) -> None:
        self._storage = copy.deepcopy(snapshot)


