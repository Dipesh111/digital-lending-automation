"""Calls the app's test tools: put the sample data back and switch practice bugs on."""
import json
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

from utils.config import BASE_URL, TEST_KEY

INDIA = timezone(timedelta(hours=5, minutes=30))  # The app counts its days in India time.

# The app runs on this computer, so a company proxy must not get in the way.
_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _call(method: str, path: str, body: dict | None = None) -> dict:
    request = urllib.request.Request(
        f"{BASE_URL}/api/v1/test{path}",
        method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"X-Test-Key": TEST_KEY.reveal(), "Content-Type": "application/json"},
    )
    try:
        with _opener.open(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"The test tools answered {e.code}: {e.read().decode(errors='replace')[:300]}") from None
    except OSError as e:
        raise RuntimeError(f"The app does not answer at {BASE_URL}. Is it running? ({e})") from None


def state() -> dict:
    return _call("GET", "/state")


def reset() -> None:
    """Loads the sample data again and turns every practice bug off."""
    _call("POST", "/reset")


def move_clock_to_day(day: int) -> None:
    """Moves the app's clock forward to the next date with this day of the month. reset() puts it back."""
    now = datetime.fromisoformat(state()["now"]).astimezone(INDIA)
    days = next(n for n in range(63) if (now + timedelta(days=n)).day == day)
    if days:
        _call("POST", "/clock", {"minutes": days * 24 * 60})


def set_bugs(ids: list[str]) -> None:
    _call("PUT", "/bugs", {"ids": ids})
