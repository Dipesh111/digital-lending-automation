from playwright.sync_api import Page


class StaffPage:
    """The list of applications and the review page, for loan officers and managers."""

    def __init__(self, page: Page):
        self.page = page
        self.status = page.get_by_test_id("review-status")
        self.reason = page.get_by_test_id("input-reason")
        self.reason_error = page.get_by_test_id("error-reason")
        self.error = page.get_by_test_id("decision-error")
        self.approve_button = page.get_by_test_id("approve")
        self.send_to_manager_button = page.get_by_test_id("send-to-manager")

    def open_application_of(self, customer: str) -> None:
        self.page.goto("/staff")
        row = self.page.get_by_test_id("queue").get_by_role("row").filter(has_text=customer)
        row.get_by_role("link").click()
        self.status.wait_for()
