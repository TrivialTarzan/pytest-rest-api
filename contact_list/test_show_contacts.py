def test_get_contact_list(api_client, config, contact):
    response = api_client.get(config.endpoint("get_contact_list"))

    assert response.status_code == 200
    contacts = response.json()
    assert isinstance(contacts, list), "Response is not a list"
    assert contact in contacts
