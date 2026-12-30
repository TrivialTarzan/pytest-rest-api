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
    response = api_client.post(config.endpoint_add_user(), {}, user)
    user["token"] = response.json()["token"]
    logger.info("Created temporary user: %s", user["email"])
    try:
        yield user
    finally:
        # uses the current token, so a test that logs in again must update it
        headers = {"Authorization": f"Bearer {user['token']}"}
        api_client.delete(config.endpoint_delete_user(), headers)
        logger.info("Deleted temporary user: %s", user["email"])


@pytest.fixture(scope="module")
def login(api_client, endpoint_login):
    def _login(user):
        payload = {"email": user["email"], "password": user["password"]}
        response = api_client.post(endpoint_login, {}, payload)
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
    endpoint_logout,
    endpoint_get_contact_list,
    endpoint_delete_contact,
    login,
):
    """Bearer token of a throwaway account shared by the tests of one module."""
    with registered_user(api_client, config) as user:
        bearer_token = login(user)

        yield bearer_token

        headers = {"Authorization": f"Bearer {bearer_token}"}
        for item in api_client.get(endpoint_get_contact_list, headers).json():
            api_client.delete(f"{endpoint_delete_contact}{item['_id']}", headers)

        response = api_client.post(endpoint_logout, headers, {})
        assert response.status_code == 200
        # log in again, as deleting the account needs a valid token
        user["token"] = login(user)


@pytest.fixture
def contact_payload(contact_details_1):
    details = dict(contact_details_1)
    return {
        "firstName": details.pop("first_name"),
        "lastName": details.pop("last_name"),
        "stateProvince": details.pop("state"),
        "postalCode": details.pop("postal_code"),
        **details,
    }


@pytest.fixture
def contact(api_client, endpoint_add_contact, login_and_logout, contact_payload):
    """A new contact; login_and_logout removes it with the account."""
    headers = {"Authorization": f"Bearer {login_and_logout}"}
    return api_client.post(endpoint_add_contact, headers, contact_payload).json()


@pytest.fixture(scope="module")
def config():
    return ConfigLoader()


@pytest.fixture(scope="module")
def api_client():
    return ApiClient()


@pytest.fixture(scope="module")
def endpoint_login(config):
    return config.endpoint_login()


@pytest.fixture(scope="module")
def endpoint_add_contact(config):
    return config.endpoint_add_contact()


@pytest.fixture(scope="module")
def endpoint_get_contact_list(config):
    return config.endpoint_get_contact_list()


@pytest.fixture(scope="module")
def endpoint_logout(config):
    return config.endpoint_logout()


@pytest.fixture(scope="module")
def endpoint_delete_contact(config):
    return config.endpoint_delete_contact()


@pytest.fixture(scope="module")
def endpoint_update_user(config):
    return config.endpoint_update_user()


@pytest.fixture(scope="module")
def contact_details_1(config):
    return {
        "first_name": config.contact1_first_name(),
        "last_name": config.contact1_last_name(),
        "birthdate": config.contact1_birthdate(),
        "email": config.contact1_email(),
        "phone": config.contact1_phone(),
        "street1": config.contact1_street1(),
        "street2": config.contact1_street2(),
        "city": config.contact1_city(),
        "state": config.contact1_state(),
        "postal_code": config.contact1_postal_code(),
        "country": config.contact1_country(),
    }


@pytest.fixture(scope="module")
def contact_details_2(config):
    return {
        "first_name": config.contact2_first_name(),
        "last_name": config.contact2_last_name(),
        "birthdate": config.contact2_birthdate(),
        "email": config.contact2_email(),
        "phone": config.contact2_phone(),
        "street1": config.contact2_street1(),
        "street2": config.contact2_street2(),
        "city": config.contact2_city(),
        "state": config.contact2_state(),
        "postal_code": config.contact2_postal_code(),
        "country": config.contact2_country(),
    }
