"""
This file serves as a testing ground for experimenting with different functions and
classes before integrating them into the actual test files
"""

from api_client.api_client import ApiClient
from config.config_loader import ConfigLoader

config = ConfigLoader()
api_client = ApiClient(config.base_url)

credentials = {
    "email": config.my_user["email"],
    "password": config.my_user["password"],
}
response = api_client.post(config.endpoint("login_user"), credentials)
print("Login status code:", response.status_code)
assert response.status_code == 200
api_client.set_token(response.json()["token"])

response = api_client.get(config.endpoint("get_contact_list"))
print("Contact list status code:", response.status_code)
assert response.status_code == 200
print(response.json())
