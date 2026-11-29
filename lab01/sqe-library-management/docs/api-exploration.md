
# Library Management API - Manual Exploration

**Base URL:** http://127.0.0.1:5000

## 1. Create Book

- Method: POST
- Path: /books
- Status: 201 Created

Request:
```json
{
  "title": "Python Basics",
  "isbn": "1234567890123",
  "author": "John",
  "available_copies": 5
}
```

Response:
```json
{
  "title": "Python Basics",
  "isbn": "1234567890123",
  "author": "John",
  "available_copies": 5
}
```

## 2. Get All Books

- Method: GET
- Path: /books
- Status: 200 OK

Request Body: None

Response:
```json
[
  {
    "title": "Python Basics",
    "isbn": "1234567890123",
    "author": "John",
    "available_copies": 5
  }
]
```

## 3. Get Book by ISBN

- Method: GET
- Path: /books/1234567890123
- Status: 200 OK

Request Body: None

Response:
```json
{
  "title": "Python Basics",
  "isbn": "1234567890123",
  "author": "John",
  "available_copies": 5
}
```

## 4. Borrow Book

- Method: POST
- Path: /members/1/borrow
- Status: 200 OK

Request:
```json
{
  "isbn": "1234567890123"
}
```

Response:
```json
{
  "message": "Book borrowed successfully",
  "member_id": "1",
  "isbn": "1234567890123"
}
```

## 5. Return Book

- Method: POST
- Path: /members/1/return
- Status: 200 OK

Request:
```json
{
  "isbn": "1234567890123"
}
```

Response:
```json
{
  "message": "Book returned successfully",
  "member_id": "1",
  "isbn": "1234567890123"
}
```

## 6. Get Member Fines

- Method: GET
- Path: /members/1/fines
- Status: 200 OK

Request Body: None

Response:
```json
{
  "member_id": "1",
  "fine": 0
}
```

## 7. Negative Test: Missing Title

- Method: POST
- Path: /books
- Status: 400 Bad Request

Request:
```json
{
  "isbn": "1234567890124",
  "author": "John",
  "available_copies": 3
}
```

Response:
```json
{
  "error": "title is required"
}
```

## 8. Negative Test: Wrong Data Type

- Method: POST
- Path: /books
- Status: 400 Bad Request

Request:
```json
{
  "title": "Java Basics",
  "isbn": "1234567890124",
  "author": "John",
  "available_copies": "five"
}
```

Response:
```json
{
  "error": "Available copies must be a non-negative integer"
}
```

## 9. Negative Test: Unknown ISBN

- Method: GET
- Path: /books/9999999999999
- Status: 404 Not Found

Response:
```json
{
  "error": "Book not found"
}
```

## 10. Negative Test: Unknown Member

- Method: GET
- Path: /members/99/fines
- Status: 404 Not Found

Response:
```json
{
  "error": "Member not found"
}
```

## Observations

1. Book creation returns HTTP 201.
2. Successful GET and borrowing/return actions return HTTP 200.
3. Missing or invalid request data returns HTTP 400.
4. Unknown ISBN or member returns HTTP 404.
5. JSON responses contain descriptive error messages.
