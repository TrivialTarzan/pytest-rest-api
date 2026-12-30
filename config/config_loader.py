from functools import cached_property
from pathlib import Path

import yaml


def load_yaml(name: str) -> dict:
    return yaml.safe_load(Path(__file__).with_name(name).read_text(encoding="utf-8"))


class ConfigLoader:
    """Settings of one API, i.e. one top-level section of config.yaml."""

    def __init__(self, api: str = "ContactList"):
        self.config = load_yaml("config.yaml")[api]
        self.base_url = self.config["base_url"]

    @cached_property
    def my_user(self) -> dict:
        # read on first use: the tests do not need protected.yaml
        return load_yaml("protected.yaml")["my_user"]

    def endpoint(self, name: str) -> str:
        return self.config["endpoints"][name]

    def contact(self, name: str) -> dict:
        return self.config[name]
