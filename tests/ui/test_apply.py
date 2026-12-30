import allure
import pytest
from playwright.sync_api import expect

from pages.apply_page import ApplyPage
from utils import users

pytestmark = allure.feature("Apply for a loan")


@pytest.fixture
def apply_page(login) -> ApplyPage:
    page = ApplyPage(login(users.KAVYA))
    page.open()
    return page


@pytest.mark.parametrize("amount", [49_999, 1_000_001])
def test_amount_outside_the_limits_is_refused(apply_page, amount):
    apply_page.fill_details(amount=amount)
    apply_page.save_details()
    expect(apply_page.amount_error).to_be_visible()
    expect(apply_page.step).to_contain_text("Step 1 of 3")


@pytest.mark.parametrize("amount", [50_000, 1_000_000])
def test_amount_at_the_limits_is_accepted(apply_page, amount):
    apply_page.fill_details(amount=amount)
    apply_page.save_details()
    expect(apply_page.step).to_contain_text("Step 2 of 3")


def test_all_three_documents_are_needed(apply_page):
    apply_page.fill_details()
    apply_page.save_details()
    apply_page.upload("PAN", "SALARY")
    expect(apply_page.review_button).to_be_disabled()
    apply_page.upload("BANK")
    expect(apply_page.review_button).to_be_enabled()
