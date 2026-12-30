"""Settings of the tests. They all come from the .env file in this project. .env.example lists them."""
import os
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


class Secret:
    """Holds a private value and hides it if it is ever printed, for example in a test report."""

    def __init__(self, value: str):
        self._value = value

    def reveal(self) -> str:
        return self._value

    def __repr__(self) -> str:
        return "<hidden>"


def setting(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"{name} is missing. Add it to the .env file in this project. .env.example lists every setting.")
    return value


# The app: website and API
BASE_URL = setting("BASE_URL").rstrip("/")
SEED_PASSWORD = Secret(setting("SEED_PASSWORD"))
TEST_KEY = Secret(setting("TEST_KEY"))

# The app's database
DB_HOST = setting("DB_HOST")
DB_PORT = int(setting("DB_PORT"))
DB_NAME = setting("DB_NAME")
DB_USER = setting("DB_USER")
DB_PASSWORD = Secret(setting("DB_PASSWORD"))

# Every test deletes the app's data first, so the tests only run against this computer.
for name, host in {"BASE_URL": urlsplit(BASE_URL).hostname, "DB_HOST": DB_HOST}.items():
    if host not in ("localhost", "127.0.0.1"):
        raise RuntimeError(f"{name} points to {host}. These tests delete all data, so they only run against localhost.")
