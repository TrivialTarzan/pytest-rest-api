def test_get_contact_list(api_client, config, login_and_logout, contact):
    headers = {"Authorization": f"Bearer {login_and_logout}"}

    response = api_client.get(config.endpoint("get_contact_list"), headers)

    assert response.status_code == 200
    contacts = response.json()
    assert isinstance(contacts, list), "Response is not a list"
    assert contact in contacts
