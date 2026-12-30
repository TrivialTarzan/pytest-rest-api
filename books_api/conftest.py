import pytest

from api_client.api_client import ApiClient
from books_api.fake_server import running_server


@pytest.fixture
def books_client():
    """Client of a fresh fake server, so tests cannot affect each other."""
    with running_server() as server:
        yield ApiClient(server.url)
