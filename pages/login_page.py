"""Page Object for the SauceDemo Login page."""

import logging

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class LoginPage(BasePage):
    """Encapsulates locators and user interactions for the SauceDemo login page."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.username_input: Locator = page.locator('[data-test="username"]')
        self.password_input: Locator = page.locator('[data-test="password"]')
        self.login_button: Locator = page.locator('[data-test="login-button"]')
        self.error_message: Locator = page.locator('[data-test="error"]')
        self.error_dismiss_button: Locator = page.locator('[data-test="error-button"]')
        self.logo: Locator = page.locator(".login_logo")

    def open(self, path: str = "/") -> None:
        """Navigate to the SauceDemo login page."""
        super().open(path)

    def enter_username(self, username: str) -> None:
        """Fill the username input field."""
        logger.info("Entering username: %s", username if username else "<empty>")
        self.username_input.fill(username)

    def enter_password(self, password: str) -> None:
        """Fill the password input field."""
        logger.info("Entering password: %s", "***" if password else "<empty>")
        self.password_input.fill(password)

    def click_login(self) -> None:
        """Click the Login submit button."""
        logger.info("Clicking Login button")
        self.login_button.click()

    def login(self, username: str, password: str) -> None:
        """Submit the login form with the given credentials."""
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()
