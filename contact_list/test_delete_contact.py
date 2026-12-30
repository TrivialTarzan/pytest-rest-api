def test_delete_contact(
    api_client,
    endpoint_delete_contact,
    endpoint_get_contact_list,
    login_and_logout,
    contact,
):
    headers = {"Authorization": f"Bearer {login_and_logout}"}

    response = api_client.delete(f"{endpoint_delete_contact}{contact['_id']}", headers)

    assert response.status_code == 200
    contacts = api_client.get(endpoint_get_contact_list, headers).json()
    assert contact["_id"] not in [item["_id"] for item in contacts]
