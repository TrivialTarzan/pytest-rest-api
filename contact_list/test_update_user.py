from uuid import uuid4


def test_update_user(
    api_client, endpoint_update_user, login, temporary_user
):
    updated_user = {
        "firstName": "Bogdan",
        "lastName": "Bogdanov",
        "email": f"updated-{uuid4().hex}@example.com",
        "password": uuid4().hex,
    }
    headers = {"Authorization": f"Bearer {temporary_user['token']}"}

    response = api_client.patch(endpoint_update_user, headers, updated_user)

    assert response.status_code == 200
    response_json = response.json()
    assert response_json["firstName"] == updated_user["firstName"]
    assert response_json["lastName"] == updated_user["lastName"]
    assert response_json["email"] == updated_user["email"]

    # the API does not return the password, so check it by logging in with it
    temporary_user["token"] = login(updated_user)
