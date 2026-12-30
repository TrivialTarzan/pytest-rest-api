import pytest


def get_contact(api_client, config, contact_id):
    response = api_client.get(f"{config.endpoint('get_contact')}{contact_id}")
    assert response.status_code == 200
    return response.json()


def test_get_contact(api_client, config, contact):
    assert get_contact(api_client, config, contact["_id"]) == contact


@pytest.mark.parametrize(
    "changes",
    [
        {"firstName": "Juan"},
        {"email": "new.address@example.com", "phone": "+34612345678"},
        {"street2": ""},
    ],
    ids=["one field", "two fields", "cleared field"],
)
def test_patch_changes_only_given_fields(api_client, config, contact, changes):
    url = f"{config.endpoint('update_contact')}{contact['_id']}"

    response = api_client.patch(url, changes)

    assert response.status_code == 200
    expected = {**contact, **changes}
    assert response.json() == expected
    assert get_contact(api_client, config, contact["_id"]) == expected


@pytest.mark.parametrize("name", ["contact2", "contact3", "contact4", "contact5"])
def test_put_replaces_all_fields(api_client, config, contact, name):
    replacement = config.contact(name)
    url = f"{config.endpoint('update_contact')}{contact['_id']}"

    response = api_client.put(url, replacement)

    assert response.status_code == 200
    expected = {**contact, **replacement}
    assert response.json() == expected
    assert get_contact(api_client, config, contact["_id"]) == expected


def test_put_clears_omitted_fields(api_client, config, contact, contact_payload):
    names = {"firstName": "Juan", "lastName": "Pérez"}
    url = f"{config.endpoint('update_contact')}{contact['_id']}"

    response = api_client.put(url, names)

    assert response.status_code == 200
    updated = get_contact(api_client, config, contact["_id"])
    for field in contact_payload:
        # cleared fields may come back as null or be left out
        assert updated.get(field) == names.get(field), field
