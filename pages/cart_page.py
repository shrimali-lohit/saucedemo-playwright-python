"""Page Object for the SauceDemo Shopping Cart page."""

import logging

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class CartPage(BasePage):
    """Encapsulates locators and user interactions for the SauceDemo Cart page."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.page_heading: Locator = page.locator('[data-test="title"]')
        self.cart_list: Locator = page.locator('[data-test="cart-list"]')
        self.cart_items: Locator = self.cart_list.locator('[data-test="inventory-item"]')
        self.product_names: Locator = self.cart_list.locator(
            '[data-test="inventory-item-name"]'
        )
        self.product_descriptions: Locator = self.cart_list.locator(
            '[data-test="inventory-item-desc"]'
        )
        self.product_prices: Locator = self.cart_list.locator(
            '[data-test="inventory-item-price"]'
        )
        self.item_quantities: Locator = self.cart_list.locator(
            '[data-test="item-quantity"]'
        )
        self.continue_shopping_button: Locator = page.locator(
            '[data-test="continue-shopping"]'
        )
        self.cart_link: Locator = page.locator('[data-test="shopping-cart-link"]')
        self.cart_badge: Locator = page.locator('[data-test="shopping-cart-badge"]')

    def open(self, path: str = "/cart.html") -> None:
        """Navigate directly to the SauceDemo shopping cart page."""
        super().open(path)

    def get_heading_text(self) -> str:
        """Return the trimmed text of the cart page heading."""
        heading = self.page_heading.inner_text().strip()
        logger.info("Cart page heading: %s", heading)
        return heading

    def get_cart_item_count(self) -> int:
        """Return the number of active items currently in the cart."""
        count = self.cart_items.count()
        logger.info("Cart item count: %d", count)
        return count

    def get_cart_product_names(self) -> list[str]:
        """Return product names currently displayed in the cart."""
        self.cart_list.wait_for(state="visible")
        names = [text.strip() for text in self.product_names.all_inner_texts()]
        logger.info("Cart product names (%d): %s", len(names), names)
        return names

    def get_cart_prices(self) -> list[float]:
        """Return product prices in the cart as floats."""
        self.cart_list.wait_for(state="visible")
        prices = self.parse_prices(self.product_prices)
        logger.info("Cart product prices (%d): %s", len(prices), prices)
        return prices

    def remove_button(self, product_name: str) -> Locator:
        """Return the Remove button locator for a product on the cart page."""
        slug = self.slugify_product_name(product_name)
        return self.page.locator(f'[data-test="remove-{slug}"]')

    def remove_product(self, product_name: str) -> None:
        """Remove a product from the cart by clicking its Remove button."""
        logger.info("Removing product from cart: %s", product_name)
        self.remove_button(product_name).click()

    def click_continue_shopping(self) -> None:
        """Click the Continue Shopping button to return to the inventory page."""
        logger.info("Clicking Continue Shopping button")
        self.continue_shopping_button.click()
