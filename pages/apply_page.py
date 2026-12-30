from playwright.sync_api import Page

from utils.sample_files import pdf


class ApplyPage:
    """The three-step form: details, documents, submit."""

    def __init__(self, page: Page):
        self.page = page
        self.step = page.get_by_test_id("step")
        self.new_emi = page.get_by_test_id("new-emi")
        self.amount_error = page.get_by_test_id("error-amount")
        self.review_button = page.get_by_test_id("to-review")

    def open(self) -> None:
        self.page.goto("/apply")

    def fill_details(self, amount: int = 200_000, months: int = 24, income: int = 50_000, other_emis: int = 0,
                     date_of_birth: str = "1995-06-15") -> None:
        values = {"date_of_birth": date_of_birth, "monthly_income": income, "existing_emis": other_emis,
                  "amount": amount, "months": months}
        for name, value in values.items():
            self.page.get_by_test_id(f"input-{name}").fill(str(value))

    def save_details(self) -> None:
        self.page.get_by_test_id("to-documents").click()

    def upload(self, *kinds: str) -> None:
        """Kinds are PAN, SALARY and BANK."""
        for kind in kinds:
            self.page.get_by_test_id(f"file-{kind}").set_input_files(pdf(kind))
            self.page.get_by_test_id(f"added-{kind}").wait_for()

    def submit(self) -> None:
        self.review_button.click()
        self.page.get_by_test_id("submit-application").click()
