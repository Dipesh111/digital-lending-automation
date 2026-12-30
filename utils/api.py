"""Calls the app's API directly, without opening a page."""
import uuid

from playwright.sync_api import APIRequestContext, APIResponse

from utils.config import SEED_PASSWORD, Secret
from utils.sample_files import pdf

PREFIX = "/api/v1"


def new_key() -> str:
    """A new Idempotency-Key. The app treats two payments with the same key as one."""
    return uuid.uuid4().hex


def loan_request(**changes) -> dict:
    """A loan request that meets every rule. Pass only what your test needs to change."""
    return {"date_of_birth": "1995-06-15", "monthly_income": 60_000, "existing_emis": 0,
            "amount": 200_000, "months": 24} | changes


class Api:
    """The API as one person sees it. Without a token, it is a visitor who has not signed in.

    Every method returns the raw response, so a test can check a refusal as easily as a success.
    """

    def __init__(self, request: APIRequestContext, token: Secret | None = None):
        self._request = request
        self._token = token

    def with_token(self, token: Secret) -> "Api":
        return Api(self._request, token)

    def call(self, method: str, path: str, body: dict | None = None, headers: dict | None = None,
             form: dict | None = None) -> APIResponse:
        headers = dict(headers or {})
        if self._token:
            headers["Authorization"] = f"Bearer {self._token.reveal()}"
        return self._request.fetch(PREFIX + path, method=method, data=body, multipart=form, headers=headers)

    # Accounts
    def login(self, email: str, password: Secret = SEED_PASSWORD) -> APIResponse:
        return self.call("POST", "/auth/login", {"email": email, "password": password.reveal()})

    # Applying
    def create_application(self, **changes) -> APIResponse:
        return self.call("POST", "/applications", loan_request(**changes))

    def upload(self, application_id: str, kind: str, file: dict | None = None) -> APIResponse:
        """Kinds are PAN, SALARY and BANK."""
        return self.call("POST", f"/applications/{application_id}/documents", form={"kind": kind, "file": file or pdf(kind)})

    def submit(self, application_id: str) -> APIResponse:
        return self.call("POST", f"/applications/{application_id}/submit")

    def accept(self, application_id: str) -> APIResponse:
        return self.call("POST", f"/applications/{application_id}/accept")

    # Staff
    def decide(self, application_id: str, decision: str, reason: str = "") -> APIResponse:
        """Decisions are APPROVE, REJECT and SEND_TO_MANAGER."""
        return self.call("POST", f"/staff/applications/{application_id}/decision", {"decision": decision, "reason": reason})

    # Loans
    def pay(self, loan_id: str, key: str, simulate: str = "SUCCESS") -> APIResponse:
        return self.call("POST", f"/loans/{loan_id}/payments", {"simulate": simulate}, {"Idempotency-Key": key})

    # Shortcuts for what the sample data holds
    def first_application(self) -> dict:
        return self._json("/applications")[0]

    def first_loan(self) -> dict:
        """The customer's newest loan, with its instalments and payments."""
        return self._json("/loans/" + self._json("/loans")[0]["id"])

    def _json(self, path: str):
        response = self.call("GET", path)
        assert response.status == 200, f"GET {path} answered {response.status}: {response.text()[:300]}"
        return response.json()


def expect_refused(response: APIResponse, status: int, code: str) -> dict:
    """Checks the status and the app's own error code, and returns the whole error."""
    assert response.status == status, f"Expected {status} {code}, got {response.status}: {response.text()[:300]}"
    error = response.json()
    assert error["code"] == code
    return error


def expect_ok(response: APIResponse, status: int = 200) -> dict:
    assert response.status == status, f"Expected {status}, got {response.status}: {response.text()[:300]}"
    return response.json()
