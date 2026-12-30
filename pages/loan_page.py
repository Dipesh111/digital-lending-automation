from playwright.sync_api import Page


class LoanPage:
    def __init__(self, page: Page):
        self.page = page
        self.paid_count = page.get_by_test_id("paid-count")
        self.to_pay = page.get_by_test_id("to-pay")
        self.pay_button = page.get_by_test_id("pay-emi")
        self.payment_result = page.get_by_test_id("input-simulate")
        self.success = page.get_by_test_id("loan-ok")
        self.error = page.get_by_test_id("loan-error")

    def open_first_loan(self) -> None:
        self.page.goto("/my")
        self.page.get_by_test_id("loans").get_by_role("link").first.click()
        self.paid_count.wait_for()
