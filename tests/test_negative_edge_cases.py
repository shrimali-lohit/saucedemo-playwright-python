"""Negative and edge case test suite for SauceDemo (Phase 7)."""

from playwright.sync_api import Page, expect
import pytest

from config.settings import credentials
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from tests.test_checkout import CheckoutCustomer, DEFAULT_CUSTOMER

pytestmark = [pytest.mark.negative, pytest.mark.regression]

SPECIAL_CHAR_CUSTOMER = CheckoutCustomer(
    first_name="Jean-Luc",
    last_name="O'Connor",
    postal_code="SW1A 1AA",
)
INVALID_CREDENTIALS_ERROR = (
    "Epic sadface: Username and password do not match any user in this service"
)


@pytest.fixture
def inventory_page(page: Page, base_url: str) -> InventoryPage:
    """Authenticate as standard_user via LoginPage and return InventoryPage."""
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(credentials.standard_user, credentials.password)
    expect(page).to_have_url(f"{base_url}inventory.html")
    inv_page = InventoryPage(page)
    expect(inv_page.inventory_list).to_be_visible()
    return inv_page


def test_tc_neg_001_login_non_existent_username(
    page: Page,
    base_url: str,
) -> None:
    """TC_NEG_001: Verify non-existent username shows invalid credentials error."""
    login_page = LoginPage(page)
    login_page.open()

    login_page.login("non_existent_user_999", credentials.password)

    expect(login_page.error_message).to_be_visible()
    expect(login_page.error_message).to_have_text(INVALID_CREDENTIALS_ERROR)
    expect(page).to_have_url(base_url)


def test_tc_neg_002_login_whitespace_around_username(
    page: Page,
    base_url: str,
) -> None:
    """TC_NEG_002: Verify leading/trailing spaces in username are rejected by SauceDemo."""
    login_page = LoginPage(page)
    login_page.open()

    login_page.login(f" {credentials.standard_user} ", credentials.password)

    expect(login_page.error_message).to_be_visible()
    expect(login_page.error_message).to_have_text(INVALID_CREDENTIALS_ERROR)
    expect(page).to_have_url(base_url)
    expect(InventoryPage(page).inventory_container).to_have_count(0)


def test_tc_neg_003_add_and_immediately_remove_same_product(
    inventory_page: InventoryPage,
) -> None:
    """TC_NEG_003: Verify adding, removing, and re-adding the same product updates state."""
    product_name = inventory_page.get_product_names()[0]

    inventory_page.add_product_to_cart(product_name)
    expect(inventory_page.cart_badge).to_have_text("1")
    assert inventory_page.get_cart_badge_count() == 1

    inventory_page.remove_product_from_cart(product_name)
    expect(inventory_page.cart_badge).to_have_count(0)
    assert inventory_page.get_cart_badge_count() == 0
    expect(inventory_page.add_to_cart_button(product_name)).to_be_visible()

    inventory_page.add_product_to_cart(product_name)
    expect(inventory_page.cart_badge).to_have_text("1")
    expect(inventory_page.remove_button(product_name)).to_be_visible()


def test_tc_neg_004_remove_all_products_from_cart(
    page: Page,
    base_url: str,
    inventory_page: InventoryPage,
) -> None:
    """TC_NEG_004: Verify removing all cart items leaves an empty cart state."""
    selected_products = inventory_page.get_product_names()[:3]
    inventory_page.add_products_to_cart(selected_products)
    expect(inventory_page.cart_badge).to_have_text("3")

    inventory_page.open_cart()
    cart_page = CartPage(page)
    expect(page).to_have_url(f"{base_url}cart.html")
    expect(cart_page.cart_list).to_be_visible()
    expect(cart_page.cart_items).to_have_count(3)

    for product_name in selected_products:
        cart_page.remove_product(product_name)

    expect(cart_page.cart_items).to_have_count(0)
    assert cart_page.get_cart_item_count() == 0
    assert cart_page.get_cart_product_names() == []
    expect(cart_page.cart_badge).to_have_count(0)
    expect(cart_page.continue_shopping_button).to_be_visible()
    expect(cart_page.continue_shopping_button).to_be_enabled()


def test_tc_neg_005_remove_one_product_from_multiple_cart_items(
    page: Page,
    base_url: str,
    inventory_page: InventoryPage,
) -> None:
    """TC_NEG_005: Verify removing the middle cart item preserves remaining items and prices."""
    all_names = inventory_page.get_product_names()
    all_prices = inventory_page.get_product_prices()
    selected_products = all_names[:3]
    expected_remaining_names = [all_names[0], all_names[2]]
    expected_remaining_prices = [all_prices[0], all_prices[2]]
    removed_product = all_names[1]

    inventory_page.add_products_to_cart(selected_products)
    inventory_page.open_cart()

    cart_page = CartPage(page)
    expect(page).to_have_url(f"{base_url}cart.html")
    expect(cart_page.cart_list).to_be_visible()
    expect(cart_page.cart_items).to_have_count(3)

    cart_page.remove_product(removed_product)

    expect(cart_page.cart_items).to_have_count(2)
    expect(cart_page.cart_badge).to_have_text("2")
    remaining_names = cart_page.get_cart_product_names()
    assert remaining_names == expected_remaining_names
    assert cart_page.get_cart_prices() == expected_remaining_prices
    assert removed_product not in remaining_names


def test_tc_neg_006_checkout_validation_and_recovery(
    page: Page,
    base_url: str,
    inventory_page: InventoryPage,
) -> None:
    """TC_NEG_006: Verify recovering from Step One validation error reaches Overview."""
    selected_product = inventory_page.get_product_names()[0]
    inventory_page.add_product_to_cart(selected_product)
    inventory_page.open_cart()

    cart_page = CartPage(page)
    expect(cart_page.cart_list).to_be_visible()
    expect(cart_page.cart_items).to_have_count(1)

    checkout_page = CheckoutPage(page)
    checkout_page.start_checkout()
    expect(page).to_have_url(f"{base_url}checkout-step-one.html")

    checkout_page.click_continue()

    expect(checkout_page.error_message).to_be_visible()
    expect(checkout_page.error_message).to_have_text("Error: First Name is required")
    expect(page).to_have_url(f"{base_url}checkout-step-one.html")

    checkout_page.fill_checkout_information(
        DEFAULT_CUSTOMER.first_name,
        DEFAULT_CUSTOMER.last_name,
        DEFAULT_CUSTOMER.postal_code,
    )
    checkout_page.click_continue()

    expect(page).to_have_url(f"{base_url}checkout-step-two.html")
    expect(checkout_page.page_heading).to_have_text("Checkout: Overview")
    expect(checkout_page.overview_items).to_have_count(1)
    assert checkout_page.get_product_names() == [selected_product]


def test_tc_neg_007_checkout_special_characters_customer_info(
    page: Page,
    base_url: str,
    inventory_page: InventoryPage,
) -> None:
    """TC_NEG_007: Verify hyphen, apostrophe, and alphanumeric postal code are accepted."""
    selected_product = inventory_page.get_product_names()[0]
    inventory_page.add_product_to_cart(selected_product)
    inventory_page.open_cart()

    cart_page = CartPage(page)
    expect(cart_page.cart_list).to_be_visible()
    expect(cart_page.cart_items).to_have_count(1)

    checkout_page = CheckoutPage(page)
    checkout_page.start_checkout()
    expect(page).to_have_url(f"{base_url}checkout-step-one.html")

    checkout_page.fill_checkout_information(
        SPECIAL_CHAR_CUSTOMER.first_name,
        SPECIAL_CHAR_CUSTOMER.last_name,
        SPECIAL_CHAR_CUSTOMER.postal_code,
    )
    checkout_page.click_continue()

    expect(checkout_page.error_message).to_have_count(0)
    expect(page).to_have_url(f"{base_url}checkout-step-two.html")
    expect(checkout_page.page_heading).to_have_text("Checkout: Overview")
    expect(checkout_page.overview_items).to_have_count(1)
    assert checkout_page.get_product_names() == [selected_product]


def test_tc_neg_008_cancel_checkout_returns_to_cart(
    page: Page,
    base_url: str,
    inventory_page: InventoryPage,
) -> None:
    """TC_NEG_008: Verify Cancel on Step One returns to Cart with items preserved."""
    selected_products = inventory_page.get_product_names()[:2]
    inventory_page.add_products_to_cart(selected_products)
    inventory_page.open_cart()

    cart_page = CartPage(page)
    expect(cart_page.cart_list).to_be_visible()
    expect(cart_page.cart_items).to_have_count(2)

    checkout_page = CheckoutPage(page)
    checkout_page.start_checkout()
    expect(page).to_have_url(f"{base_url}checkout-step-one.html")

    checkout_page.click_cancel()

    expect(page).to_have_url(f"{base_url}cart.html")
    expect(cart_page.page_heading).to_have_text("Your Cart")
    expect(cart_page.cart_list).to_be_visible()
    expect(cart_page.cart_items).to_have_count(2)
    assert cart_page.get_cart_product_names() == selected_products
    expect(cart_page.cart_badge).to_have_text("2")
    expect(checkout_page.confirmation_heading).to_have_count(0)
