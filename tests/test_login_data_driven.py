"""Data-driven login test suite loaded from data/login_data.json (Phase 8.1)."""

from typing import Any

from playwright.sync_api import Page, expect
import pytest

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.test_data_loader import load_test_cases

pytestmark = [pytest.mark.login, pytest.mark.data_driven, pytest.mark.regression]

LOGIN_CASES = load_test_cases(
    "login_data.json",
    required_keys=(
        "test_case_id",
        "description",
        "username",
        "password",
        "expected_outcome",
        "expected_error",
    ),
)
LOGIN_CASE_IDS = [
    f"{case['test_case_id']}-{case['description']}" for case in LOGIN_CASES
]


@pytest.mark.parametrize("case", LOGIN_CASES, ids=LOGIN_CASE_IDS)
def test_login_data_driven(
    page: Page,
    base_url: str,
    case: dict[str, Any],
) -> None:
    """Execute parameterized login scenarios from data/login_data.json."""
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(case["username"], case["password"])

    inventory_page = InventoryPage(page)
    outcome = case["expected_outcome"]

    if outcome == "success":
        expect(login_page.error_message).to_be_hidden()
        expect(page).to_have_url(f"{base_url}inventory.html")
        expect(inventory_page.page_heading).to_have_text("Products")
        expect(inventory_page.inventory_container).to_be_visible()
    elif outcome == "failure":
        expected_error = case["expected_error"]
        assert expected_error, (
            f"{case['test_case_id']} must define expected_error for failure outcome."
        )
        expect(login_page.error_message).to_be_visible()
        expect(login_page.error_message).to_have_text(expected_error)
        expect(page).to_have_url(base_url)
        expect(inventory_page.inventory_container).to_have_count(0)
    else:
        pytest.fail(
            f"Unsupported expected_outcome '{outcome}' in {case['test_case_id']}."
        )
