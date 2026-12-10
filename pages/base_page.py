"""Base Page Object providing shared navigation and element parsing helpers."""

import logging

from playwright.sync_api import Locator, Page

logger = logging.getLogger(__name__)


class BasePage:
    """Base class inherited by all Page Objects."""

    def __init__(self, page: Page) -> None:
        self.page = page

    def open(self, path: str = "/") -> None:
        """Navigate to a path relative to the browser context base_url."""
        logger.info("Navigating to path: %s", path)
        self.page.goto(path)

    @staticmethod
    def slugify_product_name(product_name: str) -> str:
        """Convert a SauceDemo product title into its data-test button slug."""
        cleaned = product_name.strip().lower()
        if not cleaned:
            raise ValueError("Product name must not be empty.")
        return cleaned.replace(" ", "-")

    @staticmethod
    def parse_prices(price_locator: Locator) -> list[float]:
        """Extract and parse dollar-formatted price strings into floats."""
        raw_prices = [text.strip() for text in price_locator.all_inner_texts()]
        prices: list[float] = []
        for raw_price in raw_prices:
            cleaned = raw_price.lstrip("$")
            try:
                prices.append(float(cleaned))
            except ValueError as exc:
                raise ValueError(
                    f"Unable to parse product price '{raw_price}' as float."
                ) from exc
        return prices
