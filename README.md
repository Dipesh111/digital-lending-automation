# Digital Lending automation

UI, API and database tests for the [Digital Lending](https://github.com/Dipesh111/Digital-Lending) practice app, with Python, Pytest, Playwright and Allure. This project holds only tests: the app has its own project.

**Every test deletes the app's data and loads the sample data again.** The tests refuse to run against anything but localhost.

## All commands

Run these in PowerShell, in this project's folder, after the set-up below.

**Start and stop the app**

```powershell
docker compose --project-directory ..\Digital-Lending up -d      # start
docker compose --project-directory ..\Digital-Lending ps         # is it running?
docker compose --project-directory ..\Digital-Lending stop       # stop, and keep the data
```

**Run the tests**

```powershell
.\.venv\Scripts\python -m pytest -v                  # all 67 tests
.\.venv\Scripts\python -m pytest -v --headless       # all, without showing the browser
.\.venv\Scripts\python -m pytest -v -m ui            # only UI
.\.venv\Scripts\python -m pytest -v -m api           # only API
.\.venv\Scripts\python -m pytest -v -m db            # only database
.\.venv\Scripts\python -m pytest -v -m smoke         # only the four sign-in checks
.\.venv\Scripts\python -m pytest -v -m journey       # only the complete loan
.\.venv\Scripts\python -m pytest -v --lf             # only the tests that failed last time
```

**Run one file or one test**

```powershell
.\.venv\Scripts\python -m pytest -v tests/api/test_api_payments.py
.\.venv\Scripts\python -m pytest -v tests/api/test_api_payments.py::test_payment_is_for_the_next_emi
```

**See the Allure report of the last run**

```powershell
npx -y allure@3 awesome allure-results --single-file --group-by feature -o allure-report
start allure-report\index.html
```

**Update after pulling a newer version**

```powershell
git pull
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m playwright install chromium
```

**Send your changes to GitHub**, which also runs the tests there

```powershell
git add -A
git commit -m "Say what you changed"
git push
```

## Set up, once

You need:

- Python 3.10 or newer
- The [Digital Lending](https://github.com/Dipesh111/Digital-Lending) app, set up as its README says. The commands here expect it in a folder called `Digital-Lending` next to this one
- Node.js 22.18 or newer, only to open the Allure report

In PowerShell:

```powershell
git clone https://github.com/Dipesh111/digital-lending-automation.git
cd digital-lending-automation
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m playwright install chromium
Copy-Item .env.example .env
notepad .env
notepad ..\Digital-Lending\.env
```

The last two commands open this project's settings and the app's. Copy the values of `DB_PASSWORD`, `SEED_PASSWORD` and `TEST_KEY` from the app's file into this project's `.env`, and save it. The other settings are already right.

## Run

Start the app first, then run the tests with the commands above. You can add these to any of them:

| Add | What it does |
|---|---|
| `--slowmo 500` | Slows the browser down, so you can follow it |
| `--headless` | Hides the browser, which is faster |
| `-m ui`, `-m api` or `-m db` | Only the tests of that kind. API and DB tests open no browser |
| `-m smoke` | Only the four sign-in checks, one for each role |
| `-m journey` | Only the complete loan |
| `-k officer` | Only tests with "officer" in the name |
| `--bug ID` | Switches a practice bug on for the run. The IDs are on the app's Test tools page |

The browser is visible on your computer. On a CI server, where `CI=true` is set, it is hidden.

## What is tested

67 tests: 16 UI, 41 API and 10 database.

### UI, in `tests/ui`: 16 tests

| File | Checks | Tests |
|---|---|---|
| `test_login.py` | Each role signs in to its own page. A wrong password is refused | 5 |
| `test_apply.py` | Amounts at and just outside the ₹50,000 and ₹10,00,000 limits. All three documents are needed | 5 |
| `test_staff_decisions.py` | The officer's ₹5,00,000 limit, handing over to a manager, and the reason needed for a low score | 3 |
| `test_repayments.py` | A paid EMI is counted. A declined payment changes nothing | 2 |
| `test_loan_journey.py` | Apply, get a score, approve, accept and pay the first EMI | 1 |

### API, in `tests/api`: 41 tests

These call the app's API directly, to check that its rules hold even without the screens.

| File | Checks | Tests |
|---|---|---|
| `test_api_accounts.py` | Sign-in, the lock after 5 wrong passwords, and what each role and customer must not see | 18 |
| `test_api_applications.py` | Limits, wrong values, documents, the lending rules, and only one open application | 13 |
| `test_api_decisions.py` | The officer's limit, handing over, and the reason needed for a low score | 6 |
| `test_api_payments.py` | Paying the next EMI, the same payment sent twice, declined payments | 4 |

### Database, in `tests/db`: 10 tests

These act through the API and then read what was saved in PostgreSQL. The connection is read-only.

| File | Checks | Tests |
|---|---|---|
| `test_db_accounts.py` | Passwords are saved only as hashes | 1 |
| `test_db_applications.py` | Details, documents, who decided, and the history. A refused request saves nothing | 4 |
| `test_db_loans.py` | The EMI schedule adds up to the rupee, due dates, and what a payment changes | 5 |

## Allure report

Every run saves its results in `allure-results` and replaces those of the run before. To turn them into a report, you need Node.js 22.18 or newer:

```powershell
npx -y allure@3 awesome allure-results --single-file --group-by feature -o allure-report
start allure-report\index.html
```

UI, API and database tests are all in the one report, grouped by feature, for example "Login", "API: repayments" and "DB: loans and payments". It shows how long each test took and the error of each failed one. A failed UI test also has a screenshot of every open page. API and database tests have no screenshots, because they open no browser.

## On GitHub

`.github/workflows/tests.yml` runs every test after each push to `main` and on pull requests. Each run:

1. Downloads this project and the newest version of the Digital Lending app, next to each other.
2. Runs the app's `setup.sh`, which writes random passwords to `Digital-Lending/.env`.
3. Makes a `.env` for the tests from `.env.example` and those passwords, as you do on your computer.
4. Starts the app.
5. Runs all the tests and makes the Allure report, even if a test failed.

The machine and its passwords are deleted afterwards, so **there are no GitHub secrets to set up**. Any that are in the repository's settings are not used.

To see the result, open the **Actions** tab and choose a run. Its Allure report is under **Artifacts**, as **allure-report**, for 14 days: download it, unzip it and open `index.html`. To start a run yourself, choose **Tests**, then **Run workflow**.

## Settings and passwords

Every setting of the tests is in one file, `.env` in this project. `utils/config.py` reads it. Git ignores the file, so it never reaches GitHub. `.env.example` lists the settings without the private values.

| Setting | What it is |
|---|---|
| `BASE_URL` | Address of the app. The API is at the same address, under `/api/v1` |
| `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` | Where the app's database is |
| `DB_PASSWORD` | Private. Opens the database |
| `SEED_PASSWORD` | Private. Signs in as any sample account |
| `TEST_KEY` | Private. Resets the data and switches practice bugs on |

The app makes the three private values, and this project keeps a copy. **If the app's values change, copy them again.** An environment variable with the same name wins over the file.

### See them, to sign in by hand

In PowerShell, in this project:

```powershell
notepad .env
```

Every sample account has the same password: the value after `SEED_PASSWORD=`. The emails are in `utils/users.py`, for example `kavya@example.com` and `officer@example.com`. `TEST_KEY` opens http://localhost:4000/test-tools.

Never copy these values into the code, `.env.example` or this file.

Don't run with `--tracing` and share the result: a trace records the password that is typed in.

## What is where

| Folder or file | Holds |
|---|---|
| `tests` | The tests, in one folder for each kind: `ui`, `api` and `db` |
| `pages` | One class for each screen, so a changed button is fixed in one place |
| `utils` | Settings, sample accounts, sample files, the data reset, the API calls (`api.py`) and the database connection (`db.py`) |
| `.github/workflows` | Runs the tests on GitHub |
| `conftest.py` | What every test shares: fresh data, signing in, the database connection, headed mode and screenshots |

## Add a test

### UI

1. Find the element's `data-testid` in the browser's developer tools (F12).
2. Add it to the class for that screen in `pages`.
3. Write the test in `tests/ui`. `login(users.KAVYA)` gives you a page where Kavya is already signed in.

### API and database

1. Look up the call at http://localhost:4000/docs. If `utils/api.py` has no method for it, add one or use `call`.
2. Write the test in `tests/api`. `api_login(users.KAVYA)` gives you the API with Kavya signed in, and `visitor` gives you the API without signing in.
3. To check what was saved, write the test in `tests/db` and add the `db` fixture: `db.row("select status from loans where id = %(id)s", id=loan_id)`.

## If something goes wrong

| Message | What to do |
|---|---|
| `The app does not answer` | Start the app, and wait until http://localhost:4000 opens |
| `No module named 'psycopg'` | Run `.\.venv\Scripts\python -m pip install -r requirements.txt` |
| `... is missing. Add it to the .env file` | Open `.env` in this project and add that setting. `.env.example` lists them all |
| `Could not sign in as ...` or `BAD_TEST_KEY` | `SEED_PASSWORD` or `TEST_KEY` in `.env` is not the app's. Copy it again from the app's `.env`. If they are the same, run `docker compose up -d` in the Digital-Lending project |
| `Could not open the database` | Run `docker compose up -d` in the Digital-Lending project. Port 5433 must be free for it. If a password is refused, `DB_PASSWORD` in `.env` is not the app's |
| `Executable doesn't exist` | Run `.\.venv\Scripts\python -m playwright install chromium` |
| The loan journey stops at `Checking credit score` | The app's background worker is not running. In the Digital-Lending project, look at `docker compose logs worker --tail 20` |
