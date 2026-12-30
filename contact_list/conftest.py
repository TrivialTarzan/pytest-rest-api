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
def registered_user(api_client, config):
    """Create a throwaway account and delete it afterwards."""
    user = {
        "firstName": "Test",
        "lastName": "User",
        "email": f"pytest-{uuid4().hex}@example.com",
        "password": uuid4().hex,
    }
    response = api_client.post(config.endpoint("add_user"), {}, user)
    user["token"] = response.json()["token"]
    logger.info("Created temporary user: %s", user["email"])
    try:
        yield user
    finally:
        # uses the current token, so a test that logs in again must update it
        headers = {"Authorization": f"Bearer {user['token']}"}
        api_client.delete(config.endpoint("delete_user"), headers)
        logger.info("Deleted temporary user: %s", user["email"])


@pytest.fixture(scope="module")
def login(api_client, config):
    def _login(user):
        payload = {"email": user["email"], "password": user["password"]}
        response = api_client.post(config.endpoint("login_user"), {}, payload)
        assert response.status_code == 200
        return response.json()["token"]

    return _login


@pytest.fixture
def temporary_user(api_client, config):
    """An account that a test may freely modify."""
    with registered_user(api_client, config) as user:
        yield user


@pytest.fixture(scope="module")
def login_and_logout(
    api_client,
    config,
    login,
):
    """Bearer token of a throwaway account shared by the tests of one module."""
    with registered_user(api_client, config) as user:
        bearer_token = login(user)

        yield bearer_token

        headers = {"Authorization": f"Bearer {bearer_token}"}
        for item in api_client.get(config.endpoint("get_contact_list"), headers).json():
            api_client.delete(
                f"{config.endpoint('delete_contact')}{item['_id']}", headers
            )

        response = api_client.post(config.endpoint("logout_user"), headers, {})
        assert response.status_code == 200
        # log in again, as deleting the account needs a valid token
        user["token"] = login(user)


@pytest.fixture
def contact_payload(config):
    return config.contact("contact1")


@pytest.fixture
def contact(api_client, config, login_and_logout, contact_payload):
    """A new contact; login_and_logout removes it with the account."""
    headers = {"Authorization": f"Bearer {login_and_logout}"}
    return api_client.post(
        config.endpoint("add_contact"), headers, contact_payload
    ).json()


@pytest.fixture(scope="module")
def config():
    return ConfigLoader()


@pytest.fixture(scope="module")
def api_client(config):
    return ApiClient(config.base_url)
