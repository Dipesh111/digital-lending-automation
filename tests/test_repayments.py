import allure
import pytest
from playwright.sync_api import expect

from pages.loan_page import LoanPage
from utils import users

pytestmark = allure.feature("Repayments")


@pytest.fixture
def loan(login) -> LoanPage:
    page = LoanPage(login(users.MEERA))
    page.open_first_loan()
    expect(page.paid_count).to_have_text("2 of 24 EMIs paid")
    return page


def test_paying_an_emi_counts_it(loan):
    loan.pay_button.click()
    expect(loan.success).to_contain_text("for EMI 3")
    expect(loan.paid_count).to_have_text("3 of 24 EMIs paid")


def test_declined_payment_changes_nothing(loan):
    loan.payment_result.select_option("DECLINED")
    loan.pay_button.click()
    expect(loan.error).to_contain_text("Payment declined")
    expect(loan.paid_count).to_have_text("2 of 24 EMIs paid")
