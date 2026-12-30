import pytest

NEW_BOOK = {
    "title": "Refactoring",
    "author": "Martin Fowler",
    "published_year": 1999,
    "genre": "Technology",
    "price": 45.99,
}


def get_books(client):
    response = client.get("/books")
    assert response.status_code == 200
    return response.json()["data"]["books"]


def test_get_books(books_client):
    response = books_client.get("/books")

    assert response.status_code == 200
    response_json = response.json()
    assert response_json["status"] == "success"
    titles = [book["title"] for book in response_json["data"]["books"]]
    assert titles == ["The Pragmatic Programmer", "Clean Code"]


def test_create_book(books_client):
    response = books_client.post("/books", NEW_BOOK)

    assert response.status_code == 201
    response_json = response.json()
    assert response_json["message"] == "Book created successfully"
    assert response_json["data"] == {**NEW_BOOK, "id": 3, "available": True}
    assert response_json["data"] in get_books(books_client)


def test_update_book(books_client):
    book = get_books(books_client)[0]
    changes = {"price": 42.99, "available": False}

    response = books_client.put(f"/books/{book['id']}", changes)

    assert response.status_code == 200
    response_json = response.json()
    assert response_json["message"] == "Book updated successfully"
    assert response_json["data"] == {**book, **changes}
    assert get_books(books_client)[0] == {**book, **changes}


def test_delete_book(books_client):
    response = books_client.delete("/books/1")

    assert response.status_code == 200
    assert response.json()["message"] == "Book deleted successfully"
    assert [book["id"] for book in get_books(books_client)] == [2]


@pytest.mark.parametrize("field", NEW_BOOK)
def test_create_book_without_required_field(books_client, field):
    payload = {key: value for key, value in NEW_BOOK.items() if key != field}

    response = books_client.post("/books", payload)

    assert response.status_code == 400
    assert response.json() == {
        "status": "error",
        "message": f"Missing fields: {field}",
    }
    assert len(get_books(books_client)) == 2


@pytest.mark.parametrize("method", ["put", "delete"])
@pytest.mark.parametrize("book_id", ["999", "not-an-id"])
def test_unknown_book(books_client, method, book_id):
    args = [{"price": 1}] if method == "put" else []

    response = getattr(books_client, method)(f"/books/{book_id}", *args)

    assert response.status_code == 404
    assert response.json() == {"status": "error", "message": "Book not found"}
