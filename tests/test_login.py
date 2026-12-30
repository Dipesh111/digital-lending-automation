import secrets

import allure
import pytest
from playwright.sync_api import Page, expect

from pages.login_page import LoginPage
from utils import users
from utils.config import Secret

pytestmark = allure.feature("Login")


@pytest.mark.smoke
@pytest.mark.parametrize("email, name, start_page", [
    pytest.param(users.KAVYA, "Kavya Menon", "/my", id="customer"),
    pytest.param(users.OFFICER, "Omkar Joshi", "/staff", id="officer"),
    pytest.param(users.MANAGER, "Mala Iyer", "/staff", id="manager"),
    pytest.param(users.ADMIN, "Admin", "/admin", id="admin"),
])
def test_each_role_signs_in_to_its_own_page(login, base_url, email, name, start_page):
    page = login(email)
    expect(page.get_by_test_id("nav-user")).to_have_text(name)
    expect(page).to_have_url(base_url + start_page)


def test_wrong_password_is_refused(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.try_login(users.KAVYA, Secret("wrong-" + secrets.token_hex(8)))
    expect(login_page.error).to_have_text("The email or password is wrong.")
    expect(login_page.signed_in_user).to_have_count(0)
