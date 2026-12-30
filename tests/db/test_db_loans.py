import allure
import pytest

from utils import test_tools, users
from utils.api import Api, expect_ok, new_key

pytestmark = allure.feature("DB: loans and payments")


@pytest.fixture
def meera(api_login) -> Api:
    """A customer who has paid 2 of 24 EMIs."""
    return api_login(users.MEERA)


def saved_loan(db, loan_id: str) -> dict:
    """The loan and all of its EMIs, to compare before and after."""
    return {"loan": db.row("select * from loans where id = %(id)s", id=loan_id),
            "emis": db.rows("select * from instalments where loan_id = %(id)s order by number", id=loan_id)}


def payments_with(db, key: str) -> list[dict]:
    return db.rows("select status, kind, amount, instalment_number from payments where idempotency_key = %(key)s", key=key)


def times_paid_in_history(db, reference: str) -> int:
    return db.row("select count(*) n from audit_log where action = 'EMI_PAID' and subject = %(ref)s", ref=reference)["n"]


def test_accepting_an_offer_saves_a_correct_schedule(api_login, db):
    dev = api_login(users.DEV)
    accepted = expect_ok(dev.accept(dev.first_application()["id"]), 201)
    assert db.row("select status from applications where id = %(id)s", id=accepted["id"])["status"] == "ACCEPTED"

    saved = saved_loan(db, accepted["loan_id"])
    loan, emis = saved["loan"], saved["emis"]
    assert (loan["status"], loan["principal"], loan["months"]) == ("ACTIVE", 300_000, 36)
    assert [e["number"] for e in emis] == list(range(1, 37))
    assert {e["status"] for e in emis} == {"DUE"}

    # The EMIs pay back exactly what was lent, to the rupee.
    assert sum(e["principal"] for e in emis) == 300_000
    left = 300_000
    for e in emis:
        assert e["emi"] == e["interest"] + e["principal"], f"EMI {e['number']}"
        left -= e["principal"]
        assert e["balance"] == left, f"EMI {e['number']}"
    assert left == 0


def test_every_emi_is_due_on_the_same_day_of_the_month(api_login, db):
    # A loan that starts on the 31st has to cope with every shorter month.
    test_tools.move_clock_to_day(31)
    farah = api_login(users.FARAH)
    application_id = farah.first_application()["id"]
    expect_ok(api_login(users.OFFICER).decide(application_id, "APPROVE", "Steady income"))
    loan_id = expect_ok(farah.accept(application_id), 201)["loan_id"]
    assert db.row("select started_on from loans where id = %(id)s", id=loan_id)["started_on"].day == 31
    # PostgreSQL counts the months here. In a short month, the EMI is due on its last day.
    wrong = db.rows("""select i.number, i.due_on from instalments i join loans l on l.id = i.loan_id
                       where l.id = %(id)s and i.due_on <> (l.started_on + make_interval(months => i.number))::date""", id=loan_id)
    assert wrong == []


def test_paid_emi_is_saved_once_and_only_that_emi_changes(meera, db):
    loan, key = meera.first_loan(), new_key()
    before = saved_loan(db, loan["id"])["emis"]
    paid_before = times_paid_in_history(db, loan["reference"])
    expect_ok(meera.pay(loan["id"], key))

    assert payments_with(db, key) == [{"status": "SUCCESS", "kind": "EMI", "amount": loan["next"]["to_pay"], "instalment_number": 3}]
    after = saved_loan(db, loan["id"])["emis"]
    assert [e["number"] for e, old in zip(after, before, strict=True) if e != old] == [3]
    assert after[2]["status"] == "PAID"
    assert after[2]["paid_on"] is not None
    assert times_paid_in_history(db, loan["reference"]) == paid_before + 1


def test_same_payment_sent_twice_is_saved_once(meera, db):
    loan, key = meera.first_loan(), new_key()
    meera.pay(loan["id"], key)
    meera.pay(loan["id"], key)
    assert len(payments_with(db, key)) == 1


def test_declined_payment_is_recorded_but_changes_no_emi(meera, db):
    loan, key = meera.first_loan(), new_key()
    before, paid_before = saved_loan(db, loan["id"]), times_paid_in_history(db, loan["reference"])
    assert meera.pay(loan["id"], key, simulate="DECLINED").status == 402

    assert [p["status"] for p in payments_with(db, key)] == ["FAILED"]
    assert saved_loan(db, loan["id"]) == before
    assert times_paid_in_history(db, loan["reference"]) == paid_before
