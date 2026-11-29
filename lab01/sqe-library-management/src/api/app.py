import os
import time
from flask import Flask, jsonify, request, render_template
from libraryhub.library import Book, Library, validate_isbn

app = Flask(__name__, template_folder="../webapp/templates")

library = Library()

# Sample registered members
members = {"1", "2", "3"}

# Each member starts with zero fine
member_fines = {
    "1": 0,
    "2": 0,
    "3": 0
}


def find_book(isbn):
    for book in library.catalog:
        if book.isbn == isbn:
            return book
    return None


def book_to_json(book):
    return {
        "title": book.title,
        "isbn": book.isbn,
        "author": book.author,
        "available_copies": book.available_copies
    }


def get_request_data():
    if not request.is_json:
        return None

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return None

    return data


@app.route("/")
def home():
    return render_template("index.html")


if os.getenv("ENABLE_TEST_RESET") == "true":

    @app.route("/test/reset", methods=["POST"])
    def reset_test_data():
        library.catalog.clear()
        library.loans.clear()

        return jsonify({"message": "Test data reset"}), 200


# 1. Add a new book
@app.route("/books", methods=["POST"])
def add_book():
    data = get_request_data()

    if data is None:
        return jsonify({"error": "Valid JSON body is required"}), 400

    required_fields = ["title", "isbn", "author", "available_copies"]

    for field in required_fields:
        if field not in data:
            return jsonify({"error": field + " is required"}), 400

    title = data["title"]
    isbn = data["isbn"]
    author = data["author"]
    copies = data["available_copies"]

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "Title must be a non-empty string"}), 400

    if not isinstance(author, str) or not author.strip():
        return jsonify({"error": "Author must be a non-empty string"}), 400

    if not validate_isbn(isbn):
        return jsonify({"error": "ISBN must contain 13 digits"}), 400

    if isinstance(copies, bool) or not isinstance(copies, int) or copies < 0:
        return jsonify({"error": "Available copies must be a non-negative integer"}), 400

    if find_book(isbn) is not None:
        return jsonify({"error": "Book already exists"}), 400

    book = Book(isbn, copies, title)
    book.author = author

    library.catalog.append(book)

    return jsonify(book_to_json(book)), 201


# 2. Get all books
@app.route("/books", methods=["GET"])
def get_books():
    books = []

    for book in library.catalog:
        books.append(book_to_json(book))

    return jsonify(books), 200


# 3. Get a specific book
@app.route("/books/<isbn>", methods=["GET"])
def get_book(isbn):
    book = find_book(isbn)

    if book is None:
        return jsonify({"error": "Book not found"}), 404

    return jsonify(book_to_json(book)), 200


# 4. Borrow a book
@app.route("/members/<member_id>/borrow", methods=["POST"])
def borrow_book(member_id):

    if member_id not in members:
        return jsonify({"error": "Member not found"}), 404

    data = get_request_data()

    if data is None or "isbn" not in data:
        return jsonify({"error": "ISBN is required"}), 400

    isbn = data["isbn"]

    if not isinstance(isbn, str):
        return jsonify({"error": "ISBN must be a string"}), 400

    book = find_book(isbn)

    if book is None:
        return jsonify({"error": "Book not found"}), 404

    if book.available_copies <= 0:
        return jsonify({"error": "No copies available"}), 400

    current_loans = library.loans.get(member_id, [])

    if len(current_loans) >= library.MAX_BOOKS:
        return jsonify({
            "error": "Member cannot borrow more than 5 books"
        }), 400

    # Artificial delay for Selenium explicit wait experiment
    time.sleep(1)

    try:
        library.borrow_book(member_id, isbn)

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    # Decrease copies only after successful borrowing
    book.available_copies -= 1

    return jsonify({
        "message": "Book borrowed successfully",
        "isbn": isbn,
        "member_id": member_id
    }), 200


# 5. Return a book
@app.route("/members/<member_id>/return", methods=["POST"])
def return_book(member_id):

    if member_id not in members:
        return jsonify({"error": "Member not found"}), 404

    data = get_request_data()

    if data is None or "isbn" not in data:
        return jsonify({"error": "ISBN is required"}), 400

    isbn = data["isbn"]

    if not isinstance(isbn, str):
        return jsonify({"error": "ISBN must be a string"}), 400

    book = find_book(isbn)

    if book is None:
        return jsonify({"error": "Book not found"}), 404

    current_loans = library.loans.get(member_id, [])

    if isbn not in current_loans:
        return jsonify({
            "error": "Member has not borrowed this book"
        }), 400

    current_loans.remove(isbn)
    book.available_copies += 1

    return jsonify({
        "message": "Book returned successfully",
        "isbn": isbn,
        "member_id": member_id
    }), 200


# 6. Get member fines
@app.route("/members/<member_id>/fines", methods=["GET"])
def get_fines(member_id):

    if member_id not in members:
        return jsonify({"error": "Member not found"}), 404

    return jsonify({
        "member_id": member_id,
        "fine": member_fines[member_id]
    }), 200


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )
