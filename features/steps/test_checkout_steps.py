import pytest
from pytest_bdd import given, when, then, scenarios
from playwright.sync_api import Page

scenarios("../feature_files/checkout.feature")

# Call page object methods here; do not implement them in step definitions.
# All methods must be implemented in the page object python classes. (eg. home_page.py)

@given("I open the home page")
def open_home_page():
    # Call appropriate method from page class
    pass


@given("I accept cookies")
def accept_cookies():
    # Call appropriate method from page class
    pass


@when("I click on the sign in button")
def click_sign_in_button():
    # Call appropriate method from page class
    pass


@when("I login with valid credentials")
def login_with_valid_credentials():
    # Call appropriate method from page class
    pass


@when("I click on the Book a Delivery button")
def click_book_delivery_button():
    # Call appropriate method from page class
    pass


@when("I enter the postcode")
def enter_postcode():
    # Call appropriate method from page class
    pass


@then("I should see the postcode success message")
def verify_postcode_success_message():
    # Call appropriate method from page class
    pass


@when("I click on the Continue button")
def click_continue_button():
    # Call appropriate method from page class
    pass


@when("I select a random category")
def select_random_category():
    # Call appropriate method from page class
    pass


@when("I sort the product listing by price order")
def sort_product_listing_by_price():
    # Call appropriate method from page class
    pass


@when("I add a random product to the basket until the basket total is above £25")
def add_random_product_to_basket():
    # Call appropriate method from page class
    pass


@then("I should see the product added to the basket")
def verify_product_added_to_basket():
    # Call appropriate method from page class
    pass


@then("the product name, price and quantity should be correct in the basket")
def verify_product_details_in_basket():
    # Call appropriate method from page class
    pass


@when("I capture the basket total, delivery charge, small basket fee")
def capture_basket_charges():
    # Call appropriate method from page class
    pass


@when("I proceed to checkout")
def proceed_to_checkout():
    # Call appropriate method from page class
    pass


@then("the delivery charge and small basket fee should be correct in the shopping basket page")
def verify_charges_in_shopping_basket():
    # Call appropriate method from page class
    pass
