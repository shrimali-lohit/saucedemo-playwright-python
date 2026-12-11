# SauceDemo Playwright Python Automation Framework

A clean, portfolio-grade UI test automation framework built with **Python**, **Playwright**, **Pytest**, **Page Object Model (POM)**, and **pytest-html** for [SauceDemo](https://www.saucedemo.com/).

## Project Structure

```text
saucedemo-playwright-python/
├── .gitignore
├── .env.example
├── README.md
├── requirements.txt
├── pytest.ini
├── conftest.py
├── config/
│   ├── __init__.py
│   └── settings.py
├── data/
│   ├── checkout_data.json
│   └── login_data.json
├── pages/
│   ├── __init__.py
│   ├── base_page.py
│   ├── cart_page.py
│   ├── checkout_page.py
│   ├── inventory_page.py
│   └── login_page.py
├── utils/
│   ├── __init__.py
│   └── test_data_loader.py
├── tests/
│   ├── __init__.py
│   ├── test_cart.py
│   ├── test_checkout.py
│   ├── test_checkout_data_driven.py
│   ├── test_e2e_scenarios.py
│   ├── test_inventory.py
│   ├── test_login.py
│   ├── test_login_data_driven.py
│   └── test_negative_edge_cases.py
└── reports/                  # Generated HTML reports & failure screenshots
    └── screenshots/
```

## Features

- **Page Object Model (POM):** Separates page locators and interactions (`pages/`) from test assertions (`tests/`).
- **Reliable Locators:** Prioritizes `data-test` attributes and Playwright auto-waiting with `expect(...)` assertions.
- **Test Isolation:** Uses a fresh browser context and page per test so cookies and session state never leak across tests.
- **Centralized Configuration:** Environment-overridable base URL, headless/headed mode, timeouts, and demo credentials in `config/settings.py`.
- **HTML Reporting & Failure Screenshots:** Generates a self-contained HTML report (`reports/report.html`) and automatically captures/embeds screenshots on test failures.

## Implemented Test Scenarios (Phase 2 — Login)

| Test ID | Scenario |
| --- | --- |
| `TC_LOGIN_001` | Verify login with valid credentials (`standard_user` / `secret_sauce`) |
| `TC_LOGIN_002` | Verify login with invalid username |
| `TC_LOGIN_003` | Verify login with invalid password |
| `TC_LOGIN_004` | Verify login with `locked_out_user` |
| `TC_LOGIN_005` | Verify login with empty username |
| `TC_LOGIN_006` | Verify login with empty password |
| `TC_LOGIN_007` | Verify password input is masked (`type="password"`) |
| `TC_LOGIN_008` | Verify successful login redirects to `/inventory.html` |

## Implemented Test Scenarios (Phase 3 — Inventory / Products)

| Test ID | Scenario |
| --- | --- |
| `TC_INV_001` | Verify successful navigation to Products page |
| `TC_INV_002` | Verify exactly 6 products are displayed |
| `TC_INV_003` | Verify all product names and prices are displayed |
| `TC_INV_004` | Verify all product images are visible |
| `TC_INV_005` | Verify sorting by Name A to Z (`az`) |
| `TC_INV_006` | Verify sorting by Name Z to A (`za`) |
| `TC_INV_007` | Verify sorting by Price low to high (`lohi`) |
| `TC_INV_008` | Verify sorting by Price high to low (`hilo`) |

## Implemented Test Scenarios (Phase 4 — Shopping Cart)

| Test ID | Scenario |
| --- | --- |
| `TC_CART_001` | Add one product to cart |
| `TC_CART_002` | Add multiple products to cart |
| `TC_CART_003` | Verify cart badge count |
| `TC_CART_004` | Open cart page |
| `TC_CART_005` | Verify product details in cart |
| `TC_CART_006` | Remove a product from cart |
| `TC_CART_007` | Verify empty cart |
| `TC_CART_008` | Verify Continue Shopping navigation |

## Implemented Test Scenarios (Phase 5 — Checkout)

| Test ID | Scenario |
| --- | --- |
| `TC_CHECKOUT_001` | Navigate to Checkout Information |
| `TC_CHECKOUT_002` | Continue Checkout With Valid Information |
| `TC_CHECKOUT_003` | First Name Required Validation |
| `TC_CHECKOUT_004` | Last Name Required Validation |
| `TC_CHECKOUT_005` | Postal Code Required Validation |
| `TC_CHECKOUT_006` | Verify Checkout Overview |
| `TC_CHECKOUT_007` | Verify Price Calculation |
| `TC_CHECKOUT_008` | Complete Order Successfully |

## Implemented Test Scenarios (Phase 6 — End-to-End Business Scenarios)

| Test ID | Scenario |
| --- | --- |
| `TC_E2E_001` | Complete Purchase With One Product |
| `TC_E2E_002` | Complete Purchase With Multiple Products |
| `TC_E2E_003` | Purchase Using Different Customer Information |
| `TC_E2E_004` | Verify Cart Persistence During Navigation |
| `TC_E2E_005` | Remove One Product Before Checkout |
| `TC_E2E_006` | Verify Sorting and Purchase Flow |
| `TC_E2E_007` | Verify Locked-Out User Cannot Purchase |
| `TC_E2E_008` | Verify Invalid Checkout Prevents Order Completion |

## Implemented Test Scenarios (Phase 7 — Negative & Edge Case Testing)

| Test ID | Scenario |
| --- | --- |
| `TC_NEG_001` | Login With Non-Existent Username |
| `TC_NEG_002` | Login With Whitespace Around Username |
| `TC_NEG_003` | Add and Immediately Remove the Same Product |
| `TC_NEG_004` | Remove All Products From Cart |
| `TC_NEG_005` | Remove One Product From Multiple Cart Items |
| `TC_NEG_006` | Checkout Validation and Recovery |
| `TC_NEG_007` | Checkout With Special Characters in Customer Information |
| `TC_NEG_008` | Cancel Checkout and Return to Cart |

## Data-Driven Testing Architecture (Phase 8.1)

The framework separates external test inputs from test logic using JSON datasets, a shared loader utility, and Pytest parameterization:

1. **JSON Datasets (`data/`):**
   - `data/login_data.json`: Stores login scenarios with `test_case_id`, `description`, `username`, `password`, `expected_outcome` (`"success"` or `"failure"`), and `expected_error`.
   - `data/checkout_data.json`: Stores checkout information scenarios with `test_case_id`, `description`, `first_name`, `last_name`, `postal_code`, `expected_outcome`, and `expected_error`.
2. **Reusable Loader (`utils/test_data_loader.py`):**
   - Resolves `data/` paths via `pathlib.Path` relative to the project root (no hardcoded absolute paths).
   - Validates file existence (`FileNotFoundError`), JSON syntax (`ValueError` with line/column details), and required scenario keys (`load_test_cases`).
3. **Pytest Parameterization (`@pytest.mark.parametrize`):**
   - `tests/test_login_data_driven.py` and `tests/test_checkout_data_driven.py` load JSON scenarios at collection time and generate readable test IDs (`<test_case_id>-<description>`) so console output and `reports/report.html` identify every scenario individually.
   - Each parameterized case runs in its own isolated function-scoped browser context and page.

### Sample JSON Structure (`data/login_data.json`)

```json
[
  {
    "test_case_id": "DDT_LOGIN_001",
    "description": "Valid username and password",
    "username": "standard_user",
    "password": "secret_sauce",
    "expected_outcome": "success",
    "expected_error": null
  }
]
```

## Setup (VS Code Terminal — PowerShell)

1. **Create and activate a virtual environment:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. **Install dependencies:**

```powershell
pip install -r requirements.txt
```

3. **Install Playwright browsers (`chromium`, `firefox`, `webkit`):**

```powershell
python -m playwright install chromium
python -m playwright install firefox
python -m playwright install webkit
```

## Cross-Browser Testing (Phase 8.2)

The framework supports **Chromium** (default), **Firefox**, and **WebKit** through `config/settings.py` (`BROWSER` env var) and the `--browser` Pytest CLI option in `conftest.py`.

### Browser Selection Configuration

- **CLI option (takes precedence):** `--browser=chromium`, `--browser=firefox`, or `--browser=webkit`
- **Environment variable fallback:** `BROWSER=chromium|firefox|webkit` (defaults to `chromium`)
- **Validation:** Unsupported browser names fail immediately with a `pytest.UsageError` listing the supported browsers (`chromium, firefox, webkit`).

### Cross-Browser Execution Examples

```powershell
# Default execution (uses Chromium)
pytest -v

# Explicit Chromium
pytest --browser=chromium -v

# Firefox
pytest --browser=firefox -v

# WebKit
pytest --browser=webkit -v

# Data-driven suites on Firefox / WebKit
pytest tests/test_login_data_driven.py --browser=firefox -v
pytest tests/test_checkout_data_driven.py --browser=webkit -v

# Combined with headed mode and slow motion
pytest tests/test_login.py -k "TC_LOGIN_001" --browser=firefox --headed --slow-mo=500 -v
```

### Browser-Specific Troubleshooting

- **`Executable doesn't exist` / failed browser launch:** Run `python -m playwright install <browser>` (e.g., `python -m playwright install firefox` or `python -m playwright install webkit`) inside your active virtual environment.
- **Unsupported browser error:** Only `chromium`, `firefox`, and `webkit` are supported; check spelling or `BROWSER` env var overrides.
- **WebKit / Firefox rendering differences on Windows:** Use `--headed --slow-mo=500` on a single test to inspect browser rendering visually; failure screenshots in `reports/screenshots/` capture the exact failing state per browser run.

## Parallel Test Execution (Phase 8.3)

The framework supports parallel execution via `pytest-xdist` (`-n <workers>`):

- **Worker Isolation:** Each worker process launches its own Playwright browser instance, while every test uses an isolated function-scoped `BrowserContext` and `Page`.
- **Read-Only Data:** JSON datasets (`data/*.json`) and frozen `Settings` / `TestCredentials` remain strictly read-only with no shared mutable state across tests.
- **Collision-Free Failure Screenshots:** Screenshot filenames include browser, xdist worker ID (`gw0`, `gw1`, `main`), sanitized node ID, microsecond timestamp, and a short UUID suffix.
- **Per-Browser HTML Reports:** By default, reports are generated per browser (`reports/report_chromium.html`, `reports/report_firefox.html`, `reports/report_webkit.html`) by the xdist controller process.

### Parallel Execution Examples

```powershell
# 2 workers on Chromium
pytest -n 2 --browser=chromium -v

# 4 workers on Firefox
pytest -n 4 --browser=firefox -v

# 2 workers on WebKit
pytest -n 2 --browser=webkit -v

# Auto-detect CPU worker count
pytest -n auto --browser=chromium -v
```

## Running Tests

Run the full suite (headless Chromium + HTML report):

```powershell
pytest
```

Run in headed mode (watch the browser):

```powershell
pytest --headed
```

Run with slow-motion execution (e.g., `0` normal, `500` slow, `1000` very slow):

```powershell
# Normal execution (default: 0 ms)
pytest --headed --slow-mo=0

# Slow execution (500 ms delay between Playwright actions)
pytest --headed --slow-mo=500

# Very slow execution (1000 ms delay between Playwright actions)
pytest --headed --slow-mo=1000
```

Or configure `SLOW_MO` via environment variable:

```powershell
$env:SLOW_MO="500"
pytest --headed
```

Run only login-marked tests:

```powershell
pytest -m login
```

Run only data-driven tests (login + checkout):

```powershell
pytest -m data_driven
pytest tests/test_login_data_driven.py tests/test_checkout_data_driven.py -v
```

Run the full regression suite (all 61 tests):

```powershell
pytest -v
```

Run a specific test case:

```powershell
pytest tests/test_login.py -k "TC_LOGIN_001"
```

Override the target URL via CLI or environment variable:

```powershell
pytest --base-url="https://www.saucedemo.com/"
```

```powershell
$env:SAUCEDEMO_BASE_URL="https://www.saucedemo.com/"
pytest
```

## Viewing Reports & Failure Screenshots

- **HTML Execution Reports (Per Browser):**
  - Chromium: `reports/report_chromium.html`
  - Firefox: `reports/report_firefox.html`
  - WebKit: `reports/report_webkit.html`
  - *(Override anytime with `--html=reports/custom_report.html`.)*
- **Failure Screenshots:** `reports/screenshots/` (worker-safe unique PNG filenames captured automatically on failure and embedded in the consolidated HTML report)
