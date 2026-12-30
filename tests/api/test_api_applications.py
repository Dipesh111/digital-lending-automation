import allure
import pytest

from utils import users
from utils.api import Api, expect_ok, expect_refused

pytestmark = allure.feature("API: applications")


@pytest.fixture
def kavya(api_login) -> Api:
    return api_login(users.KAVYA)


@pytest.mark.parametrize("field, value", [
    ("amount", 49_999), ("amount", 1_000_001), ("amount", "abc"),
    ("months", 5), ("months", 61),
    ("date_of_birth", "2999-01-01"),
])
def test_bad_value_is_refused_and_named(kavya, field, value):
    error = expect_refused(kavya.create_application(**{field: value}), 422, "VALIDATION_FAILED")
    assert list(error["fields"]) == [field]


@pytest.mark.parametrize("amount, months", [(50_000, 6), (1_000_000, 60)])
def test_smallest_and_largest_loan_are_accepted(kavya, amount, months):
    application = expect_ok(kavya.create_application(amount=amount, months=months), 201)
    assert (application["status"], application["amount"], application["months"]) == ("DRAFT", amount, months)


def test_only_one_open_application(kavya):
    expect_ok(kavya.create_application(), 201)
    expect_refused(kavya.create_application(), 409, "OPEN_APPLICATION")


def test_submit_without_all_documents_is_refused(kavya):
    application = expect_ok(kavya.create_application(), 201)
    expect_ok(kavya.upload(application["id"], "PAN"), 201)
    error = expect_refused(kavya.submit(application["id"]), 409, "DOCUMENTS_MISSING")
    assert error["missing"] == ["SALARY", "BANK"]


def test_file_that_only_looks_like_a_pdf_is_refused(kavya):
    application = expect_ok(kavya.create_application(), 201)
    fake = {"name": "salary.pdf", "mimeType": "application/pdf", "buffer": b"This is plain text."}
    expect_refused(kavya.upload(application["id"], "SALARY", fake), 415, "FILE_TYPE")


@pytest.mark.parametrize("changes", [
    pytest.param({"monthly_income": 24_999, "amount": 50_000}, id="income"),
    pytest.param({"existing_emis": 14_586}, id="emi-share"),  # with the new EMI of ₹9,415: just over 40% of ₹60,000
])
def test_submit_checks_the_lending_rules(kavya, changes):
    application = expect_ok(kavya.create_application(**changes), 201)
    for kind in ("PAN", "SALARY", "BANK"):
        expect_ok(kavya.upload(application["id"], kind), 201)
    expect_refused(kavya.submit(application["id"]), 409, "RULES_NOT_MET")
