# Books API Documentation

A fake API implemented in [`fake_server.py`](fake_server.py). pytest starts it on a free
local port for each test, with the two books shown below. Books are kept in memory.

---

## GET /books

### JSON Response Body:
```json
{
  "status": "success",
  "data": {
    "books": [
      {
        "id": 1,
        "title": "The Pragmatic Programmer",
        "author": "Andrew Hunt, David Thomas",
        "published_year": 1999,
        "genre": "Technology",
        "price": 39.99,
        "available": true
      },
      {
        "id": 2,
        "title": "Clean Code",
        "author": "Robert C. Martin",
        "published_year": 2008,
        "genre": "Technology",
        "price": 49.99,
        "available": false
      }
    ]
  },
  "timestamp": "2025-02-10T12:00:00Z"
}
```

---

## POST /books (Create a New Book)

### Request Body:
```json
{
  "title": "Refactoring",
  "author": "Martin Fowler",
  "published_year": 1999,
  "genre": "Technology",
  "price": 45.99
}
```

### Response Body:
```json
{
  "status": "success",
  "message": "Book created successfully",
  "data": {
    "id": 3,
    "title": "Refactoring",
    "author": "Martin Fowler",
    "published_year": 1999,
    "genre": "Technology",
    "price": 45.99,
    "available": true
  }
}
```

---

## PUT /books/{id} (Update a Book)

### Request Body:
```json
{
  "price": 42.99,
  "available": false
}
```

### Response Body:
```json
{
  "status": "success",
  "message": "Book updated successfully",
  "data": {
    "id": 3,
    "title": "Refactoring",
    "author": "Martin Fowler",
    "published_year": 1999,
    "genre": "Technology",
    "price": 42.99,
    "available": false
  }
}
```

---

## DELETE /books/{id} (Delete a Book)

### Response Body:
```json
{
  "status": "success",
  "message": "Book deleted successfully"
}
```

---

## Errors

| Status | When |
|---|---|
| 400 | a required field is missing in POST, or the body is not a JSON object |
| 404 | there is no such book or path |

```json
{
  "status": "error",
  "message": "Book not found"
}
```
