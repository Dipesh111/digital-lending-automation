"""Settings of the tests. No password or key is written here: they come from the environment or an .env file.

The first place that has a value wins:
1. environment variables
2. .env in this project (optional)
3. the .env of the Digital Lending app
"""
import os
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent.parent


class Secret:
    """Holds a private value and hides it if it is ever printed, for example in a test report."""

    def __init__(self, value: str):
        self._value = value

    def reveal(self) -> str:
        return self._value

    def __repr__(self) -> str:
        return "<hidden>"


_own = {**dotenv_values(ROOT / ".env"), **os.environ}
APP_ENV_FILE = Path(_own.get("APP_ENV_FILE") or ROOT.parent / "Digital-Lending" / ".env")
_app = dotenv_values(APP_ENV_FILE)


def _secret(name: str) -> Secret:
    value = _own.get(name) or _app.get(name)
    if not value:
        raise RuntimeError(
            f"{name} was not found. Run setup.cmd in the Digital-Lending project first. If that project is not at "
            f"{APP_ENV_FILE.parent}, set APP_ENV_FILE as .env.example shows."
        )
    return Secret(value)


BASE_URL = (_own.get("BASE_URL") or "http://localhost:4000").rstrip("/")

# The app's docker-compose.yml opens PostgreSQL to this computer only, on port 5433.
DB_HOST = _own.get("DB_HOST") or "127.0.0.1"
DB_PORT = int(_own.get("DB_PORT") or 5433)
DB_NAME = _own.get("DB_NAME") or "lending"
DB_USER = _own.get("DB_USER") or "lending"

# Every test deletes the app's data first, so the tests only run against this computer.
_LOCAL = ("localhost", "127.0.0.1")
if urlsplit(BASE_URL).hostname not in _LOCAL:
    raise RuntimeError(f"BASE_URL is {BASE_URL}. These tests delete all data, so they only run against localhost.")
if DB_HOST not in _LOCAL:
    raise RuntimeError(f"DB_HOST is {DB_HOST}. It must be the database of the app on this computer.")

SEED_PASSWORD = _secret("SEED_PASSWORD")
TEST_KEY = _secret("TEST_KEY")


def db_password() -> Secret:
    """Read only when a DB test needs it, so the UI and API tests run without it."""
    return _secret("DB_PASSWORD")
