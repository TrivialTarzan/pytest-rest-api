import logging
from contextlib import contextmanager
from uuid import uuid4

import pytest

from api_client.api_client import ApiClient
from config.config_loader import ConfigLoader

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

file_handler = logging.FileHandler("test_log.log")
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(
    logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
)

logger.addHandler(file_handler)


@contextmanager
def registered_user(config):
    """Create a throwaway account; yield it with a client signed in to it."""
    user = {
        "firstName": "Test",
        "lastName": "User",
        "email": f"pytest-{uuid4().hex}@example.com",
        "password": uuid4().hex,
    }
    client = ApiClient(config.base_url)
    response = client.post(config.endpoint("add_user"), user)
    response.raise_for_status()
    client.set_token(response.json()["token"])
    logger.info("Created temporary user: %s", user["email"])
    try:
        yield client, user
    finally:
        client.delete(config.endpoint("delete_user")).raise_for_status()
        logger.info("Deleted temporary user: %s", user["email"])


@pytest.fixture(scope="module")
def config():
    return ConfigLoader()


@pytest.fixture(scope="module")
def login(config):
    def _login(client, user):
        payload = {"email": user["email"], "password": user["password"]}
        response = client.post(config.endpoint("login_user"), payload)
        assert response.status_code == 200
        client.set_token(response.json()["token"])

    return _login


@pytest.fixture
def temporary_client(config):
    """Client of an account that a test may freely modify."""
    with registered_user(config) as (client, _):
        yield client


@pytest.fixture(scope="module")
def api_client(config, login):
    """Client signed in to a throwaway account shared by the tests of one module."""
    with registered_user(config) as (client, user):
        login(client, user)

        yield client

        response = client.get(config.endpoint("get_contact_list"))
        response.raise_for_status()
        for item in response.json():
            response = client.delete(
                f"{config.endpoint('delete_contact')}{item['_id']}"
            )
            response.raise_for_status()

        response = client.post(config.endpoint("logout_user"))
        assert response.status_code == 200
        # log in again, as deleting the account needs a valid token
        login(client, user)


@pytest.fixture
def contact_payload(config):
    return config.contact("contact1")


@pytest.fixture
def contact(api_client, config, contact_payload):
    """A new contact; api_client removes it with the account."""
    response = api_client.post(config.endpoint("add_contact"), contact_payload)
    response.raise_for_status()
    return response.json()
