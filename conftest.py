"""Pytest configuration, Playwright fixtures, logging, and failure reporting hooks."""

import base64
from datetime import datetime
import logging
import os
from pathlib import Path
import re
from typing import Generator
import uuid

from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright
import pytest

from api.api_client import APIClient
from config.settings import normalize_base_url, settings, validate_browser_name

REPORTS_DIR = Path("reports")
SCREENSHOT_DIR = REPORTS_DIR / "screenshots"

logger = logging.getLogger("saucedemo.conftest")


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register custom command-line options for test execution."""
    parser.addoption(
        "--browser",
        action="store",
        default=settings.browser_name,
        help="Target Playwright browser: chromium (default), firefox, or webkit.",
    )
    parser.addoption(
        "--headed",
        action="store_true",
        default=False,
        help="Run browser in headed (non-headless) mode.",
    )
    parser.addoption(
        "--base-url",
        action="store",
        default=settings.base_url,
        help="Override the application base URL (e.g. https://www.saucedemo.com/).",
    )
    parser.addoption(
        "--api-base-url",
        action="store",
        default=settings.api_base_url,
        help="Override the API client base URL (defaults to API_BASE_URL / SAUCEDEMO_BASE_URL).",
    )
    parser.addoption(
        "--slow-mo",
        action="store",
        type=int,
        default=None,
        help="Slow down Playwright browser actions in milliseconds (e.g. 0, 500, 1000).",
    )


def _is_api_only_invocation(config: pytest.Config) -> bool:
    """Return True when pytest is invoked specifically for API-only tests."""
    mark_expr = str(config.getoption("-m") or "").strip()
    if mark_expr == "api":
        return True
    cli_args = [str(arg).replace("\\", "/") for arg in (config.args or [])]
    return bool(cli_args) and all("test_api" in arg for arg in cli_args)


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config: pytest.Config) -> None:
    """Validate browser option, prepare report dirs, and route HTML reports."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

    raw_browser = str(config.getoption("--browser"))
    try:
        selected_browser = validate_browser_name(raw_browser)
    except ValueError as exc:
        raise pytest.UsageError(str(exc)) from exc

    if not config.getoption("htmlpath"):
        if _is_api_only_invocation(config):
            config.option.htmlpath = str(REPORTS_DIR / "report_api.html")
        else:
            config.option.htmlpath = str(REPORTS_DIR / f"report_{selected_browser}.html")


def pytest_html_report_title(report) -> None:
    """Customize the generated pytest-html report title."""
    report.title = "SauceDemo Playwright Automation Report"


@pytest.fixture(scope="session")
def api_base_url(request: pytest.FixtureRequest) -> str:
    """Return and validate the normalized API base URL."""
    raw_url = str(request.config.getoption("--api-base-url"))
    try:
        normalized = normalize_base_url(raw_url)
    except ValueError as exc:
        raise pytest.UsageError(str(exc)) from exc
    logger.info("Using API base URL: %s", normalized)
    return normalized


@pytest.fixture(scope="function")
def api_client(api_base_url: str) -> Generator[APIClient, None, None]:
    """Provide an isolated function-scoped APIClient (fresh requests.Session per test)."""
    client = APIClient(
        base_url=api_base_url,
        timeout=settings.api_timeout_seconds,
    )
    try:
        yield client
    finally:
        client.close()


@pytest.fixture(scope="session")
def base_url(request: pytest.FixtureRequest) -> str:
    """Return and validate the normalized application base URL."""
    raw_url = str(request.config.getoption("--base-url"))
    try:
        normalized = normalize_base_url(raw_url)
    except ValueError as exc:
        raise pytest.UsageError(str(exc)) from exc
    logger.info("Using base URL: %s", normalized)
    return normalized


@pytest.fixture(scope="session")
def playwright_instance() -> Generator[Playwright, None, None]:
    """Start and tear down a session-scoped Playwright instance."""
    with sync_playwright() as playwright:
        yield playwright


@pytest.fixture(scope="session")
def browser_name(request: pytest.FixtureRequest) -> str:
    """Return and validate the selected Playwright browser name."""
    raw_browser = str(request.config.getoption("--browser"))
    try:
        selected = validate_browser_name(raw_browser)
    except ValueError as exc:
        raise pytest.UsageError(str(exc)) from exc
    logger.info("Selected browser: %s", selected)
    return selected


@pytest.fixture(scope="session")
def browser(
    playwright_instance: Playwright,
    browser_name: str,
    request: pytest.FixtureRequest,
) -> Generator[Browser, None, None]:
    """Launch a session-scoped Playwright browser instance."""
    headed = bool(request.config.getoption("--headed"))
    headless = False if headed else settings.headless
    cli_slow_mo = request.config.getoption("--slow-mo")
    slow_mo = settings.slow_mo if cli_slow_mo is None else int(cli_slow_mo)
    if slow_mo < 0:
        raise pytest.UsageError(
            f"Invalid --slow-mo value {slow_mo}. Expected a non-negative integer in milliseconds."
        )

    browser_launcher = getattr(playwright_instance, browser_name)
    logger.info(
        "Launching %s browser (headless=%s, slow_mo=%dms)",
        browser_name,
        headless,
        slow_mo,
    )
    try:
        browser_instance = browser_launcher.launch(
            headless=headless,
            slow_mo=slow_mo,
        )
    except Exception as exc:
        logger.error(
            "Failed to launch %s browser. If not installed, run: python -m playwright install %s. Error: %s",
            browser_name,
            browser_name,
            exc,
        )
        raise

    try:
        yield browser_instance
    finally:
        logger.info("Closing %s browser", browser_name)
        browser_instance.close()


@pytest.fixture(scope="function")
def context(
    browser: Browser,
    base_url: str,
) -> Generator[BrowserContext, None, None]:
    """Provide an isolated browser context per test."""
    browser_context = browser.new_context(
        base_url=base_url,
        viewport={
            "width": settings.viewport_width,
            "height": settings.viewport_height,
        },
    )
    browser_context.set_default_timeout(settings.default_timeout_ms)
    try:
        yield browser_context
    finally:
        browser_context.close()


@pytest.fixture(scope="function")
def page(context: BrowserContext) -> Generator[Page, None, None]:
    """Provide a fresh Playwright page per test."""
    page_instance = context.new_page()
    try:
        yield page_instance
    finally:
        page_instance.close()


def _sanitize_filename(name: str) -> str:
    """Convert a pytest node ID into a filesystem-safe filename."""
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("_")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Capture a screenshot on test failure and attach it safely to pytest-html."""
    outcome = yield
    report = outcome.get_result()

    if report.when != "call" or not report.failed:
        return

    page_instance = item.funcargs.get("page")
    if page_instance is None:
        logger.debug(
            "Test '%s' failed without a 'page' fixture; skipping screenshot capture.",
            item.nodeid,
        )
        return

    try:
        SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
        selected_browser = validate_browser_name(
            str(item.funcargs.get("browser_name") or item.config.getoption("--browser"))
        )
        worker_id = os.getenv("PYTEST_XDIST_WORKER", "main")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        unique_id = uuid.uuid4().hex[:6]
        safe_name = _sanitize_filename(item.nodeid)[:80]
        screenshot_path = (
            SCREENSHOT_DIR
            / f"{selected_browser}_{worker_id}_{safe_name}_{timestamp}_{unique_id}.png"
        )

        screenshot_bytes = page_instance.screenshot(
            path=str(screenshot_path),
            full_page=True,
        )
        logger.info("Saved failure screenshot: %s", screenshot_path)

        pytest_html = item.config.pluginmanager.getplugin("html")
        if pytest_html is not None:
            extras = getattr(report, "extras", [])
            encoded = base64.b64encode(screenshot_bytes).decode("ascii")
            extras.append(pytest_html.extras.png(encoded, name="Failure Screenshot"))
            report.extras = extras
    except Exception as exc:
        # Never allow screenshot capture/attachment errors to break pytest reporting.
        logger.warning(
            "Failed to capture or attach failure screenshot for '%s': %s",
            item.nodeid,
            exc,
        )
