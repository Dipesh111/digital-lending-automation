from playwright.sync_api import Page

from utils.config import SEED_PASSWORD, Secret


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.email = page.get_by_test_id("input-email")
        self.password = page.get_by_test_id("input-password")
        self.submit = page.get_by_test_id("login-submit")
        self.error = page.get_by_test_id("login-error")
        self.signed_in_user = page.get_by_test_id("nav-user")

    def open(self) -> None:
        self.page.goto("/login")

    def try_login(self, email: str, password: Secret) -> None:
        self.email.fill(email)
        self.password.fill(password.reveal())
        self.submit.click()

    def login_as(self, email: str) -> None:
        """Signs in as a sample account and waits until it worked."""
        self.open()
        self.try_login(email, SEED_PASSWORD)
        # Not expect(): when it fails, it prints the whole form, with the password in it.
        self.signed_in_user.or_(self.error).wait_for()
        if self.error.is_visible():
            raise AssertionError(f"Could not sign in as {email}: {self.error.inner_text()}")
