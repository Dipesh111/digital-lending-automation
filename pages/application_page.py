from playwright.sync_api import Page


class ApplicationPage:
    """What a customer sees after submitting. The status updates by itself."""

    def __init__(self, page: Page):
        self.status = page.get_by_test_id("application-status")
        self.accept_button = page.get_by_test_id("accept-offer")
