import hashlib
from datetime import date

import allure

from utils import users
from utils.api import expect_ok, expect_refused
from utils.sample_files import pdf

pytestmark = allure.feature("DB: applications")

APPLICATION = "select * from applications where id = %(id)s"
HISTORY = "select actor, action from audit_log where subject = %(reference)s order by id"


def test_application_is_saved_as_it_was_sent(api_login, db):
    kavya = api_login(users.KAVYA)
    sent = expect_ok(kavya.create_application(amount=200_000, months=24, monthly_income=60_000, existing_emis=1_500), 201)
    expect_ok(kavya.upload(sent["id"], "PAN"), 201)

    saved = db.row("select a.*, u.email from applications a join users u on u.id = a.user_id where a.id = %(id)s", id=sent["id"])
    assert (saved["email"], saved["status"]) == (users.KAVYA, "DRAFT")
    assert (saved["amount"], saved["months"], saved["emi"]) == (200_000, 24, 9_415)
    assert (saved["monthly_income"], saved["existing_emis"]) == (60_000, 1_500)
    assert saved["date_of_birth"] == date(1995, 6, 15)
    assert (saved["submitted_at"], saved["decided_at"]) == (None, None)

    document = db.row("select * from documents where application_id = %(id)s", id=sent["id"])
    content = pdf("PAN")["buffer"]
    assert (document["kind"], document["size"]) == ("PAN", len(content))
    assert document["sha256"] == hashlib.sha256(content).hexdigest()


def test_refused_application_is_not_saved(api_login, db):
    expect_refused(api_login(users.KAVYA).create_application(amount=49_999), 422, "VALIDATION_FAILED")
    saved = db.rows("select a.id from applications a join users u on u.id = a.user_id where u.email = %(email)s", email=users.KAVYA)
    assert saved == []


def test_approval_records_who_decided_and_when(api_login, db):
    application = api_login(users.ARJUN).first_application()
    expect_ok(api_login(users.OFFICER).decide(application["id"], "SEND_TO_MANAGER", "Above my limit"))
    expect_ok(api_login(users.MANAGER).decide(application["id"], "APPROVE", "High score"))

    saved = db.row("""select a.status, a.reason, a.decided_at, o.email officer, m.email manager from applications a
                      left join users o on o.id = a.officer_id left join users m on m.id = a.manager_id
                      where a.id = %(id)s""", id=application["id"])
    assert (saved["status"], saved["reason"]) == ("APPROVED", "High score")
    assert (saved["officer"], saved["manager"]) == (users.OFFICER, users.MANAGER)
    assert saved["decided_at"] is not None

    history = db.rows(HISTORY, reference=application["reference"])
    assert [(h["actor"], h["action"]) for h in history] == [
        (users.ARJUN, "SUBMITTED"), (users.OFFICER, "SENT_TO_MANAGER"), (users.MANAGER, "APPROVED")]


def test_refused_decision_changes_nothing(api_login, db):
    application = api_login(users.ARJUN).first_application()
    before = db.row(APPLICATION, id=application["id"]), db.rows(HISTORY, reference=application["reference"])
    expect_refused(api_login(users.OFFICER).decide(application["id"], "APPROVE"), 409, "ABOVE_LIMIT")
    after = db.row(APPLICATION, id=application["id"]), db.rows(HISTORY, reference=application["reference"])
    assert after == before
