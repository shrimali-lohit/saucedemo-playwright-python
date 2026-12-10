"""Page Object Model package for the SauceDemo automation framework."""

from pages.base_page import BasePage
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

__all__ = ["BasePage", "CartPage", "CheckoutPage", "InventoryPage", "LoginPage"]
