import os
from dotenv import load_dotenv
from pytest_bdd import scenario, given, when, then

from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.category_page import CategoryPage
from pages.basket_page import BasketPage
from pages.checkout_page import CheckoutPage

load_dotenv()


@scenario("../feature_files/checkout.feature", "User validates basket and checkout charges")
def test_checkout():
    pass


@given('the user opens the Iceland website')
def open_website(page, base_url):
    page.goto(base_url)


@when('the user accepts cookies')
def accept_cookies(page):
    HomePage(page).accept_cookies()


@when('the user signs in with valid credentials')
def sign_in(page):
    home = HomePage(page)
    login = LoginPage(page)

    email = os.getenv("ICELAND_EMAIL")
    password = os.getenv("ICELAND_PASSWORD")

    assert email, "ICELAND_EMAIL is not set."
    assert password, "ICELAND_PASSWORD is not set."

    home.open_sign_in()
    login.login(email, password)


@when('the user books a delivery slot using postcode')
def book_slot(page):
    HomePage(page).book_delivery_with_postcode("CH4 0FZ")


@when('the user selects a random category')
def select_category(page):
    page.goto("https://www.iceland.co.uk/fresh/fresh-meat-and-chicken/lamb")
    home = HomePage(page)
    home.open_groceries()
    home.open_fresh()
    home.open_meat_and_chicken()
    home.open_lamb()


@when('the user sorts products by price')
def sort_products(page):
    CategoryPage(page).sort_by_price_low_to_high()


@when('the user adds products until basket total exceeds 25 pounds')
def add_products(page):
    category = CategoryPage(page)
    products, total = category.add_products_until_total_exceeds(25)

    assert products, "No products were added to the basket."
    assert total > 25, f"Basket total did not exceed £25. Actual total: {total}"

    page.added_products = products
    page.running_total = total


@when('the user opens the mini cart')
def open_cart(page):
    CategoryPage(page).open_mini_cart()


@then('the mini cart should match the added products')
def validate_products(page):
    BasketPage(page).validate_products(page.added_products)


@when('the user captures basket charges')
def capture_charges(page):
    basket = BasketPage(page)
    page.basket_summary = basket.get_basket_summary()


@when('the user proceeds to checkout')
def checkout(page):
    BasketPage(page).proceed_to_checkout()


@then('delivery charge and small basket fee should be correct')
def validate_checkout(page):
    CheckoutPage(page).validate_charges(page.basket_summary)