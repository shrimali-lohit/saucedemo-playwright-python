"""Shopping Cart page test suite for SauceDemo (Phase 4)."""

from playwright.sync_api import Page, expect
import pytest

from config.settings import credentials
from pages.cart_page import CartPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

pytestmark = [pytest.mark.cart, pytest.mark.regression]


@pytest.fixture
def inventory_page(page: Page) -> InventoryPage:
    """Authenticate as standard_user via LoginPage and return InventoryPage."""
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(credentials.standard_user, credentials.password)
    return InventoryPage(page)


@pytest.mark.smoke
def test_tc_cart_001_add_one_product_to_cart(
    page: Page,
    inventory_page: InventoryPage,
) -> None:
    """TC_CART_001: Verify adding one product updates button state and cart."""
    product_name = "Sauce Labs Backpack"
    inventory_page.add_product_to_cart(product_name)

    expect(inventory_page.remove_button(product_name)).to_be_visible()
    expect(inventory_page.cart_badge).to_have_text("1")

    inventory_page.open_cart()
    cart_page = CartPage(page)
    expect(cart_page.cart_items).to_have_count(1)
    assert cart_page.get_cart_product_names() == [product_name]


def test_tc_cart_002_add_multiple_products_to_cart(
    page: Page,
    inventory_page: InventoryPage,
) -> None:
    """TC_CART_002: Verify adding multiple products adds all items to the cart."""
    selected_products = [
        "Sauce Labs Backpack",
        "Sauce Labs Bike Light",
        "Sauce Labs Bolt T-Shirt",
    ]
    inventory_page.add_products_to_cart(selected_products)

    for product_name in selected_products:
        expect(inventory_page.remove_button(product_name)).to_be_visible()
    expect(inventory_page.cart_badge).to_have_text("3")

    inventory_page.open_cart()
    cart_page = CartPage(page)
    expect(cart_page.cart_items).to_have_count(3)
    assert cart_page.get_cart_item_count() == 3
    assert cart_page.get_cart_product_names() == selected_products


def test_tc_cart_003_verify_cart_badge_count(inventory_page: InventoryPage) -> None:
    """TC_CART_003: Verify cart badge count increments and decrements accurately."""
    expect(inventory_page.cart_badge).to_have_count(0)
    assert inventory_page.get_cart_badge_count() == 0

    inventory_page.add_product_to_cart("Sauce Labs Backpack")
    expect(inventory_page.cart_badge).to_have_text("1")
    assert inventory_page.get_cart_badge_count() == 1

    inventory_page.add_product_to_cart("Sauce Labs Bike Light")
    expect(inventory_page.cart_badge).to_have_text("2")
    assert inventory_page.get_cart_badge_count() == 2

    inventory_page.remove_product_from_cart("Sauce Labs Backpack")
    expect(inventory_page.cart_badge).to_have_text("1")
    assert inventory_page.get_cart_badge_count() == 1


@pytest.mark.smoke
def test_tc_cart_004_open_cart_page(
    page: Page,
    base_url: str,
    inventory_page: InventoryPage,
) -> None:
    """TC_CART_004: Verify clicking the cart icon navigates to the Your Cart page."""
    inventory_page.open_cart()
    cart_page = CartPage(page)

    expect(page).to_have_url(f"{base_url}cart.html")
    expect(cart_page.page_heading).to_have_text("Your Cart")
    assert cart_page.get_heading_text() == "Your Cart"
    expect(cart_page.cart_list).to_be_visible()
    expect(cart_page.continue_shopping_button).to_be_visible()


def test_tc_cart_005_verify_product_details_in_cart(
    page: Page,
    inventory_page: InventoryPage,
) -> None:
    """TC_CART_005: Verify product names, prices, quantities, and descriptions in cart."""
    expected_items = [
        ("Sauce Labs Backpack", 29.99),
        ("Sauce Labs Bike Light", 9.99),
    ]
    inventory_page.add_products_to_cart([name for name, _ in expected_items])
    inventory_page.open_cart()

    cart_page = CartPage(page)
    expect(cart_page.cart_items).to_have_count(2)

    assert cart_page.get_cart_product_names() == [name for name, _ in expected_items]
    assert cart_page.get_cart_prices() == [price for _, price in expected_items]

    for quantity_locator in cart_page.item_quantities.all():
        expect(quantity_locator).to_be_visible()
        expect(quantity_locator).to_have_text("1")

    for desc_locator in cart_page.product_descriptions.all():
        expect(desc_locator).to_be_visible()
        expect(desc_locator).not_to_be_empty()


def test_tc_cart_006_remove_product_from_cart(
    page: Page,
    inventory_page: InventoryPage,
) -> None:
    """TC_CART_006: Verify removing a product on the cart page updates items and badge."""
    inventory_page.add_products_to_cart(
        ["Sauce Labs Backpack", "Sauce Labs Bike Light"]
    )
    inventory_page.open_cart()

    cart_page = CartPage(page)
    expect(cart_page.cart_items).to_have_count(2)

    cart_page.remove_product("Sauce Labs Backpack")

    expect(cart_page.cart_items).to_have_count(1)
    assert cart_page.get_cart_item_count() == 1
    assert cart_page.get_cart_product_names() == ["Sauce Labs Bike Light"]
    assert cart_page.get_cart_prices() == [9.99]
    expect(cart_page.cart_badge).to_have_text("1")


def test_tc_cart_007_verify_empty_cart(
    page: Page,
    inventory_page: InventoryPage,
) -> None:
    """TC_CART_007: Verify empty cart displays zero items and no cart badge."""
    cart_page = CartPage(page)
    cart_page.open()

    expect(cart_page.cart_list).to_be_visible()
    expect(cart_page.cart_items).to_have_count(0)
    assert cart_page.get_cart_item_count() == 0
    assert cart_page.get_cart_product_names() == []
    assert cart_page.get_cart_prices() == []
    expect(cart_page.cart_badge).to_have_count(0)

    # Also verify returning to empty state after removing the sole item
    cart_page.click_continue_shopping()
    inventory_page.add_product_to_cart("Sauce Labs Onesie")
    inventory_page.open_cart()
    expect(cart_page.cart_items).to_have_count(1)

    cart_page.remove_product("Sauce Labs Onesie")
    expect(cart_page.cart_items).to_have_count(0)
    expect(cart_page.cart_badge).to_have_count(0)


def test_tc_cart_008_continue_shopping_navigation(
    page: Page,
    base_url: str,
    inventory_page: InventoryPage,
) -> None:
    """TC_CART_008: Verify Continue Shopping navigates back to the Products page."""
    inventory_page.open_cart()
    cart_page = CartPage(page)
    expect(page).to_have_url(f"{base_url}cart.html")

    cart_page.click_continue_shopping()

    expect(page).to_have_url(f"{base_url}inventory.html")
    expect(inventory_page.page_heading).to_have_text("Products")
    expect(inventory_page.inventory_container).to_be_visible()
