"""Pytest configuration, Playwright fixtures, logging, and failure reporting hooks."""

import base64
from datetime import datetime
import logging
from pathlib import Path
import re
from typing import Generator

from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright
import pytest

from config.settings import normalize_base_url, settings

REPORTS_DIR = Path("reports")
SCREENSHOT_DIR = REPORTS_DIR / "screenshots"

logger = logging.getLogger("saucedemo.conftest")


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register custom command-line options for test execution."""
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
        "--slow-mo",
        action="store",
        type=int,
        default=None,
        help="Slow down Playwright browser actions in milliseconds (e.g. 0, 500, 1000).",
    )


def pytest_configure(config: pytest.Config) -> None:
    """Ensure report directories exist before test execution begins."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)


def pytest_html_report_title(report) -> None:
    """Customize the generated pytest-html report title."""
    report.title = "SauceDemo Playwright Automation Report"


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
def browser(
    playwright_instance: Playwright,
    request: pytest.FixtureRequest,
) -> Generator[Browser, None, None]:
    """Launch a session-scoped Chromium browser instance."""
    headed = bool(request.config.getoption("--headed"))
    headless = False if headed else settings.headless
    cli_slow_mo = request.config.getoption("--slow-mo")
    slow_mo = settings.slow_mo if cli_slow_mo is None else int(cli_slow_mo)
    if slow_mo < 0:
        raise pytest.UsageError(
            f"Invalid --slow-mo value {slow_mo}. Expected a non-negative integer in milliseconds."
        )
    logger.info("Launching Chromium browser (headless=%s, slow_mo=%dms)", headless, slow_mo)
    browser_instance = playwright_instance.chromium.launch(
        headless=headless,
        slow_mo=slow_mo,
    )
    try:
        yield browser_instance
    finally:
        logger.info("Closing Chromium browser")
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
        logger.warning(
            "Test '%s' failed without a 'page' fixture; skipping screenshot capture.",
            item.nodeid,
        )
        return

    try:
        SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = _sanitize_filename(item.nodeid)
        screenshot_path = SCREENSHOT_DIR / f"{safe_name}_{timestamp}.png"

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
