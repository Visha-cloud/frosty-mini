from pytest_bdd import given, when, then, scenarios

scenarios("../feature_files/checkout.feature")

POSTCODE = "LS9 6JP"
PRODUCT_CATEGORIES = ["Offers", "£1 or Less", "Essentials", "Kids Essentials", "Summer"]
BASKET_THRESHOLD = 25

@given("I open the home page")
def open_home_page(home_page, base_url):
    home_page.open(base_url)


@given("I accept cookies")
def accept_cookies(home_page):
    home_page.accept_cookies_if_present()


@when("I click on the sign in button")
def click_sign_in_button(home_page):
    home_page.click_sign_in()


@when("I login with valid credentials")
def login_with_valid_credentials(login_page, credentials):
    login_page.login(credentials["username"], credentials["password"])


@when("I click on the Book a Delivery button")
def click_book_delivery_button(home_page):
    home_page.click_book_delivery()


@when("I enter the postcode")
def enter_postcode(home_page):
    home_page.enter_postcode(POSTCODE)


@then("I should see the postcode success message")
def verify_postcode_success_message(home_page):
    home_page.verify_postcode(POSTCODE)


@when("I click on the Continue button")
def click_continue_button(home_page):
    home_page.click_continue()


@when("I select a random category")
def select_random_category(nav_bar):
    nav_bar.select_random_category(PRODUCT_CATEGORIES)


@when("I sort the product listing by price order")
def sort_product_listing_by_price(product_listing_page):
    product_listing_page.sort_by_price_ascending()


@when("I add a random product to the basket until the basket total is above £25")
def add_random_product_to_basket(product_listing_page, added_products):
    product_listing_page.add_random_products_until_threshold(BASKET_THRESHOLD, added_products)


@then("I should see the product added to the basket")
def verify_product_added_to_basket(product_listing_page):
    product_listing_page.verify_basket_total_exceeds_threshold(BASKET_THRESHOLD)


@then("the product name, price and quantity should be correct in the basket")
def verify_product_details_in_basket(mini_cart, added_products):
    for name, details in added_products.items():
            mini_cart.verify_product(name, details["price"], details["qty"])

@when("I capture the basket total, delivery charge, small basket fee")
def capture_basket_charges(mini_cart, captured_charges):
    charges = mini_cart.capture_charges()
    captured_charges.update(charges)

@when("I proceed to checkout")
def proceed_to_checkout(mini_cart):
    mini_cart.proceed_to_checkout()


@then("the delivery charge and small basket fee should be correct in the shopping basket page")
def verify_charges_in_shopping_basket(checkout_page, captured_charges):
    checkout_page.verify_charges_match(captured_charges)