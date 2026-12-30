"""Negative tests: the API must reject invalid requests with the right error."""

from uuid import uuid4

import pytest

from api_client.api_client import ApiClient

UNKNOWN_CONTACT_ID = "0" * 24


@pytest.fixture
def anonymous_client(config):
    """Client that is not signed in."""
    return ApiClient(config.base_url)


def new_user(**overrides):
    return {
        "firstName": "Test",
        "lastName": "User",
        "email": f"pytest-{uuid4().hex}@example.com",
        "password": uuid4().hex,
        **overrides,
    }


def without(payload, field):
    return {key: value for key, value in payload.items() if key != field}


def assert_rejected_field(response, field):
    assert response.status_code == 400
    assert list(response.json()["errors"]) == [field]


# --- authentication ---


@pytest.mark.parametrize(
    "method, endpoint",
    [
        ("get", "get_contact_list"),
        ("post", "add_contact"),
        ("get", "get_user_profile"),
        ("patch", "update_user"),
        ("delete", "delete_user"),
        ("post", "logout_user"),
    ],
)
def test_request_without_token(anonymous_client, config, method, endpoint):
    response = getattr(anonymous_client, method)(config.endpoint(endpoint))

    assert response.status_code == 401
    assert response.json() == {"error": "Please authenticate."}


def test_request_with_invalid_token(anonymous_client, config):
    anonymous_client.set_token("invalid")

    response = anonymous_client.get(config.endpoint("get_contact_list"))

    assert response.status_code == 401
    assert response.json() == {"error": "Please authenticate."}


def test_token_is_rejected_after_logout(temporary_client, config, login):
    user = new_user()
    temporary_client.patch(config.endpoint("update_user"), user).raise_for_status()

    assert temporary_client.post(config.endpoint("logout_user")).status_code == 200
    response = temporary_client.get(config.endpoint("get_contact_list"))

    # sign in again first: the fixture needs a valid token to delete the account
    login(temporary_client, user)
    assert response.status_code == 401


def test_login_with_wrong_password(anonymous_client, api_client, config):
    email = api_client.get(config.endpoint("get_user_profile")).json()["email"]
    payload = {"email": email, "password": "wrong-password"}

    response = anonymous_client.post(config.endpoint("login_user"), payload)

    assert response.status_code == 401


def test_login_with_unknown_email(anonymous_client, config):
    payload = {"email": new_user()["email"], "password": "any-password"}

    response = anonymous_client.post(config.endpoint("login_user"), payload)

    assert response.status_code == 401


# --- users ---


@pytest.mark.parametrize("field", ["firstName", "lastName", "password"])
def test_register_without_required_field(anonymous_client, config, field):
    payload = without(new_user(), field)

    response = anonymous_client.post(config.endpoint("add_user"), payload)

    assert_rejected_field(response, field)


def test_register_without_email(anonymous_client, config):
    response = anonymous_client.post(
        config.endpoint("add_user"), without(new_user(), "email")
    )

    # the API misleadingly answers "Email address is already in use",
    # so only the status is checked
    assert response.status_code == 400


@pytest.mark.parametrize(
    "field, value",
    [("email", "not-an-email"), ("password", "123456")],
    ids=["invalid email", "password too short"],
)
def test_register_with_invalid_field(anonymous_client, config, field, value):
    payload = new_user(**{field: value})

    response = anonymous_client.post(config.endpoint("add_user"), payload)

    assert_rejected_field(response, field)


def test_register_with_email_already_in_use(anonymous_client, api_client, config):
    email = api_client.get(config.endpoint("get_user_profile")).json()["email"]

    response = anonymous_client.post(config.endpoint("add_user"), new_user(email=email))

    assert response.status_code == 400
    assert response.json() == {"message": "Email address is already in use"}


# --- contacts ---


@pytest.mark.parametrize("field", ["firstName", "lastName"])
def test_add_contact_without_required_field(api_client, config, contact_payload, field):
    payload = without(contact_payload, field)

    response = api_client.post(config.endpoint("add_contact"), payload)

    assert_rejected_field(response, field)


@pytest.mark.parametrize(
    "field, value",
    [
        ("firstName", "x" * 21),
        ("birthdate", "1985-13-45"),
        ("email", "not-an-email"),
        ("phone", "abc"),
        ("postalCode", "abc"),
    ],
)
def test_add_contact_with_invalid_field(
    api_client, config, contact_payload, field, value
):
    payload = {**contact_payload, field: value}

    response = api_client.post(config.endpoint("add_contact"), payload)

    assert_rejected_field(response, field)


def test_put_contact_without_required_field(
    api_client, config, contact, contact_payload
):
    url = f"{config.endpoint('update_contact')}{contact['_id']}"

    response = api_client.put(url, without(contact_payload, "lastName"))

    assert_rejected_field(response, "lastName")
    assert api_client.get(url).json() == contact


@pytest.mark.parametrize(
    "field, value",
    [("firstName", ""), ("email", "not-an-email"), ("birthdate", "1985-13-45")],
)
def test_patch_contact_with_invalid_field(api_client, config, contact, field, value):
    url = f"{config.endpoint('update_contact')}{contact['_id']}"

    response = api_client.patch(url, {field: value})

    assert_rejected_field(response, field)
    assert api_client.get(url).json() == contact


@pytest.mark.parametrize(
    "contact_id, status_code",
    [(UNKNOWN_CONTACT_ID, 404), ("not-an-id", 400)],
    ids=["unknown id", "malformed id"],
)
@pytest.mark.parametrize(
    "method, endpoint",
    [
        ("get", "get_contact"),
        ("patch", "update_contact"),
        ("delete", "delete_contact"),
    ],
)
def test_contact_with_wrong_id(
    api_client, config, method, endpoint, contact_id, status_code
):
    response = getattr(api_client, method)(f"{config.endpoint(endpoint)}{contact_id}")

    assert response.status_code == status_code
