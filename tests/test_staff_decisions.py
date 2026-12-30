import allure
import pytest
from playwright.sync_api import expect

from pages.staff_page import StaffPage
from utils import users

pytestmark = allure.feature("Staff decisions")


@pytest.fixture
def officer(login) -> StaffPage:
    return StaffPage(login(users.OFFICER))


def test_officer_cannot_approve_above_the_limit(officer):
    officer.open_application_of("Arjun Rao")  # ₹7,50,000
    officer.approve_button.click()
    expect(officer.error).to_contain_text("above your limit")
    expect(officer.status).to_have_text("With a loan officer")


def test_large_loan_goes_from_officer_to_manager(officer, login):
    officer.open_application_of("Arjun Rao")
    officer.send_to_manager_button.click()
    expect(officer.status).to_have_text("With a manager")

    manager = StaffPage(login(users.MANAGER))
    manager.open_application_of("Arjun Rao")
    manager.approve_button.click()
    expect(manager.status).to_have_text("Approved")


def test_low_score_needs_a_reason_to_approve(officer):
    officer.open_application_of("Farah Khan")  # credit score 655
    officer.approve_button.click()
    expect(officer.reason_error).to_contain_text("Write a reason")
    expect(officer.status).to_have_text("With a loan officer")

    officer.reason.fill("Steady income and a long work history.")
    officer.approve_button.click()
    expect(officer.status).to_have_text("Approved")
