# OTTSM Admin Login - Playwright Python Framework

## 1. Framework design

- Python + Playwright (synchronous API)
- Pytest test runner
- Page Object Model (POM)
- Centralized environment configuration
- Browser/page fixtures
- Failure screenshots
- pytest-html reporting

## 2. Project structure

```text
OTTSM_Playwright_Framework/
├── config/
│   └── settings.py
├── pages/
│   ├── base_page.py
│   └── login_page.py
├── tests/
│   └── test_login.py
├── utils/
│   └── captcha_helper.py
├── reports/
├── .env.example
├── .gitignore
├── conftest.py
├── pytest.ini
├── requirements.txt
└── README.md
```

## 3. Setup on Windows

Open this project folder in PyCharm or VS Code. In the terminal:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

Copy `.env.example` to `.env` and update the credentials locally:

```env
BASE_URL=https://ottsm2test.estpl.net:8995
ADMIN_USERNAME=Admin
ADMIN_PASSWORD=your_actual_password
HEADLESS=false
SLOW_MO=200
```

Do not commit `.env` to Git.

## 4. Run tests

Run all login tests:

```bash
pytest
```

Run only positive tests:

```bash
pytest -m positive
```

Run only negative tests:

```bash
pytest -m negative
```

Create an HTML report:

```bash
pytest --html=reports/login_report.html --self-contained-html
```

The browser is visible by default. For tests that require a valid CAPTCHA, the test pauses at the terminal and asks the tester to read the CAPTCHA shown in the browser and type it. Keep the browser open while entering the value.

## 5. Current login test coverage

1. Valid Admin login (positive; checks redirect to `/dashboard`)
2. Password visibility toggle (positive)
3. Invalid username (negative)
4. Invalid password (negative)
5. Incorrect CAPTCHA (negative)
6. Blank credentials do not open the dashboard (negative)

## 6. Important implementation note

The supplied HTML shows that the Login button calls `tokenAdd()`. The supplied excerpt does not include the implementation of that function. It also shows a `login()` function that posts username and password to `/admin_login_check`, but the relationship between `tokenAdd()` and `login()` is not visible in the excerpt.

Therefore, the first execution is an integration check. If submission does not happen or the expected message differs, inspect the JavaScript definition of `tokenAdd()` and the browser Network response, then update the page object/assertions based on the actual behavior.

The HTML excerpt does not establish exact validation messages for invalid password or CAPTCHA. The current tests intentionally avoid hardcoding an unverified message except for the invalid-user test, which should be confirmed against the live response.

## 7. CAPTCHA approach

This framework does not automate CAPTCHA recognition or bypass. For interactive testing, the tester enters the displayed CAPTCHA when prompted. For CI/unattended execution, ask the application team for a test-only CAPTCHA value or a controlled CAPTCHA-disable mechanism restricted to the test environment.
