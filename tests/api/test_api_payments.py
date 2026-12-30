import allure
import pytest

from utils import users
from utils.api import Api, expect_ok, expect_refused, new_key

pytestmark = allure.feature("API: repayments")


@pytest.fixture
def meera(api_login) -> Api:
    """A customer who has paid 2 of 24 EMIs."""
    return api_login(users.MEERA)


def test_payment_is_for_the_next_emi(meera):
    loan = meera.first_loan()
    payment = expect_ok(meera.pay(loan["id"], new_key()))
    assert (payment["status"], payment["instalment_number"], payment["amount"]) == ("SUCCESS", 3, loan["next"]["to_pay"])
    after = meera.first_loan()
    assert (after["paid_count"], after["next"]["number"]) == (3, 4)


def test_same_payment_sent_twice_is_charged_once(meera):
    """A double click or a lost answer must not take the money twice."""
    loan, key = meera.first_loan(), new_key()
    first = expect_ok(meera.pay(loan["id"], key))
    second = expect_ok(meera.pay(loan["id"], key))
    assert (second["id"], second["status"]) == (first["id"], "SUCCESS")
    assert meera.first_loan()["paid_count"] == 3


def test_declined_payment_can_be_tried_again(meera):
    loan = meera.first_loan()
    declined = meera.pay(loan["id"], new_key(), simulate="DECLINED")
    assert (declined.status, declined.json()["status"]) == (402, "FAILED")
    assert meera.first_loan()["paid_count"] == 2
    expect_ok(meera.pay(loan["id"], new_key()))
    assert meera.first_loan()["paid_count"] == 3


def test_payment_without_a_key_is_refused(meera):
    loan = meera.first_loan()
    response = meera.call("POST", f"/loans/{loan['id']}/payments", {"simulate": "SUCCESS"})
    expect_refused(response, 422, "VALIDATION_FAILED")
    assert meera.first_loan()["paid_count"] == 2
