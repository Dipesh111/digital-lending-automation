import secrets

import allure
import pytest

from utils import users
from utils.api import expect_ok, expect_refused
from utils.config import Secret

pytestmark = allure.feature("API: accounts and access")


def wrong_password() -> Secret:
    return Secret("wrong-" + secrets.token_hex(8))


@pytest.mark.parametrize("email, role", [
    (users.KAVYA, "CUSTOMER"),
    (users.OFFICER, "OFFICER"),
    (users.MANAGER, "MANAGER"),
    (users.ADMIN, "ADMIN"),
])
def test_login_gives_a_working_token(api_login, email, role):
    me = expect_ok(api_login(email).call("GET", "/auth/me"))
    assert (me["email"], me["role"]) == (email, role)
    assert not [name for name in me if "password" in name]


def test_unknown_email_and_wrong_password_look_the_same(visitor):
    """Otherwise anyone could find out who has an account."""
    wrong = expect_refused(visitor.login(users.KAVYA, wrong_password()), 401, "BAD_CREDENTIALS")
    unknown = expect_refused(visitor.login("nobody@example.com", wrong_password()), 401, "BAD_CREDENTIALS")
    assert wrong == unknown


def test_account_locks_after_five_wrong_passwords(visitor):
    for _ in range(5):
        expect_refused(visitor.login(users.KAVYA, wrong_password()), 401, "BAD_CREDENTIALS")
    # Now even the right password is refused.
    expect_refused(visitor.login(users.KAVYA), 423, "ACCOUNT_LOCKED")


@pytest.mark.parametrize("path", ["/auth/me", "/applications", "/loans", "/staff/applications", "/admin/summary"])
def test_private_pages_need_a_token(visitor, path):
    expect_refused(visitor.call("GET", path), 401, "UNAUTHORIZED")


def test_made_up_token_is_refused(visitor):
    stranger = visitor.with_token(Secret("not-a-real-token"))
    expect_refused(stranger.call("GET", "/auth/me"), 401, "UNAUTHORIZED")


@pytest.mark.parametrize("email, path", [
    pytest.param(users.KAVYA, "/staff/applications", id="customer-staff"),
    pytest.param(users.KAVYA, "/admin/summary", id="customer-admin"),
    pytest.param(users.OFFICER, "/admin/summary", id="officer-admin"),
    pytest.param(users.OFFICER, "/loans", id="officer-customer"),
])
def test_each_role_is_kept_out_of_the_others(api_login, email, path):
    expect_refused(api_login(email).call("GET", path), 403, "FORBIDDEN")


def test_customer_cannot_see_another_customers_application(api_login):
    application = api_login(users.ARJUN).first_application()
    expect_refused(api_login(users.KAVYA).call("GET", f"/applications/{application['id']}"), 404, "NOT_FOUND")


def test_customer_cannot_see_or_pay_another_customers_loan(api_login):
    loan = api_login(users.MEERA).first_loan()
    kavya = api_login(users.KAVYA)
    expect_refused(kavya.call("GET", f"/loans/{loan['id']}"), 404, "NOT_FOUND")
    expect_refused(kavya.pay(loan["id"], "not-my-loan"), 404, "NOT_FOUND")
