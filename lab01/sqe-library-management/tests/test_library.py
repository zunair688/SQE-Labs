
import pytest

from libraryhub.library import (
    Book,
    Library,
    LibraryIOError,
    fine_tier,
    validate_isbn,
    rank_books_by_popularity,
    borrow_percentile
)


# TEST 1: Book class

def test_book_creation():
    book = Book("1234567890123", 5, "Python Basics")

    assert book.isbn == "1234567890123"
    assert book.available_copies == 5
    assert book.title == "Python Basics"


def test_book_default_title():
    book = Book("1234567890123", 5)

    assert book.title == "1234567890123"


# TEST 2: Fine tier boundaries

@pytest.mark.parametrize(
    "days, expected",
    [
        (0, "None"),
        (1, "Low"),
        (7, "Low"),
        (8, "Medium"),
        (14, "Medium"),
        (15, "High"),
        (30, "High"),
        (31, "Severe"),
        (60, "Severe")
    ]
)
def test_fine_tier(days, expected):
    assert fine_tier(days) == expected


def test_fine_tier_negative_days():
    with pytest.raises(ValueError):
        fine_tier(-1)


# TEST 3: Library borrowing

def test_borrow_book():
    library = Library()

    library.borrow_book("1", "1234567890123")

    assert library.loans["1"] == ["1234567890123"]


def test_borrow_multiple_books():
    library = Library()

    library.borrow_book("1", "1111111111111")
    library.borrow_book("1", "2222222222222")

    assert len(library.loans["1"]) == 2


def test_borrow_sixth_book_not_allowed():
    library = Library()

    for i in range(5):
        library.borrow_book("1", f"1234567890{i:03d}")

    with pytest.raises(
        ValueError,
        match="Member cannot borrow more than 5 books"
    ):
        library.borrow_book("1", "9999999999999")


# TEST 4: Total available copies

def test_total_available_copies():
    library = Library()

    library.catalog = [
        Book("1111111111111", 5),
        Book("2222222222222", 3),
        Book("3333333333333", 2)
    ]

    assert library.total_available_copies() == 10


def test_total_available_copies_empty_catalog():
    library = Library()

    assert library.total_available_copies() == 0


# TEST 5: Export catalog

def test_export_catalog_success(tmp_path):
    library = Library()

    library.catalog = [
        Book("1111111111111", 5),
        Book("2222222222222", 3)
    ]

    file_path = tmp_path / "catalog.txt"

    library.export_catalog(file_path)

    assert file_path.exists()

    content = file_path.read_text(encoding="utf-8")

    assert content == (
        "1111111111111,5\n"
        "2222222222222,3\n"
    )


def test_export_catalog_failure(tmp_path):
    library = Library()

    directory_path = tmp_path / "missing_directory" / "catalog.txt"

    with pytest.raises(LibraryIOError):
        library.export_catalog(directory_path)


# TEST 6: ISBN validation

@pytest.mark.parametrize(
    "isbn, expected",
    [
        ("1234567890123", True),
        ("123456789012", False),
        ("12345678901234", False),
        ("123456789012A", False),
        ("ABCDEFGHIJKLM", False),
        (1234567890123, False),
        (None, False)
    ]
)
def test_validate_isbn(isbn, expected):
    assert validate_isbn(isbn) is expected


# TEST 7: Rank books by popularity

def test_rank_books_by_popularity():
    library = Library()

    book1 = Book("1111111111111", 5, "Python")
    book2 = Book("2222222222222", 5, "Java")
    book3 = Book("3333333333333", 5, "C++")

    library.catalog = [book1, book2, book3]

    library.loans = {
        "1": [
            "1111111111111",
            "1111111111111",
            "2222222222222"
        ],
        "2": [
            "1111111111111",
            "3333333333333"
        ]
    }

    ranked = rank_books_by_popularity(library)

    assert [book.title for book in ranked] == [
        "Python",
        "C++",
        "Java"
    ]


def test_rank_books_alphabetically_when_popularity_equal():
    library = Library()

    book1 = Book("1111111111111", 5, "Python")
    book2 = Book("2222222222222", 5, "Java")

    library.catalog = [book1, book2]

    ranked = rank_books_by_popularity(library)

    assert [book.title for book in ranked] == [
        "Java",
        "Python"
    ]


# TEST 8: Borrow percentile

def test_borrow_percentile():
    library = Library()

    library.loans = {
        "1": ["1111111111111"],
        "2": ["1111111111111", "2222222222222"],
        "3": ["1111111111111", "2222222222222",
              "3333333333333"]
    }

    assert borrow_percentile("1", library) == 0.0
    assert borrow_percentile("2", library) == pytest.approx(100 / 3)
    assert borrow_percentile("3", library) == pytest.approx(200 / 3)
