from uuid import uuid4


def test_update_user(temporary_client, config, login):
    updated_user = {
        "firstName": "Bogdan",
        "lastName": "Bogdanov",
        "email": f"updated-{uuid4().hex}@example.com",
        "password": uuid4().hex,
    }

    response = temporary_client.patch(config.endpoint("update_user"), updated_user)

    assert response.status_code == 200
    response_json = response.json()
    assert response_json["firstName"] == updated_user["firstName"]
    assert response_json["lastName"] == updated_user["lastName"]
    assert response_json["email"] == updated_user["email"]

    # the API does not return the password, so check it by logging in with it
    login(temporary_client, updated_user)
