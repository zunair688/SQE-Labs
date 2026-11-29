
import pytest

from src.api.app import app, library, members, member_fines


@pytest.fixture
def client():
    """Create a fresh Flask test client and reset test data."""

    library.catalog.clear()
    library.loans.clear()

    member_fines.clear()
    member_fines.update({
        "1": 0,
        "2": 0,
        "3": 0
    })

    members.clear()
    members.update({"1", "2", "3"})

    app.config["TESTING"] = True

    with app.test_client() as test_client:
        yield test_client


@pytest.fixture
def sample_book(client):
    """Create a book for endpoint tests."""

    book_data = {
        "title": "Python Basics",
        "isbn": "1234567890123",
        "author": "John",
        "available_copies": 5
    }

    response = client.post("/books", json=book_data)

    assert response.status_code == 201

    return book_data


# TEST 1: POST /books

def test_create_book(client):

    book_data = {
        "title": "Python Basics",
        "isbn": "1234567890123",
        "author": "John",
        "available_copies": 5
    }

    response = client.post("/books", json=book_data)

    assert response.status_code == 201

    data = response.get_json()

    # Response schema
    assert set(data.keys()) == {
        "title",
        "isbn",
        "author",
        "available_copies"
    }

    # Response content
    assert data["title"] == "Python Basics"
    assert data["isbn"] == "1234567890123"
    assert data["author"] == "John"
    assert data["available_copies"] == 5


# TEST 2: GET /books/{isbn}

def test_get_book(client, sample_book):

    response = client.get(
        "/books/1234567890123"
    )

    assert response.status_code == 200

    data = response.get_json()

    # Response schema
    assert set(data.keys()) == {
        "title",
        "isbn",
        "author",
        "available_copies"
    }

    # Response content
    assert data["title"] == sample_book["title"]
    assert data["isbn"] == sample_book["isbn"]
    assert data["author"] == sample_book["author"]
    assert data["available_copies"] == 5


# TEST 3: POST /members/{id}/borrow

def test_borrow_book(client, sample_book):

    response = client.post(
        "/members/1/borrow",
        json={"isbn": "1234567890123"}
    )

    assert response.status_code == 200

    data = response.get_json()

    # Response schema
    assert set(data.keys()) == {
        "message",
        "member_id",
        "isbn"
    }

    # Response content
    assert data["message"] == "Book borrowed successfully"
    assert data["member_id"] == "1"
    assert data["isbn"] == "1234567890123"

    # Verify book copies decreased
    book_response = client.get(
        "/books/1234567890123"
    )

    assert book_response.get_json()["available_copies"] == 4


# TEST 4: POST /members/{id}/return

def test_return_book(client, sample_book):

    # First borrow the book
    client.post(
        "/members/1/borrow",
        json={"isbn": "1234567890123"}
    )

    # Then return it
    response = client.post(
        "/members/1/return",
        json={"isbn": "1234567890123"}
    )

    assert response.status_code == 200

    data = response.get_json()

    # Response schema
    assert set(data.keys()) == {
        "message",
        "member_id",
        "isbn"
    }

    # Response content
    assert data["message"] == "Book returned successfully"
    assert data["member_id"] == "1"
    assert data["isbn"] == "1234567890123"

    # Verify copies restored
    book_response = client.get(
        "/books/1234567890123"
    )

    assert book_response.get_json()["available_copies"] == 5


# TEST 5: GET /members/{id}/fines

def test_get_member_fines(client):

    response = client.get(
        "/members/1/fines"
    )

    assert response.status_code == 200

    data = response.get_json()

    # Response schema
    assert set(data.keys()) == {
        "member_id",
        "fine"
    }

    # Response content
    assert data["member_id"] == "1"
    assert data["fine"] == 0



# TASK 4: NEGATIVE AND BOUNDARY TESTS


# TEST 6: GET non-existent ISBN returns 404

def test_get_nonexistent_book(client):

    response = client.get("/books/9999999999999")

    assert response.status_code == 404

    data = response.get_json()

    assert set(data.keys()) == {"error"}
    assert data["error"] == "Book not found"


# TEST 7: Borrow book with zero available copies returns 400

def test_borrow_book_with_zero_copies(client):

    book_data = {
        "title": "Unavailable Book",
        "isbn": "9876543210987",
        "author": "John",
        "available_copies": 0
    }

    create_response = client.post("/books", json=book_data)

    assert create_response.status_code == 201

    response = client.post(
        "/members/1/borrow",
        json={"isbn": "9876543210987"}
    )

    assert response.status_code == 400

    data = response.get_json()

    assert set(data.keys()) == {"error"}
    assert data["error"] == "No copies available"


# TEST 8: POST book without title returns 400

def test_create_book_without_title(client):

    book_data = {
        "isbn": "1234567890124",
        "author": "John",
        "available_copies": 3
    }

    response = client.post("/books", json=book_data)

    assert response.status_code == 400

    data = response.get_json()

    assert set(data.keys()) == {"error"}
    assert data["error"] == "title is required"


# TEST 9: Member cannot borrow a sixth book

def test_member_cannot_borrow_sixth_book(client):

    # Create six different books, each with available copies
    for i in range(1, 7):

        isbn = f"1234567890{i:03d}"

        book_data = {
            "title": f"Book {i}",
            "isbn": isbn,
            "author": "John",
            "available_copies": 5
        }

        create_response = client.post(
            "/books",
            json=book_data
        )

        assert create_response.status_code == 201

    # Borrow the first five books
    for i in range(1, 6):

        isbn = f"1234567890{i:03d}"

        response = client.post(
            "/members/1/borrow",
            json={"isbn": isbn}
        )

        assert response.status_code == 200

    # Attempt to borrow the sixth book
    sixth_isbn = "1234567890006"

    response = client.post(
        "/members/1/borrow",
        json={"isbn": sixth_isbn}
    )

    assert response.status_code == 400

    data = response.get_json()

    assert set(data.keys()) == {"error"}

    assert data["error"] == (
        "Member cannot borrow more than 5 books"
    )



# TASK 5: Full JSON Schema Contract Test

def test_get_all_books_full_json_schema(client):

    # Create first book
    book1 = {
        "title": "Python Basics",
        "isbn": "1234567890123",
        "author": "John",
        "available_copies": 5
    }

    # Create second book
    book2 = {
        "title": "Java Basics",
        "isbn": "1234567890124",
        "author": "Alex",
        "available_copies": 3
    }

    response1 = client.post("/books", json=book1)
    response2 = client.post("/books", json=book2)

    assert response1.status_code == 201
    assert response2.status_code == 201

    # Get all books
    response = client.get("/books")

    # Layer 1: Status code
    assert response.status_code == 200

    data = response.get_json()

    # Layer 2: Top-level schema
    assert isinstance(data, list)
    assert len(data) == 2

    expected_keys = {
        "title",
        "isbn",
        "author",
        "available_copies"
    }

    # Layer 3: Every object's exact schema and content
    for book in data:

        assert isinstance(book, dict)

        # Exactly four keys; no internal fields allowed
        assert set(book.keys()) == expected_keys

        assert isinstance(book["title"], str)
        assert isinstance(book["isbn"], str)
        assert isinstance(book["author"], str)
        assert isinstance(book["available_copies"], int)

    assert data[0] == book1
    assert data[1] == book2
    