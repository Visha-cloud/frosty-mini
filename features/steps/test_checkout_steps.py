from pytest_bdd import given, when, then, scenarios

scenarios("../feature_files/checkout.feature")


@given("I open the home page")
def open_home_page(home_page):
    home_page.open()


@given("I accept cookies")
def accept_cookies(home_page):
    home_page.accept_cookies()


@when("I click on the sign in button")
def click_sign_in_button(home_page):
    home_page.click_sign_in()


@when("I login with valid credentials")
def login_with_valid_credentials(login_page):
    login_page.login()
    login_page.verify_login_success()


@when("I click on the Book a Delivery button")
def click_book_delivery_button(home_page):
    home_page.click_book_delivery()


@when("I enter the postcode")
def enter_postcode(home_page):
    home_page.enter_postcode()


@then("I should see the postcode success message")
def verify_postcode_success_message(home_page):
    home_page.verify_postcode_success()


@when("I click on the Continue button")
def click_continue_button(home_page):
    home_page.click_continue()


@when("I select a random category")
def select_random_category(product_page):
    product_page.select_random_category()


@when("I sort the product listing by price order")
def sort_product_listing_by_price(product_page):
    product_page.sort_by_price()


@when("I add a random product to the basket until the basket total is above £25")
def add_random_product_to_basket(product_page, context_store, test_data: dict):
    product_page.add_products_until_total_exceeds(test_data["threshold"])
    context_store["added_products"] = product_page.added_products


@then("I should see the product added to the basket")
def verify_product_added_to_basket(basket_page, test_data: dict):
    basket_page.verify_mini_cart_has_products(test_data["threshold"])


@then("the product name, price and quantity should be correct in the basket")
def verify_product_details_in_basket(basket_page, context_store):
    basket_page.verify_product_details(
        context_store.get("added_products")
    )


@then("I capture the basket total, delivery charge, small basket fee")
def capture_basket_charges(basket_page, context_store):
    context_store["charges"] = basket_page.capture_charges()


@when("I proceed to checkout")
def proceed_to_checkout(basket_page):
    basket_page.proceed_to_checkout()


@then("the delivery charge and small basket fee should be correct in the shopping basket page")
def verify_charges_in_shopping_basket(basket_page, context_store):
    charges = context_store.get("charges", {})
    basket_page.verify_charges_on_basket_page(
        expected_delivery=charges.get("delivery"),
        expected_small_basket=charges.get("small_basket_fee"),
    )