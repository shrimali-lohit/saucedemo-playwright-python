"""Page Object for the SauceDemo Inventory (Products) page."""

import logging

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage

logger = logging.getLogger(__name__)

VALID_SORT_OPTIONS = frozenset({"az", "za", "lohi", "hilo"})


class InventoryPage(BasePage):
    """Encapsulates locators and interactions for the SauceDemo Products page."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.page_heading: Locator = page.locator('[data-test="title"]')
        self.inventory_container: Locator = page.locator(
            '[data-test="inventory-container"]'
        )
        self.inventory_list: Locator = page.locator('[data-test="inventory-list"]')
        self.inventory_items: Locator = page.locator('[data-test="inventory-item"]')
        self.product_names: Locator = page.locator('[data-test="inventory-item-name"]')
        self.product_prices: Locator = page.locator('[data-test="inventory-item-price"]')
        self.product_images: Locator = page.locator("img.inventory_item_img")
        self.sort_dropdown: Locator = page.locator('[data-test="product-sort-container"]')
        self.cart_link: Locator = page.locator('[data-test="shopping-cart-link"]')
        self.cart_badge: Locator = page.locator('[data-test="shopping-cart-badge"]')

    def open(self, path: str = "/inventory.html") -> None:
        """Navigate directly to the SauceDemo inventory page."""
        super().open(path)

    def get_heading_text(self) -> str:
        """Return the trimmed text of the page heading."""
        heading = self.page_heading.inner_text().strip()
        logger.info("Inventory page heading: %s", heading)
        return heading

    def get_product_count(self) -> int:
        """Return the number of displayed inventory product cards."""
        count = self.inventory_items.count()
        logger.info("Displayed product count: %d", count)
        return count

    def get_product_names(self) -> list[str]:
        """Return the list of product names in their current display order."""
        self.inventory_list.wait_for(state="visible")
        names = [text.strip() for text in self.product_names.all_inner_texts()]
        logger.info("Collected %d product names: %s", len(names), names)
        return names

    def get_product_prices(self) -> list[float]:
        """Return product prices as floats in their current display order."""
        self.inventory_list.wait_for(state="visible")
        prices = self.parse_prices(self.product_prices)
        logger.info("Collected %d product prices: %s", len(prices), prices)
        return prices

    def are_all_product_images_visible(self) -> bool:
        """Return True if at least one product image exists and all are visible."""
        images = self.product_images.all()
        if not images:
            logger.warning("No product images found on inventory page.")
            return False
        visibility = [image.is_visible() for image in images]
        logger.info("Product image visibility count: %d/%d", sum(visibility), len(visibility))
        return all(visibility)

    def select_sort_option(self, option: str) -> None:
        """Select a sorting option ('az', 'za', 'lohi', or 'hilo') from the dropdown."""
        if option not in VALID_SORT_OPTIONS:
            raise ValueError(
                f"Invalid sort option '{option}'. Expected one of: {sorted(VALID_SORT_OPTIONS)}."
            )
        logger.info("Selecting product sort option: %s", option)
        self.sort_dropdown.select_option(option)

    def add_to_cart_button(self, product_name: str) -> Locator:
        """Return the Add to cart button locator for a given product."""
        slug = self.slugify_product_name(product_name)
        return self.page.locator(f'[data-test="add-to-cart-{slug}"]')

    def remove_button(self, product_name: str) -> Locator:
        """Return the Remove button locator for a given product."""
        slug = self.slugify_product_name(product_name)
        return self.page.locator(f'[data-test="remove-{slug}"]')

    def add_product_to_cart(self, product_name: str) -> None:
        """Click Add to cart for the specified product."""
        logger.info("Adding product to cart: %s", product_name)
        self.add_to_cart_button(product_name).click()

    def add_products_to_cart(self, product_names: list[str]) -> None:
        """Add multiple products to the cart in sequence."""
        for product_name in product_names:
            self.add_product_to_cart(product_name)

    def remove_product_from_cart(self, product_name: str) -> None:
        """Click Remove for the specified product on the inventory page."""
        logger.info("Removing product from inventory page: %s", product_name)
        self.remove_button(product_name).click()

    def get_cart_badge_count(self) -> int:
        """Return the numeric cart badge count, or 0 when the badge is absent."""
        if self.cart_badge.count() == 0:
            logger.info("Cart badge not present; returning count 0")
            return 0
        badge_text = self.cart_badge.inner_text().strip()
        count = int(badge_text)
        logger.info("Cart badge count: %d", count)
        return count

    def open_cart(self) -> None:
        """Click the shopping cart icon to navigate to the cart page."""
        logger.info("Opening shopping cart via header cart link")
        self.cart_link.click()
