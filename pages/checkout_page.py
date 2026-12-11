"""Page Object for the SauceDemo Checkout flow (Step One, Step Two, Complete)."""

import logging
import re

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class CheckoutPage(BasePage):
    """Encapsulates locators and interactions across all SauceDemo checkout steps."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        # Cart entry action & shared page heading
        self.checkout_button: Locator = page.locator('[data-test="checkout"]')
        self.page_heading: Locator = page.locator('[data-test="title"]')

        # Checkout Step One: Your Information
        self.first_name_input: Locator = page.locator('[data-test="firstName"]')
        self.last_name_input: Locator = page.locator('[data-test="lastName"]')
        self.postal_code_input: Locator = page.locator('[data-test="postalCode"]')
        self.continue_button: Locator = page.locator('[data-test="continue"]')
        self.cancel_button: Locator = page.locator('[data-test="cancel"]')
        self.error_message: Locator = page.locator('[data-test="error"]')

        # Checkout Step Two: Overview
        self.overview_items: Locator = page.locator('[data-test="inventory-item"]')
        self.product_names: Locator = page.locator('[data-test="inventory-item-name"]')
        self.product_prices: Locator = page.locator('[data-test="inventory-item-price"]')
        self.item_quantities: Locator = page.locator('[data-test="item-quantity"]')
        self.summary_info: Locator = page.locator(".summary_info")
        self.payment_info_value: Locator = page.locator('[data-test="payment-info-value"]')
        self.shipping_info_value: Locator = page.locator(
            '[data-test="shipping-info-value"]'
        )
        self.item_total_label: Locator = page.locator('[data-test="subtotal-label"]')
        self.tax_label: Locator = page.locator('[data-test="tax-label"]')
        self.total_label: Locator = page.locator('[data-test="total-label"]')
        self.finish_button: Locator = page.locator('[data-test="finish"]')

        # Checkout Complete
        self.confirmation_heading: Locator = page.locator('[data-test="complete-header"]')
        self.confirmation_message: Locator = page.locator('[data-test="complete-text"]')
        self.back_home_button: Locator = page.locator('[data-test="back-to-products"]')

    def start_checkout(self) -> None:
        """Click the Checkout button from the shopping cart page."""
        logger.info("Clicking Checkout button to start checkout")
        self.checkout_button.click()

    def get_heading_text(self) -> str:
        """Return the trimmed text of the current checkout step heading."""
        heading = self.page_heading.inner_text().strip()
        logger.info("Checkout page heading: %s", heading)
        return heading

    @staticmethod
    def _fill_controlled_input(field: Locator, value: str) -> None:
        """Wait for input visibility and fill reliably across React re-renders."""
        field.wait_for(state="visible")
        field.fill(value)
        if field.input_value() != value:
            field.fill(value)

    def enter_first_name(self, first_name: str) -> None:
        """Fill the first name input field."""
        logger.info("Entering first name: %s", first_name if first_name else "<empty>")
        self._fill_controlled_input(self.first_name_input, first_name)

    def enter_last_name(self, last_name: str) -> None:
        """Fill the last name input field."""
        logger.info("Entering last name: %s", last_name if last_name else "<empty>")
        self._fill_controlled_input(self.last_name_input, last_name)

    def enter_postal_code(self, postal_code: str) -> None:
        """Fill the postal code input field."""
        logger.info("Entering postal code: %s", postal_code if postal_code else "<empty>")
        self._fill_controlled_input(self.postal_code_input, postal_code)

    def fill_checkout_information(
        self,
        first_name: str,
        last_name: str,
        postal_code: str,
    ) -> None:
        """Fill all customer fields on Checkout Step One."""
        self.enter_first_name(first_name)
        self.enter_last_name(last_name)
        self.enter_postal_code(postal_code)

    def click_continue(self) -> None:
        """Click the Continue button on Checkout Step One."""
        logger.info("Clicking Continue button on Checkout Step One")
        self.continue_button.click()

    def click_cancel(self) -> None:
        """Click the Cancel button on Checkout Step One."""
        logger.info("Clicking Cancel button on Checkout Step One")
        self.cancel_button.click()

    def get_error_message(self) -> str:
        """Return the trimmed validation error message text."""
        error_text = self.error_message.inner_text().strip()
        logger.info("Checkout validation error: %s", error_text)
        return error_text

    def get_product_names(self) -> list[str]:
        """Return product names listed on Checkout Step Two."""
        self.summary_info.wait_for(state="visible")
        names = [text.strip() for text in self.product_names.all_inner_texts()]
        logger.info("Checkout product names (%d): %s", len(names), names)
        return names

    def get_product_prices(self) -> list[float]:
        """Return product prices listed on Checkout Step Two as floats."""
        self.summary_info.wait_for(state="visible")
        prices = self.parse_prices(self.product_prices)
        logger.info("Checkout product prices (%d): %s", len(prices), prices)
        return prices

    def get_product_quantities(self) -> list[int]:
        """Return product quantities listed on Checkout Step Two as integers."""
        self.summary_info.wait_for(state="visible")
        raw_quantities = [text.strip() for text in self.item_quantities.all_inner_texts()]
        quantities: list[int] = []
        for raw_qty in raw_quantities:
            try:
                quantities.append(int(raw_qty))
            except ValueError as exc:
                raise ValueError(
                    f"Unable to parse checkout item quantity '{raw_qty}' as int."
                ) from exc
        logger.info("Checkout item quantities (%d): %s", len(quantities), quantities)
        return quantities

    @staticmethod
    def _parse_summary_amount(label_locator: Locator, field_name: str) -> float:
        """Extract the dollar amount from a checkout summary label."""
        raw_text = label_locator.inner_text().strip()
        match = re.search(r"\$([0-9]+(?:\.[0-9]{2})?)", raw_text)
        if match is None:
            raise ValueError(
                f"Unable to extract {field_name} amount from summary text '{raw_text}'."
            )
        return float(match.group(1))

    def get_item_total(self) -> float:
        """Return the displayed Item total (subtotal) as a float."""
        amount = self._parse_summary_amount(self.item_total_label, "item total")
        logger.info("Checkout item total: %.2f", amount)
        return amount

    def get_tax_amount(self) -> float:
        """Return the displayed Tax amount as a float."""
        amount = self._parse_summary_amount(self.tax_label, "tax")
        logger.info("Checkout tax amount: %.2f", amount)
        return amount

    def get_final_total(self) -> float:
        """Return the displayed final Total amount as a float."""
        amount = self._parse_summary_amount(self.total_label, "final total")
        logger.info("Checkout final total: %.2f", amount)
        return amount

    def click_finish(self) -> None:
        """Click the Finish button on Checkout Step Two to place the order."""
        logger.info("Clicking Finish button to complete order")
        self.finish_button.click()

    def get_confirmation_heading(self) -> str:
        """Return the trimmed order confirmation heading text."""
        heading = self.confirmation_heading.inner_text().strip()
        logger.info("Order confirmation heading: %s", heading)
        return heading

    def get_confirmation_message(self) -> str:
        """Return the trimmed order confirmation message text."""
        message = self.confirmation_message.inner_text().strip()
        logger.info("Order confirmation message: %s", message)
        return message

    def get_confirmation_details(self) -> tuple[str, str]:
        """Return (heading, message) from the Checkout Complete page."""
        return self.get_confirmation_heading(), self.get_confirmation_message()
