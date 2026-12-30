"""A small in-memory books API, so that the tests need no external service."""

import json
from contextlib import contextmanager
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

REQUIRED_FIELDS = ("title", "author", "published_year", "genre", "price")


def initial_books() -> dict[int, dict]:
    books = [
        {
            "id": 1,
            "title": "The Pragmatic Programmer",
            "author": "Andrew Hunt, David Thomas",
            "published_year": 1999,
            "genre": "Technology",
            "price": 39.99,
            "available": True,
        },
        {
            "id": 2,
            "title": "Clean Code",
            "author": "Robert C. Martin",
            "published_year": 2008,
            "genre": "Technology",
            "price": 49.99,
            "available": False,
        },
    ]
    return {book["id"]: book for book in books}


class BooksServer(ThreadingHTTPServer):
    def __init__(self):
        super().__init__(("127.0.0.1", 0), BooksHandler)  # 0 = any free port
        self.books = initial_books()
        self.next_id = 3

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server_port}"


class BooksHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/books":
            return self.reply_error(404, "Not found")
        self.reply(
            200,
            data={"books": list(self.server.books.values())},
            timestamp=datetime.now(UTC).isoformat(),
        )

    def do_POST(self):
        payload = self.read_json()
        if self.path != "/books":
            return self.reply_error(404, "Not found")
        if payload is None:
            return self.reply_error(400, "Body must be a JSON object")
        missing = [field for field in REQUIRED_FIELDS if field not in payload]
        if missing:
            return self.reply_error(400, f"Missing fields: {', '.join(missing)}")

        book = {"available": True, **payload, "id": self.server.next_id}
        self.server.books[book["id"]] = book
        self.server.next_id += 1
        self.reply(201, message="Book created successfully", data=book)

    def do_PUT(self):
        payload = self.read_json()
        book = self.find_book()
        if book is None:
            return self.reply_error(404, "Book not found")
        if payload is None:
            return self.reply_error(400, "Body must be a JSON object")

        book.update({**payload, "id": book["id"]})
        self.reply(200, message="Book updated successfully", data=book)

    def do_DELETE(self):
        book = self.find_book()
        if book is None:
            return self.reply_error(404, "Book not found")

        del self.server.books[book["id"]]
        self.reply(200, message="Book deleted successfully")

    def find_book(self) -> dict | None:
        prefix, _, book_id = self.path.rpartition("/")
        if prefix != "/books" or not book_id.isdecimal():
            return None
        return self.server.books.get(int(book_id))

    def read_json(self) -> dict | None:
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            payload = json.loads(body)
        except ValueError:
            return None
        return payload if isinstance(payload, dict) else None

    def reply(self, status_code: int, status: str = "success", **content):
        body = json.dumps({"status": status, **content}).encode()
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def reply_error(self, status_code: int, message: str):
        self.reply(status_code, status="error", message=message)

    def log_message(self, format, *args):
        """Keep the test output free of request logs."""


@contextmanager
def running_server():
    with BooksServer() as server:
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()
