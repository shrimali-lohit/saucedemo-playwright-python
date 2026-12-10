"""Inventory / Products page test suite for SauceDemo (Phase 3)."""

import re

from playwright.sync_api import Page, expect
import pytest

from config.settings import credentials
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

pytestmark = [pytest.mark.inventory, pytest.mark.regression]


@pytest.fixture
def inventory_page(page: Page) -> InventoryPage:
    """Authenticate as standard_user via LoginPage and return InventoryPage."""
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(credentials.standard_user, credentials.password)
    return InventoryPage(page)


@pytest.mark.smoke
def test_tc_inv_001_navigation_to_products_page(
    page: Page,
    base_url: str,
    inventory_page: InventoryPage,
) -> None:
    """TC_INV_001: Verify successful navigation to the Products page."""
    expect(page).to_have_url(f"{base_url}inventory.html")
    expect(page).to_have_title("Swag Labs")
    expect(inventory_page.page_heading).to_have_text("Products")
    assert inventory_page.get_heading_text() == "Products"
    expect(inventory_page.inventory_container).to_be_visible()

    inventory_page.open()
    expect(page).to_have_url(f"{base_url}inventory.html")
    expect(inventory_page.page_heading).to_have_text("Products")


@pytest.mark.smoke
def test_tc_inv_002_six_products_displayed(inventory_page: InventoryPage) -> None:
    """TC_INV_002: Verify exactly 6 products are displayed on the Products page."""
    expect(inventory_page.inventory_list).to_be_visible()
    expect(inventory_page.inventory_items).to_have_count(6)
    assert inventory_page.get_product_count() == 6


def test_tc_inv_003_product_names_and_prices_displayed(
    inventory_page: InventoryPage,
) -> None:
    """TC_INV_003: Verify all 6 product names and prices are visible and formatted."""
    expect(inventory_page.product_names).to_have_count(6)
    expect(inventory_page.product_prices).to_have_count(6)

    for name_locator in inventory_page.product_names.all():
        expect(name_locator).to_be_visible()
        expect(name_locator).not_to_be_empty()

    for price_locator in inventory_page.product_prices.all():
        expect(price_locator).to_be_visible()
        expect(price_locator).to_have_text(re.compile(r"^\$\d+\.\d{2}$"))

    names = inventory_page.get_product_names()
    prices = inventory_page.get_product_prices()
    assert len(names) == 6
    assert all(name != "" for name in names)
    assert len(prices) == 6
    assert all(price > 0 for price in prices)


def test_tc_inv_004_product_images_visible(inventory_page: InventoryPage) -> None:
    """TC_INV_004: Verify all 6 product images are visible with valid image sources."""
    expect(inventory_page.product_images).to_have_count(6)

    for image_locator in inventory_page.product_images.all():
        expect(image_locator).to_be_visible()
        expect(image_locator).to_have_attribute(
            "src", re.compile(r".+\.(jpg|jpeg|png)$")
        )
        expect(image_locator).to_have_attribute("alt", re.compile(r".+"))

    assert inventory_page.are_all_product_images_visible() is True


def test_tc_inv_005_sort_name_a_to_z(inventory_page: InventoryPage) -> None:
    """TC_INV_005: Verify sorting products by Name (A to Z)."""
    inventory_page.select_sort_option("az")

    expect(inventory_page.sort_dropdown).to_have_value("az")
    displayed_names = inventory_page.get_product_names()
    assert len(displayed_names) == 6
    assert displayed_names == sorted(displayed_names)


def test_tc_inv_006_sort_name_z_to_a(inventory_page: InventoryPage) -> None:
    """TC_INV_006: Verify sorting products by Name (Z to A)."""
    inventory_page.select_sort_option("za")

    expect(inventory_page.sort_dropdown).to_have_value("za")
    displayed_names = inventory_page.get_product_names()
    assert len(displayed_names) == 6
    assert displayed_names == sorted(displayed_names, reverse=True)


def test_tc_inv_007_sort_price_low_to_high(inventory_page: InventoryPage) -> None:
    """TC_INV_007: Verify sorting products by Price (low to high)."""
    inventory_page.select_sort_option("lohi")

    expect(inventory_page.sort_dropdown).to_have_value("lohi")
    displayed_prices = inventory_page.get_product_prices()
    assert len(displayed_prices) == 6
    assert displayed_prices == sorted(displayed_prices)


def test_tc_inv_008_sort_price_high_to_low(inventory_page: InventoryPage) -> None:
    """TC_INV_008: Verify sorting products by Price (high to low)."""
    inventory_page.select_sort_option("hilo")

    expect(inventory_page.sort_dropdown).to_have_value("hilo")
    displayed_prices = inventory_page.get_product_prices()
    assert len(displayed_prices) == 6
    assert displayed_prices == sorted(displayed_prices, reverse=True)
