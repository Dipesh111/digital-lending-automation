import os

import allure
import pytest
from playwright.sync_api import Page

from pages.login_page import LoginPage
from utils import config, test_tools


def pytest_addoption(parser):
    parser.addoption("--bug", action="append", default=[], metavar="ID",
                     help="Switch on a practice bug for the whole run. Its ID is on the app's Test tools page.")
    parser.addoption("--headless", action="store_true", help="Run without showing the browser.")


def pytest_configure(config):
    # The browser is visible on your computer. CI servers have no screen, and they all set CI=true.
    on_ci = os.environ.get("CI", "").lower() in ("1", "true")
    config.option.headed = not (config.getoption("--headless") or on_ci)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """Adds a screenshot of every open page to the Allure report when a test fails."""
    report = yield
    if report.failed and report.when in ("setup", "call"):
        context = item.funcargs.get("context")
        browser = context.browser if context else item.funcargs.get("browser")
        for open_context in browser.contexts if browser else []:
            for page in open_context.pages:
                try:
                    picture = page.screenshot(timeout=5_000)
                except Exception:  # A broken page must not hide the real failure.
                    continue
                allure.attach(picture, name=f"Screenshot: {page.url}", attachment_type=allure.attachment_type.PNG)
    return report


@pytest.fixture(scope="session")
def base_url() -> str:
    return config.BASE_URL


@pytest.fixture(scope="session", autouse=True)
def app_is_ready(request):
    """Stops the run with one clear message, instead of many failures, if the app is not running."""
    try:
        known = {b["id"] for b in test_tools.state()["bugs"]}
    except RuntimeError as e:
        pytest.exit(str(e), returncode=2)
    unknown = set(request.config.getoption("--bug")) - known
    if unknown:
        pytest.exit("There is no practice bug called " + ", ".join(sorted(unknown)), returncode=2)
    yield
    test_tools.reset()


@pytest.fixture(autouse=True)
def fresh_data(app_is_ready, request):
    """Every test starts from the same sample data, so the order of the tests does not matter."""
    test_tools.reset()
    bugs = request.config.getoption("--bug")
    if bugs:
        test_tools.set_bugs(bugs)


@pytest.fixture
def login(new_context):
    """login(email) signs in and returns that person's page. Each person gets a separate browser session."""

    def _login(email: str) -> Page:
        page = new_context().new_page()
        with allure.step(f"Sign in as {email}"):
            LoginPage(page).login_as(email)
        return page

    return _login
