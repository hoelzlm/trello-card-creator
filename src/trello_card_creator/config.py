import os
from dataclasses import dataclass


class ConfigError(Exception):
    pass


@dataclass
class Config:
    api_key: str
    api_token: str


def load_config() -> Config:
    api_key = os.environ.get("TRELLO_API_KEY")
    api_token = os.environ.get("TRELLO_API_TOKEN")

    if not api_key:
        raise ConfigError("Missing required environment variable: TRELLO_API_KEY")
    if not api_token:
        raise ConfigError("Missing required environment variable: TRELLO_API_TOKEN")

    return Config(api_key=api_key, api_token=api_token)
