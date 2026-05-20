from dotenv import load_dotenv
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.product_listing_page import ProductListingPage
from pages.checkout_page import CheckoutPage
from components.nav_bar import NavBar
from components.mini_cart import MiniCart
import os
import pytest

load_dotenv()

os.environ["ICELAND_USERNAME"]
os.environ["ICELAND_PASSWORD"]

@pytest.fixture
def credentials():
    return {
        "username": os.environ["ICELAND_USERNAME"],
        "password": os.environ["ICELAND_PASSWORD"],
    }

@pytest.fixture
def home_page(page):
    return HomePage(page)

@pytest.fixture
def login_page(page):
    return LoginPage(page)

@pytest.fixture
def product_listing_page(page):
    return ProductListingPage(page)

@pytest.fixture
def checkout_page(page):
    return CheckoutPage(page)

@pytest.fixture
def nav_bar(page):
    return NavBar(page)

@pytest.fixture
def mini_cart(page):
    return MiniCart(page)

@pytest.fixture
def added_products():
    return {}

@pytest.fixture
def captured_charges():
    return {}

@pytest.fixture(autouse=True)
def clean_basket_after_test(page, base_url):
    yield
    CheckoutPage(page).clear_basket(base_url)