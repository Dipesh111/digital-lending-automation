import allure
import pytest

from utils import users
from utils.api import expect_ok, expect_refused

pytestmark = allure.feature("API: staff decisions")


@pytest.fixture
def large_loan(api_login) -> str:
    """Arjun's ₹7,50,000, waiting for an officer."""
    return api_login(users.ARJUN).first_application()["id"]


@pytest.fixture
def low_score(api_login) -> str:
    """Farah's application, with a credit score of 655, waiting for an officer."""
    return api_login(users.FARAH).first_application()["id"]


def test_customer_cannot_approve_their_own_loan(api_login, low_score):
    expect_refused(api_login(users.FARAH).decide(low_score, "APPROVE", "Please"), 403, "FORBIDDEN")


def test_officer_cannot_approve_above_the_limit(api_login, large_loan):
    officer = api_login(users.OFFICER)
    expect_refused(officer.decide(large_loan, "APPROVE", "Good customer"), 409, "ABOVE_LIMIT")
    assert expect_ok(officer.call("GET", f"/staff/applications/{large_loan}"))["status"] == "IN_REVIEW"


def test_manager_decides_only_after_the_officer_hands_over(api_login, large_loan):
    manager = api_login(users.MANAGER)
    expect_refused(manager.decide(large_loan, "APPROVE"), 409, "WRONG_STATUS")
    assert expect_ok(api_login(users.OFFICER).decide(large_loan, "SEND_TO_MANAGER"))["status"] == "WITH_MANAGER"
    assert expect_ok(manager.decide(large_loan, "APPROVE"))["status"] == "APPROVED"


@pytest.mark.parametrize("decision", ["APPROVE", "REJECT"])
def test_low_score_decision_needs_a_reason(api_login, low_score, decision):
    officer = api_login(users.OFFICER)
    # Spaces are not a reason.
    error = expect_refused(officer.decide(low_score, decision, "   "), 422, "REASON_NEEDED")
    assert list(error["fields"]) == ["reason"]


def test_a_decision_cannot_be_made_twice(api_login, low_score):
    officer = api_login(users.OFFICER)
    expect_ok(officer.decide(low_score, "REJECT", "Score too low"))
    expect_refused(officer.decide(low_score, "APPROVE", "Changed my mind"), 409, "WRONG_STATUS")
