def test_add_contact(
    api_client, endpoint_add_contact, contact_payload, login_and_logout
):
    headers = {"Authorization": f"Bearer {login_and_logout}"}

    response = api_client.post(endpoint_add_contact, headers, contact_payload)

    assert response.status_code == 201
    response_json = response.json()
    for field, value in contact_payload.items():
        assert response_json[field] == value, field
    assert "_id" in response_json
    assert "owner" in response_json
