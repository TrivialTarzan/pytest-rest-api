def test_get_contact_list(
    api_client, endpoint_get_contact_list, login_and_logout, contact
):
    headers = {"Authorization": f"Bearer {login_and_logout}"}

    response = api_client.get(endpoint_get_contact_list, headers)

    assert response.status_code == 200
    contacts = response.json()
    assert isinstance(contacts, list), "Response is not a list"
    assert contact in contacts
