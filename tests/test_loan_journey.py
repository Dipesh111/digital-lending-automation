import allure
import pytest
from playwright.sync_api import expect

from pages.application_page import ApplicationPage
from pages.apply_page import ApplyPage
from pages.loan_page import LoanPage
from pages.staff_page import StaffPage
from utils import users

pytestmark = allure.feature("Loan journey")

# The credit score is fetched in the background, and tried again every 10 seconds.
SCORE_TIMEOUT = 30_000


@pytest.mark.journey
def test_loan_from_application_to_first_emi(login):
    customer = login(users.KAVYA)
    application = ApplicationPage(customer)

    with allure.step("The customer applies for ₹2,00,000 over 24 months"):
        form = ApplyPage(customer)
        form.open()
        form.fill_details(amount=200_000, months=24, income=50_000)
        expect(form.new_emi).to_have_text("₹9,415")
        form.save_details()
        form.upload("PAN", "SALARY", "BANK")
        form.submit()

    with allure.step("The credit score arrives and the application goes to an officer"):
        expect(application.status).to_have_text("With a loan officer", timeout=SCORE_TIMEOUT)

    officer = StaffPage(login(users.OFFICER))
    with allure.step("The loan officer approves"):
        officer.open_application_of("Kavya Menon")
        officer.approve_button.click()
        expect(officer.status).to_have_text("Approved")

    with allure.step("The customer's page updates by itself, and she accepts the offer"):
        expect(application.status).to_have_text("Approved")
        application.accept_button.click()
        loan = LoanPage(customer)
        expect(loan.paid_count).to_have_text("0 of 24 EMIs paid")
        expect(loan.to_pay).to_have_text("₹9,415")

    with allure.step("The customer pays the first EMI"):
        loan.pay_button.click()
        expect(loan.paid_count).to_have_text("1 of 24 EMIs paid")
