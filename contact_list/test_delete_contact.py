def test_delete_contact(api_client, config, contact):
    response = api_client.delete(f"{config.endpoint('delete_contact')}{contact['_id']}")

    assert response.status_code == 200
    contacts = api_client.get(config.endpoint("get_contact_list")).json()
    assert contact["_id"] not in [item["_id"] for item in contacts]
