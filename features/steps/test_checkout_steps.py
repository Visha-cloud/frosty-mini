import pytest
from pytest_bdd import given, when, then, scenarios
from playwright.sync_api import Page
from pytest_playwright.pytest_playwright import page
from pages.home_page import HomePage
from pages.shopping_page import ShoppingPage

scenarios("../feature_files/checkout.feature")

# Call page object methods here; do not implement them in step definitions.
# All methods must be implemented in the page object python classes. (eg. home_page.py)

@given("I open the home page")
def open_home_page(page: Page):
    # Call appropriate method from page class
    home = HomePage(page)
    home.navigate()

@given("I accept cookies")
def accept_cookies(page: Page):
    home = HomePage(page)
    home.accept_cookies()


@when("I click on the sign in button")
def click_sign_in_button(page: Page):
    home = HomePage(page)
    home.click_sign_in_button()


@when("I login with valid credentials")
def login_with_valid_credentials(page: Page):
    home = HomePage(page)
    home.login_with_valid_credentials()


@when("I click on the Book a Delivery button")
def click_book_delivery_button(page: Page):
    home = HomePage(page)
    home.click_book_delivery_button()


@when("I enter the postcode")
def enter_postcode(page: Page):
    home = HomePage(page)
    home.enter_postcode()


@then("I should see the postcode success message")
def verify_postcode_success_message(page: Page):
    home = HomePage(page)
    home.verify_postcode_success_message()


@when("I click on the Continue button")
def click_continue_button(page: Page):
    home = HomePage(page)
    home.click_continue_button()


@when("I select a random category")
def select_random_category(page: Page):
    shop = ShoppingPage(page)
    shop.navigate_to_random_category()


@when("I sort the product listing by price order")
def sort_product_listing_by_price(page: Page):
    shop = ShoppingPage(page)
    shop.sort_product_listing_by_price()


@when("I add a random product to the basket until the basket total is above £25")
def add_random_product_to_basket(page: Page, context):
    shop = ShoppingPage(page)
    shop.add_random_product_to_basket_until_total_above_25()


@then("I should see the product added to the basket")
def verify_product_added_to_basket(page: Page):
    shop = ShoppingPage(page)
    shop.open_mini_cart()


@then("the product name, price and quantity should be correct in the basket")
def verify_product_details_in_basket(page: Page, context):
    shop = ShoppingPage(page)
    shop.verify_basket_contents()


@when("I capture the basket total, delivery charge, small basket fee")
def capture_basket_charges(page: Page):
    shop = ShoppingPage(page)
    shop.capture_basket_charges()


@when("I proceed to checkout")
def proceed_to_checkout(page: Page):
    shop = ShoppingPage(page)
    shop.proceed_to_checkout()


@then("the delivery charge and small basket fee should be correct in the shopping basket page")
def verify_charges_in_shopping_basket(page: Page):
    shop = ShoppingPage(page)
    shop.verify_charges_in_shopping_basket()