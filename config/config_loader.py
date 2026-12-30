import os
from functools import cached_property

import yaml


class ConfigLoader:
    def __init__(self):
        self.config = self.load()

    @cached_property
    def config_protected(self):
        # read on first use: the tests do not need protected.yaml
        return self.load_protected()

    @classmethod
    def load(cls):
        config_path = os.path.join(os.path.dirname(__file__), "config.yaml")
        with open(config_path, "r", encoding="utf-8") as file:
            return yaml.safe_load(file)

    @classmethod
    def load_protected(cls):
        config_path = os.path.join(os.path.dirname(__file__), "protected.yaml")
        with open(config_path, "r", encoding="utf-8") as file:
            return yaml.safe_load(file)

    def email(self) -> str:
        return self.config_protected["my_user"]["email"]

    def password(self) -> str:
        return self.config_protected["my_user"]["password"]

    def first_name(self) -> str:
        return self.config_protected["my_user"]["first_name"]

    def last_name(self) -> str:
        return self.config_protected["my_user"]["last_name"]

    def id(self) -> str:
        return self.config_protected["my_user"]["_id"]

    def token(self) -> str:
        return self.config_protected["my_user"]["token"]

    def endpoint_login(self) -> str:
        return self.config["ContactList"]["endpoints"]["login_user"]

    def endpoint_logout(self) -> str:
        return self.config["ContactList"]["endpoints"]["logout_user"]

    def endpoint_delete_contact(self) -> str:
        return self.config["ContactList"]["endpoints"]["delete_contact"]

    def endpoint_add_contact(self) -> str:
        return self.config["ContactList"]["endpoints"]["add_contact"]

    def endpoint_add_user(self) -> str:
        return self.config["ContactList"]["endpoints"]["add_user"]

    def endpoint_delete_user(self) -> str:
        return self.config["ContactList"]["endpoints"]["delete_user"]

    def endpoint_update_user(self) -> str:
        return self.config["ContactList"]["endpoints"]["update_user"]

    def endpoint_get_contact_list(self) -> str:
        return self.config["ContactList"]["endpoints"]["get_contact_list"]

    def contact(self, name: str) -> dict:
        return self.config["ContactList"][name]
