"""Data-driven checkout test suite loaded from data/checkout_data.json (Phase 8.1)."""

from typing import Any

from playwright.sync_api import Page, expect
import pytest

from config.settings import credentials
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.test_data_loader import load_test_cases

pytestmark = [pytest.mark.checkout, pytest.mark.data_driven, pytest.mark.regression]

CHECKOUT_CASES = load_test_cases(
    "checkout_data.json",
    required_keys=(
        "test_case_id",
        "description",
        "first_name",
        "last_name",
        "postal_code",
        "expected_outcome",
        "expected_error",
    ),
)
CHECKOUT_CASE_IDS = [
    f"{case['test_case_id']}-{case['description']}" for case in CHECKOUT_CASES
]


@pytest.fixture
def checkout_step_one(page: Page, base_url: str) -> CheckoutPage:
    """Sign in, add one product, open cart, and navigate to Checkout Step One."""
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(credentials.standard_user, credentials.password)
    expect(page).to_have_url(f"{base_url}inventory.html")

    inventory_page = InventoryPage(page)
    inventory_page.add_product_to_cart("Sauce Labs Backpack")
    inventory_page.open_cart()

    cart_page = CartPage(page)
    expect(cart_page.cart_list).to_be_visible()
    expect(cart_page.cart_items).to_have_count(1)

    checkout_page = CheckoutPage(page)
    checkout_page.start_checkout()
    expect(page).to_have_url(f"{base_url}checkout-step-one.html")
    expect(checkout_page.page_heading).to_have_text("Checkout: Your Information")
    expect(checkout_page.first_name_input).to_be_visible()
    return checkout_page


@pytest.mark.parametrize("case", CHECKOUT_CASES, ids=CHECKOUT_CASE_IDS)
def test_checkout_information_data_driven(
    page: Page,
    base_url: str,
    checkout_step_one: CheckoutPage,
    case: dict[str, Any],
) -> None:
    """Execute parameterized checkout information scenarios from data/checkout_data.json."""
    checkout_step_one.fill_checkout_information(
        case["first_name"],
        case["last_name"],
        case["postal_code"],
    )
    checkout_step_one.click_continue()

    outcome = case["expected_outcome"]
    if outcome == "success":
        expect(checkout_step_one.error_message).to_have_count(0)
        expect(page).to_have_url(f"{base_url}checkout-step-two.html")
        expect(checkout_step_one.page_heading).to_have_text("Checkout: Overview")
        assert checkout_step_one.get_product_names() == ["Sauce Labs Backpack"]
    elif outcome == "failure":
        expected_error = case["expected_error"]
        assert expected_error, (
            f"{case['test_case_id']} must define expected_error for failure outcome."
        )
        expect(checkout_step_one.error_message).to_be_visible()
        expect(checkout_step_one.error_message).to_have_text(expected_error)
        expect(page).to_have_url(f"{base_url}checkout-step-one.html")
    else:
        pytest.fail(
            f"Unsupported expected_outcome '{outcome}' in {case['test_case_id']}."
        )
