import allure

from utils.config import SEED_PASSWORD

pytestmark = allure.feature("DB: accounts")


def test_passwords_are_saved_only_as_hashes(db):
    accounts = db.rows("select email, password_hash from users")
    assert accounts
    # Only emails are compared, so a failure never prints a password or a hash.
    not_hashed = [a["email"] for a in accounts if not a["password_hash"].startswith("$argon2id$")]
    readable = [a["email"] for a in accounts if SEED_PASSWORD.reveal() in a["password_hash"]]
    assert not_hashed == []
    assert readable == []
