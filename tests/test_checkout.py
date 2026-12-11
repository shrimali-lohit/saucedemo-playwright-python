"""Checkout flow test suite for SauceDemo (Phase 5)."""

from dataclasses import dataclass

from playwright.sync_api import Page, expect
import pytest

from config.settings import credentials
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

pytestmark = [pytest.mark.checkout, pytest.mark.regression]


@dataclass(frozen=True)
class CheckoutCustomer:
    """Reusable checkout customer test data."""

    first_name: str = "Lohit"
    last_name: str = "Shrimali"
    postal_code: str = "302001"


DEFAULT_CUSTOMER = CheckoutCustomer()
OVERVIEW_PRODUCTS = [
    ("Sauce Labs Backpack", 29.99),
    ("Sauce Labs Bike Light", 9.99),
]


@pytest.fixture
def inventory_page(page: Page) -> InventoryPage:
    """Authenticate as standard_user via LoginPage and return InventoryPage."""
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(credentials.standard_user, credentials.password)
    return InventoryPage(page)


@pytest.fixture
def checkout_step_one(page: Page, inventory_page: InventoryPage) -> CheckoutPage:
    """Add one product, open cart via CartPage, and navigate to Checkout Step One."""
    inventory_page.add_product_to_cart("Sauce Labs Backpack")
    inventory_page.open_cart()
    cart_page = CartPage(page)
    expect(cart_page.cart_items).to_have_count(1)
    checkout_page = CheckoutPage(page)
    checkout_page.start_checkout()
    return checkout_page


def _navigate_to_overview_with_products(
    page: Page,
    inventory_page: InventoryPage,
    product_names: list[str],
    customer: CheckoutCustomer = DEFAULT_CUSTOMER,
) -> CheckoutPage:
    """Add specified products, complete Step One, and return CheckoutPage on Overview."""
    inventory_page.add_products_to_cart(product_names)
    inventory_page.open_cart()
    CartPage(page).get_cart_item_count()

    checkout_page = CheckoutPage(page)
    checkout_page.start_checkout()
    checkout_page.fill_checkout_information(
        customer.first_name,
        customer.last_name,
        customer.postal_code,
    )
    checkout_page.click_continue()
    return checkout_page


@pytest.mark.smoke
def test_tc_checkout_001_navigate_to_checkout_information(
    page: Page,
    base_url: str,
    inventory_page: InventoryPage,
) -> None:
    """TC_CHECKOUT_001: Verify navigating from cart to Checkout: Your Information."""
    inventory_page.add_product_to_cart("Sauce Labs Backpack")
    inventory_page.open_cart()

    cart_page = CartPage(page)
    expect(cart_page.page_heading).to_have_text("Your Cart")

    checkout_page = CheckoutPage(page)
    checkout_page.start_checkout()

    expect(page).to_have_url(f"{base_url}checkout-step-one.html")
    expect(checkout_page.page_heading).to_have_text("Checkout: Your Information")
    assert checkout_page.get_heading_text() == "Checkout: Your Information"


def test_tc_checkout_002_continue_with_valid_information(
    page: Page,
    base_url: str,
    checkout_step_one: CheckoutPage,
) -> None:
    """TC_CHECKOUT_002: Verify valid customer details advance to Checkout Overview."""
    checkout_step_one.fill_checkout_information(
        DEFAULT_CUSTOMER.first_name,
        DEFAULT_CUSTOMER.last_name,
        DEFAULT_CUSTOMER.postal_code,
    )
    checkout_step_one.click_continue()

    expect(page).to_have_url(f"{base_url}checkout-step-two.html")
    expect(checkout_step_one.page_heading).to_have_text("Checkout: Overview")
    assert checkout_step_one.get_heading_text() == "Checkout: Overview"


def test_tc_checkout_003_first_name_required_validation(
    page: Page,
    base_url: str,
    checkout_step_one: CheckoutPage,
) -> None:
    """TC_CHECKOUT_003: Verify First Name required error when first name is empty."""
    checkout_step_one.enter_last_name(DEFAULT_CUSTOMER.last_name)
    checkout_step_one.enter_postal_code(DEFAULT_CUSTOMER.postal_code)
    checkout_step_one.click_continue()

    expect(checkout_step_one.error_message).to_be_visible()
    expect(checkout_step_one.error_message).to_have_text(
        "Error: First Name is required"
    )
    assert checkout_step_one.get_error_message() == "Error: First Name is required"
    expect(page).to_have_url(f"{base_url}checkout-step-one.html")


def test_tc_checkout_004_last_name_required_validation(
    page: Page,
    base_url: str,
    checkout_step_one: CheckoutPage,
) -> None:
    """TC_CHECKOUT_004: Verify Last Name required error when last name is empty."""
    checkout_step_one.enter_first_name(DEFAULT_CUSTOMER.first_name)
    checkout_step_one.enter_postal_code(DEFAULT_CUSTOMER.postal_code)
    checkout_step_one.click_continue()

    expect(checkout_step_one.error_message).to_be_visible()
    expect(checkout_step_one.error_message).to_have_text(
        "Error: Last Name is required"
    )
    assert checkout_step_one.get_error_message() == "Error: Last Name is required"
    expect(page).to_have_url(f"{base_url}checkout-step-one.html")


def test_tc_checkout_005_postal_code_required_validation(
    page: Page,
    base_url: str,
    checkout_step_one: CheckoutPage,
) -> None:
    """TC_CHECKOUT_005: Verify Postal Code required error when postal code is empty."""
    checkout_step_one.enter_first_name(DEFAULT_CUSTOMER.first_name)
    checkout_step_one.enter_last_name(DEFAULT_CUSTOMER.last_name)
    checkout_step_one.click_continue()

    expect(checkout_step_one.error_message).to_be_visible()
    expect(checkout_step_one.error_message).to_have_text(
        "Error: Postal Code is required"
    )
    assert checkout_step_one.get_error_message() == "Error: Postal Code is required"
    expect(page).to_have_url(f"{base_url}checkout-step-one.html")


def test_tc_checkout_006_verify_checkout_overview(
    page: Page,
    base_url: str,
    inventory_page: InventoryPage,
) -> None:
    """TC_CHECKOUT_006: Verify overview displays products, prices, quantities, and summary."""
    checkout_page = _navigate_to_overview_with_products(
        page,
        inventory_page,
        [name for name, _ in OVERVIEW_PRODUCTS],
    )

    expect(page).to_have_url(f"{base_url}checkout-step-two.html")
    expect(checkout_page.page_heading).to_have_text("Checkout: Overview")
    expect(checkout_page.overview_items).to_have_count(2)

    assert checkout_page.get_product_names() == [name for name, _ in OVERVIEW_PRODUCTS]
    assert checkout_page.get_product_prices() == [price for _, price in OVERVIEW_PRODUCTS]
    assert checkout_page.get_product_quantities() == [1, 1]

    expect(checkout_page.summary_info).to_be_visible()
    expect(checkout_page.payment_info_value).to_be_visible()
    expect(checkout_page.shipping_info_value).to_be_visible()
    expect(checkout_page.item_total_label).to_be_visible()
    expect(checkout_page.tax_label).to_be_visible()
    expect(checkout_page.total_label).to_be_visible()


def test_tc_checkout_007_verify_price_calculation(
    page: Page,
    inventory_page: InventoryPage,
) -> None:
    """TC_CHECKOUT_007: Verify item total, tax, and final total match displayed values."""
    checkout_page = _navigate_to_overview_with_products(
        page,
        inventory_page,
        [name for name, _ in OVERVIEW_PRODUCTS],
    )

    expect(checkout_page.page_heading).to_have_text("Checkout: Overview")
    expect(checkout_page.overview_items).to_have_count(2)

    displayed_prices = checkout_page.get_product_prices()
    displayed_quantities = checkout_page.get_product_quantities()
    expected_item_total = round(
        sum(price * qty for price, qty in zip(displayed_prices, displayed_quantities)),
        2,
    )

    item_total = checkout_page.get_item_total()
    tax = checkout_page.get_tax_amount()
    final_total = checkout_page.get_final_total()

    assert item_total == pytest.approx(expected_item_total, abs=0.01)
    assert tax > 0
    assert final_total == pytest.approx(round(item_total + tax, 2), abs=0.01)


@pytest.mark.smoke
def test_tc_checkout_008_complete_order_successfully(
    page: Page,
    base_url: str,
    inventory_page: InventoryPage,
) -> None:
    """TC_CHECKOUT_008: Verify completing checkout finishes order and shows confirmation."""
    checkout_page = _navigate_to_overview_with_products(
        page,
        inventory_page,
        ["Sauce Labs Backpack"],
    )

    checkout_page.click_finish()

    expect(page).to_have_url(f"{base_url}checkout-complete.html")
    expect(checkout_page.page_heading).to_have_text("Checkout: Complete!")
    expect(checkout_page.confirmation_heading).to_have_text("Thank you for your order!")
    expect(checkout_page.confirmation_message).to_have_text(
        "Your order has been dispatched, and will arrive just as fast as the pony can get there!"
    )

    heading, message = checkout_page.get_confirmation_details()
    assert heading == "Thank you for your order!"
    assert (
        message
        == "Your order has been dispatched, and will arrive just as fast as the pony can get there!"
    )
