import pytest


@pytest.mark.parametrize(
    "name", ["contact1", "contact2", "contact3", "contact4", "contact5"]
)
def test_add_contact(api_client, config, name):
    payload = config.contact(name)

    response = api_client.post(config.endpoint("add_contact"), payload)

    assert response.status_code == 201
    response_json = response.json()
    for field, value in payload.items():
        assert response_json[field] == value, field
    assert "_id" in response_json
    assert "owner" in response_json
