# Digital Lending automation

UI tests for the [Digital Lending](https://github.com/Dipesh111/Digital-Lending) practice app, with Python, Pytest, Playwright and Allure.

**Every test deletes the app's data and loads the sample data again.** The tests refuse to run against anything but localhost.

## Set up, once

You need:

- Python 3.10 or newer
- The [Digital Lending](https://github.com/Dipesh111/Digital-Lending) app, set up as its README says, in a folder called `Digital-Lending` next to this one
- Node.js 22.18 or newer, only to open the Allure report

In PowerShell:

```powershell
git clone https://github.com/Dipesh111/digital-lending-automation.git
cd digital-lending-automation
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m playwright install chromium
```

## Run

Start the app first: run `docker compose up -d` in the Digital-Lending project. Then, in this project:

```powershell
.\.venv\Scripts\python -m pytest -v
```

| Add | What it does |
|---|---|
| `--slowmo 500` | Slows the browser down, so you can follow it |
| `--headless` | Hides the browser, which is faster |
| `-m smoke` | Only the four sign-in checks, one for each role |
| `-m journey` | Only the complete loan |
| `-k officer` | Only tests with "officer" in the name |
| `--bug ID` | Switches a practice bug on for the run. The IDs are on the app's Test tools page |

The browser is visible on your computer. On a CI server, where `CI=true` is set, it is hidden.

## What is tested

| File | Checks | Tests |
|---|---|---|
| `test_login.py` | Each role signs in to its own page. A wrong password is refused | 5 |
| `test_apply.py` | Amounts at and just outside the ₹50,000 and ₹10,00,000 limits. All three documents are needed | 5 |
| `test_staff_decisions.py` | The officer's ₹5,00,000 limit, handing over to a manager, and the reason needed for a low score | 3 |
| `test_repayments.py` | A paid EMI is counted. A declined payment changes nothing | 2 |
| `test_loan_journey.py` | Apply, get a score, approve, accept and pay the first EMI | 1 |

## Allure report

Every run saves its results in `allure-results` and replaces those of the run before. To turn them into a report, you need Node.js 22.18 or newer:

```powershell
npx -y allure awesome allure-results --single-file --group-by feature -o allure-report
start allure-report\index.html
```

Tests are grouped by feature, and a failed test has a screenshot of every open page.

## On GitHub

`.github/workflows/tests.yml` runs every test after each push to `main` and on pull requests. It starts the newest version of the Digital Lending app with random passwords made for that one run, so there are no secrets to set up.

To see the result, open the **Actions** tab and choose a run. Its Allure report is under **Artifacts**: download it, unzip it and open `index.html`. To start a run yourself, choose **UI tests**, then **Run workflow**.

## Passwords and keys

None are in this repository. The tests read `SEED_PASSWORD` and `TEST_KEY` from environment variables, from an optional `.env` here, or from `../Digital-Lending/.env`, in that order. `.env.example` shows the other settings.

### See them, to sign in by hand

In PowerShell, in this project:

```powershell
notepad ..\Digital-Lending\.env
```

Every sample account has the same password: the value after `SEED_PASSWORD=`. The emails are in `utils/users.py`, for example `kavya@example.com` and `officer@example.com`. `TEST_KEY` opens http://localhost:4000/test-tools.

Never copy these values into the code, `.env.example` or this file.

Don't run with `--tracing` and share the result: a trace records the password that is typed in.

## What is where

| Folder or file | Holds |
|---|---|
| `tests` | The tests: login, applying, staff decisions, repayments and the full journey |
| `pages` | One class for each screen, so a changed button is fixed in one place |
| `utils` | Settings, sample accounts, sample files and the data reset |
| `.github/workflows` | Runs the tests on GitHub |
| `conftest.py` | What every test shares: fresh data, signing in, headed mode and screenshots |

## Add a test

1. Find the element's `data-testid` in the browser's developer tools (F12).
2. Add it to the class for that screen in `pages`.
3. Write the test in `tests`. `login(users.KAVYA)` gives you a page where Kavya is already signed in.

## If something goes wrong

| Message | What to do |
|---|---|
| `The app does not answer` | Start the app, and wait until http://localhost:4000 opens |
| `SEED_PASSWORD was not found` | Run `setup.cmd` in the Digital-Lending project. If that project is in another place, set `APP_ENV_FILE` as `.env.example` shows |
| `Could not sign in as ...` or `BAD_TEST_KEY` | The app is using older values than its `.env`. Run `docker compose up -d` in the Digital-Lending project |
| `Executable doesn't exist` | Run `.\.venv\Scripts\python -m playwright install chromium` |
| The loan journey stops at `Checking credit score` | The app's background worker is not running. In the Digital-Lending project, look at `docker compose logs worker --tail 20` |
