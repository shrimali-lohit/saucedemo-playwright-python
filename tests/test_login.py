"""Login functionality test suite for SauceDemo (Phase 2)."""

from playwright.sync_api import Page, expect
import pytest

from config.settings import credentials
from pages.login_page import LoginPage

pytestmark = [pytest.mark.login, pytest.mark.regression]


@pytest.mark.smoke
def test_tc_login_001_valid_credentials(page: Page, base_url: str) -> None:
    """TC_LOGIN_001: Verify login succeeds with valid standard_user credentials."""
    login_page = LoginPage(page)
    login_page.open()

    login_page.login(credentials.standard_user, credentials.password)

    expect(login_page.error_message).to_be_hidden()
    expect(page).to_have_url(f"{base_url}inventory.html")
    expect(page.locator('[data-test="title"]')).to_have_text("Products")
    expect(page.locator('[data-test="inventory-container"]')).to_be_visible()


def test_tc_login_002_invalid_username(page: Page, base_url: str) -> None:
    """TC_LOGIN_002: Verify error message is shown when logging in with an invalid username."""
    login_page = LoginPage(page)
    login_page.open()

    login_page.login("invalid_user", credentials.password)

    expect(login_page.error_message).to_be_visible()
    expect(login_page.error_message).to_have_text(
        "Epic sadface: Username and password do not match any user in this service"
    )
    expect(page).to_have_url(base_url)


def test_tc_login_003_invalid_password(page: Page, base_url: str) -> None:
    """TC_LOGIN_003: Verify error message is shown when logging in with an invalid password."""
    login_page = LoginPage(page)
    login_page.open()

    login_page.login(credentials.standard_user, "wrong_password")

    expect(login_page.error_message).to_be_visible()
    expect(login_page.error_message).to_have_text(
        "Epic sadface: Username and password do not match any user in this service"
    )
    expect(page).to_have_url(base_url)


def test_tc_login_004_locked_out_user(page: Page, base_url: str) -> None:
    """TC_LOGIN_004: Verify locked_out_user cannot log in and receives the locked-out error."""
    login_page = LoginPage(page)
    login_page.open()

    login_page.login(credentials.locked_out_user, credentials.password)

    expect(login_page.error_message).to_be_visible()
    expect(login_page.error_message).to_have_text(
        "Epic sadface: Sorry, this user has been locked out."
    )
    expect(page).to_have_url(base_url)


def test_tc_login_005_empty_username(page: Page, base_url: str) -> None:
    """TC_LOGIN_005: Verify required username validation error when username is empty."""
    login_page = LoginPage(page)
    login_page.open()

    login_page.enter_password(credentials.password)
    login_page.click_login()

    expect(login_page.error_message).to_be_visible()
    expect(login_page.error_message).to_have_text("Epic sadface: Username is required")
    expect(page).to_have_url(base_url)


def test_tc_login_006_empty_password(page: Page, base_url: str) -> None:
    """TC_LOGIN_006: Verify required password validation error when password is empty."""
    login_page = LoginPage(page)
    login_page.open()

    login_page.enter_username(credentials.standard_user)
    login_page.click_login()

    expect(login_page.error_message).to_be_visible()
    expect(login_page.error_message).to_have_text("Epic sadface: Password is required")
    expect(page).to_have_url(base_url)


def test_tc_login_007_password_is_masked(page: Page) -> None:
    """TC_LOGIN_007: Verify the password input field masks entered characters."""
    login_page = LoginPage(page)
    login_page.open()

    login_page.enter_password(credentials.password)

    expect(login_page.password_input).to_have_attribute("type", "password")
    expect(login_page.password_input).to_have_value(credentials.password)


@pytest.mark.smoke
def test_tc_login_008_successful_login_redirects_to_inventory(
    page: Page, base_url: str
) -> None:
    """TC_LOGIN_008: Verify successful login redirects the user to the inventory page."""
    login_page = LoginPage(page)
    login_page.open()

    login_page.login(credentials.standard_user, credentials.password)

    expect(page).to_have_url(f"{base_url}inventory.html")
    expect(page).to_have_title("Swag Labs")
    expect(page.locator('[data-test="title"]')).to_have_text("Products")
    expect(page.locator('[data-test="inventory-list"]')).to_be_visible()
