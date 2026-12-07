import pytest

from library_lending.authors.errors import AuthorNotFound, InvalidAuthorFieldsError
from library_lending.authors.models import Author
from library_lending.authors.repository import AuthorFilters
from library_lending.authors.service import AuthorService
from tests.fakes.unit_of_work import FakeUnitOfWork

# ------ setting up fixtures ---------
# fixtures are the internal registry which looks for the varibles it want during test execution
# since these test functions are automatically run by the pytest, so it looks for the varaibles
# passed as the parameters inside the fixtures

@pytest.fixture
def uow() -> FakeUnitOfWork:
    # brand new empty "database" for each test
    return FakeUnitOfWork()

@pytest.fixture
def service(uow: FakeUnitOfWork) -> AuthorService:
    return AuthorService(uow)

def seed(service: AuthorService, *names: str) -> list[Author]:
    # seeding means pre-populating the database with the test data
    authors = [service.create_author(name) for name in names]
    return authors

# -------- create -------------

def test_create_author_returns_author_with_id_and_commits(
        service     : AuthorService, 
        uow         : FakeUnitOfWork
    ) -> None:
    author = service.create_author("Annie", "writes novels")

    assert author.id        == 1
    assert author.name      == "Annie"
    assert author.bio       == "writes novels"
    assert uow.committed is True

def test_create_author_is_persisted(service: AuthorService) -> None:
    author = service.create_author("Annie")

    assert service.get_author(author.id).name == "Annie"

# --------- get ------------

def test_get_author_missing_raises_author_not_found(service: AuthorService) -> None:
    
    # since when a error raises, pytest by default look at it as a failure.
    # but since raising error is what passes this step, so we use pytest.raise
    with pytest.raises(AuthorNotFound) as exc_info:
        service.get_author(999)

    assert exc_info.value.author_id == 999

# --------- List (offset pagination) --------------

def test_list_author_returns_page_and_total(service: AuthorService) -> None:
    seed(service, "A", "B", "C", "D", "E")

    page = service.list_authors(limit=2, offset=0)

    assert [author.name for author in page.items] == ["A", "B"]
    assert page.total_items == 5

def test_list_authors_offset_skips_rows(service: AuthorService) -> None:
    seed(service, "A", "B", "C", "D", "E")

    page = service.list_authors(limit=2, offset=4)

    assert [author.name for author in page.items] == ["E"]
    assert page.total_items == 5

def test_list_authors_filter_changes_items_and_total(service: AuthorService) -> None:
    seed(service, "Annie", "Bob", "Annie")

    page = service.list_authors(limit=10, offset=0, filters=AuthorFilters(exact_name="Annie"))

    assert len(page.items) == 2
    assert page.total_items == 2

# -------- List (Cursor Pagination) ---------
def test_cursor_page_reports_next_item_and_trim_extra_rows(service: AuthorService) -> None:
    seed(service, "A", "B", "C", "D")

    page = service.list_authors_cursor(limit=2)

    assert [author.name for author in page.items] == ["A", "B"]     # trims "C" and "D"
    assert page.has_next_item == True

def test_cursor_page_last_page_reports_no_next_page(service: AuthorService) -> None:
    authors = seed(service, "A", "B", "C", "D")

    page = service.list_authors_cursor(limit=2, cursor_id=authors[2].id)

    assert [author.name for author in page.items] == ["D"]
    assert page.has_next_item == False

def test_cursor_page_with_same_rows_as_limit_has_no_next(service: AuthorService) -> None:
    seed(service, "A", "B", "C", "D")

    page = service.list_authors_cursor(limit=4)

    assert len(page.items) == 4
    assert page.has_next_item == False

# -------------- Update -----------------

def test_update_author_changes_field_and_commit(
        service     : AuthorService,
        uow         : FakeUnitOfWork
    ) -> None:
    
    author = service.create_author("Annie", "old bio")

    updated_author = service.update_author(author.id, {"bio": "new bio"})

    assert updated_author.bio   ==  "new bio"
    assert updated_author.name  == "Annie"      # unchanged
    assert uow.committed is True
    assert service.get_author(author.id).bio == "new bio"

def test_update_author_missing_raises_author_not_found(service: AuthorService) -> None:
    with pytest.raises(AuthorNotFound):
        service.update_author(999, {"bio": "new bio"})

# mark.parameterize is a type of for loop which enable to write a single test and test it with different multiple outputs
@pytest.mark.parametrize("bad_fields", [{"id": 5}, {"name": "Snow", "role": "Admin"}])
def test_author_update_rejects_fields_outside_whitelist(
    service:    AuthorService,
    bad_fields
) -> None:
    author = service.create_author("Annie")

    with pytest.raises(InvalidAuthorFieldsError):
        service.update_author(author.id, bad_fields)

    assert service.get_author(author.id).name == "Annie"

# ------------- Delete -----------------

def test_delete_author_remove_it(service: AuthorService) -> None:
    author = service.create_author("Annie")

    service.delete_author(author.id)

    with pytest.raises(AuthorNotFound):
        service.get_author(author.id)

def test_delete_author_missing_raises_Author_not_found(service: AuthorService) -> None:
    with pytest.raises(AuthorNotFound):
        service.delete_author(999)

# ----------- Sanity check of fake itself --------------

def test_uncommited_changes_are_discarded_on_exit(uow : FakeUnitOfWork) -> None:
    with uow:
        uow.authors.add(Author(name = "Ghost"))
        # no uow.commit

    assert uow.authors.count() == 0

