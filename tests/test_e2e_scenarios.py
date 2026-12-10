"""End-to-End Business Scenario test suite for SauceDemo (Phase 6)."""

from playwright.sync_api import Page, expect
import pytest

from config.settings import credentials
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from tests.test_checkout import CheckoutCustomer, DEFAULT_CUSTOMER

pytestmark = [pytest.mark.e2e, pytest.mark.regression]

ALTERNATE_CUSTOMER = CheckoutCustomer(
    first_name="Aarav",
    last_name="Mehta",
    postal_code="110001",
)
ORDER_CONFIRMATION_HEADING = "Thank you for your order!"
ORDER_CONFIRMATION_MESSAGE = (
    "Your order has been dispatched, and will arrive just as fast as the pony can get there!"
)


def _login_as_standard_user(page: Page, base_url: str) -> InventoryPage:
    """Open SauceDemo, sign in with standard_user, and verify Products page."""
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(credentials.standard_user, credentials.password)

    inventory_page = InventoryPage(page)
    expect(page).to_have_url(f"{base_url}inventory.html")
    expect(inventory_page.page_heading).to_have_text("Products")
    expect(inventory_page.inventory_container).to_be_visible()
    return inventory_page


def _assert_overview_and_totals(
    page: Page,
    base_url: str,
    checkout_page: CheckoutPage,
    expected_products: list[str],
) -> None:
    """Assert overview items and validate item total, tax, and final total dynamically."""
    expect(page).to_have_url(f"{base_url}checkout-step-two.html")
    expect(checkout_page.page_heading).to_have_text("Checkout: Overview")
    expect(checkout_page.overview_items).to_have_count(len(expected_products))
    assert checkout_page.get_product_names() == expected_products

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


def _assert_order_completed(
    page: Page,
    base_url: str,
    checkout_page: CheckoutPage,
) -> None:
    """Assert navigation to Checkout Complete and order confirmation content."""
    expect(page).to_have_url(f"{base_url}checkout-complete.html")
    expect(checkout_page.page_heading).to_have_text("Checkout: Complete!")
    expect(checkout_page.confirmation_heading).to_have_text(ORDER_CONFIRMATION_HEADING)
    expect(checkout_page.confirmation_message).to_have_text(ORDER_CONFIRMATION_MESSAGE)


@pytest.mark.smoke
def test_tc_e2e_001_complete_purchase_with_one_product(
    page: Page,
    base_url: str,
) -> None:
    """TC_E2E_001: Complete end-to-end purchase flow with a single product."""
    inventory_page = _login_as_standard_user(page, base_url)

    selected_product = inventory_page.get_product_names()[0]
    inventory_page.add_product_to_cart(selected_product)
    expect(inventory_page.cart_badge).to_have_text("1")

    inventory_page.open_cart()
    cart_page = CartPage(page)
    expect(page).to_have_url(f"{base_url}cart.html")
    expect(cart_page.cart_list).to_be_visible()
    expect(cart_page.cart_items).to_have_count(1)
    assert cart_page.get_cart_product_names() == [selected_product]

    checkout_page = CheckoutPage(page)
    checkout_page.start_checkout()
    expect(page).to_have_url(f"{base_url}checkout-step-one.html")

    checkout_page.fill_checkout_information(
        DEFAULT_CUSTOMER.first_name,
        DEFAULT_CUSTOMER.last_name,
        DEFAULT_CUSTOMER.postal_code,
    )
    checkout_page.click_continue()

    _assert_overview_and_totals(page, base_url, checkout_page, [selected_product])

    checkout_page.click_finish()
    _assert_order_completed(page, base_url, checkout_page)


def test_tc_e2e_002_complete_purchase_with_multiple_products(
    page: Page,
    base_url: str,
) -> None:
    """TC_E2E_002: Complete end-to-end purchase flow with three distinct products."""
    inventory_page = _login_as_standard_user(page, base_url)

    selected_products = inventory_page.get_product_names()[:3]
    inventory_page.add_products_to_cart(selected_products)
    expect(inventory_page.cart_badge).to_have_text("3")

    inventory_page.open_cart()
    cart_page = CartPage(page)
    expect(cart_page.cart_items).to_have_count(3)
    assert cart_page.get_cart_product_names() == selected_products

    checkout_page = CheckoutPage(page)
    checkout_page.start_checkout()
    checkout_page.fill_checkout_information(
        DEFAULT_CUSTOMER.first_name,
        DEFAULT_CUSTOMER.last_name,
        DEFAULT_CUSTOMER.postal_code,
    )
    checkout_page.click_continue()

    _assert_overview_and_totals(page, base_url, checkout_page, selected_products)

    checkout_page.click_finish()
    _assert_order_completed(page, base_url, checkout_page)


def test_tc_e2e_003_purchase_using_different_customer_information(
    page: Page,
    base_url: str,
) -> None:
    """TC_E2E_003: Complete checkout using alternate valid customer details."""
    inventory_page = _login_as_standard_user(page, base_url)

    selected_product = "Sauce Labs Bike Light"
    inventory_page.add_product_to_cart(selected_product)
    inventory_page.open_cart()

    checkout_page = CheckoutPage(page)
    checkout_page.start_checkout()
    expect(page).to_have_url(f"{base_url}checkout-step-one.html")

    checkout_page.fill_checkout_information(
        ALTERNATE_CUSTOMER.first_name,
        ALTERNATE_CUSTOMER.last_name,
        ALTERNATE_CUSTOMER.postal_code,
    )
    checkout_page.click_continue()

    _assert_overview_and_totals(page, base_url, checkout_page, [selected_product])

    checkout_page.click_finish()
    _assert_order_completed(page, base_url, checkout_page)


def test_tc_e2e_004_cart_persistence_during_navigation(
    page: Page,
    base_url: str,
) -> None:
    """TC_E2E_004: Verify cart contents and badge persist across Products/Cart navigation."""
    inventory_page = _login_as_standard_user(page, base_url)

    selected_products = inventory_page.get_product_names()[:2]
    inventory_page.add_products_to_cart(selected_products)
    expect(inventory_page.cart_badge).to_have_text("2")

    inventory_page.open_cart()
    cart_page = CartPage(page)
    expect(page).to_have_url(f"{base_url}cart.html")
    expect(cart_page.cart_list).to_be_visible()
    expect(cart_page.cart_items).to_have_count(2)
    assert cart_page.get_cart_product_names() == selected_products
    expect(cart_page.cart_badge).to_have_text("2")

    cart_page.click_continue_shopping()
    expect(page).to_have_url(f"{base_url}inventory.html")
    expect(inventory_page.cart_badge).to_have_text("2")
    for product_name in selected_products:
        expect(inventory_page.remove_button(product_name)).to_be_visible()

    inventory_page.open_cart()
    expect(page).to_have_url(f"{base_url}cart.html")
    expect(cart_page.cart_list).to_be_visible()
    expect(cart_page.cart_items).to_have_count(2)
    assert cart_page.get_cart_product_names() == selected_products
    expect(cart_page.cart_badge).to_have_text("2")

    checkout_page = CheckoutPage(page)
    checkout_page.start_checkout()
    checkout_page.fill_checkout_information(
        DEFAULT_CUSTOMER.first_name,
        DEFAULT_CUSTOMER.last_name,
        DEFAULT_CUSTOMER.postal_code,
    )
    checkout_page.click_continue()

    _assert_overview_and_totals(page, base_url, checkout_page, selected_products)


def test_tc_e2e_005_remove_one_product_before_checkout(
    page: Page,
    base_url: str,
) -> None:
    """TC_E2E_005: Remove one item in cart and complete checkout with remaining items."""
    inventory_page = _login_as_standard_user(page, base_url)

    selected_products = inventory_page.get_product_names()[:3]
    inventory_page.add_products_to_cart(selected_products)
    expect(inventory_page.cart_badge).to_have_text("3")

    inventory_page.open_cart()
    cart_page = CartPage(page)
    removed_product = selected_products[0]
    remaining_products = selected_products[1:]

    cart_page.remove_product(removed_product)

    expect(cart_page.cart_badge).to_have_text("2")
    expect(cart_page.cart_items).to_have_count(2)
    assert cart_page.get_cart_product_names() == remaining_products

    checkout_page = CheckoutPage(page)
    checkout_page.start_checkout()
    checkout_page.fill_checkout_information(
        DEFAULT_CUSTOMER.first_name,
        DEFAULT_CUSTOMER.last_name,
        DEFAULT_CUSTOMER.postal_code,
    )
    checkout_page.click_continue()

    _assert_overview_and_totals(page, base_url, checkout_page, remaining_products)

    checkout_page.click_finish()
    _assert_order_completed(page, base_url, checkout_page)


def test_tc_e2e_006_sorting_and_purchase_flow(
    page: Page,
    base_url: str,
) -> None:
    """TC_E2E_006: Sort by price low-to-high, add cheapest product, and purchase."""
    inventory_page = _login_as_standard_user(page, base_url)

    inventory_page.select_sort_option("lohi")
    expect(inventory_page.sort_dropdown).to_have_value("lohi")

    sorted_names = inventory_page.get_product_names()
    sorted_prices = inventory_page.get_product_prices()
    assert sorted_prices == sorted(sorted_prices)

    cheapest_product = sorted_names[0]
    cheapest_price = sorted_prices[0]

    inventory_page.add_product_to_cart(cheapest_product)
    expect(inventory_page.cart_badge).to_have_text("1")

    inventory_page.open_cart()
    cart_page = CartPage(page)
    expect(page).to_have_url(f"{base_url}cart.html")
    expect(cart_page.cart_list).to_be_visible()
    expect(cart_page.cart_items).to_have_count(1)
    assert cart_page.get_cart_product_names() == [cheapest_product]
    assert cart_page.get_cart_prices() == [cheapest_price]

    checkout_page = CheckoutPage(page)
    checkout_page.start_checkout()
    checkout_page.fill_checkout_information(
        DEFAULT_CUSTOMER.first_name,
        DEFAULT_CUSTOMER.last_name,
        DEFAULT_CUSTOMER.postal_code,
    )
    checkout_page.click_continue()

    _assert_overview_and_totals(page, base_url, checkout_page, [cheapest_product])
    assert checkout_page.get_product_prices() == [cheapest_price]

    checkout_page.click_finish()
    _assert_order_completed(page, base_url, checkout_page)


def test_tc_e2e_007_locked_out_user_cannot_purchase(
    page: Page,
    base_url: str,
) -> None:
    """TC_E2E_007: Verify locked_out_user sees locked-out error and stays off Products."""
    login_page = LoginPage(page)
    login_page.open()

    login_page.login(credentials.locked_out_user, credentials.password)

    expect(login_page.error_message).to_be_visible()
    expect(login_page.error_message).to_have_text(
        "Epic sadface: Sorry, this user has been locked out."
    )
    expect(page).to_have_url(base_url)

    inventory_page = InventoryPage(page)
    expect(inventory_page.inventory_container).to_have_count(0)


def test_tc_e2e_008_invalid_checkout_prevents_order_completion(
    page: Page,
    base_url: str,
) -> None:
    """TC_E2E_008: Verify missing checkout info blocks progression and order completion."""
    inventory_page = _login_as_standard_user(page, base_url)

    selected_product = inventory_page.get_product_names()[0]
    inventory_page.add_product_to_cart(selected_product)
    inventory_page.open_cart()

    checkout_page = CheckoutPage(page)
    checkout_page.start_checkout()
    expect(page).to_have_url(f"{base_url}checkout-step-one.html")

    checkout_page.click_continue()

    expect(checkout_page.error_message).to_be_visible()
    expect(checkout_page.error_message).to_have_text("Error: First Name is required")
    expect(page).to_have_url(f"{base_url}checkout-step-one.html")
    expect(checkout_page.finish_button).to_have_count(0)
    expect(checkout_page.confirmation_heading).to_have_count(0)
