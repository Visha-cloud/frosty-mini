from playwright.sync_api import Page, expect
import random
import re

class ProductListingPage:
    def __init__(self, page: Page):
        self.page = page


        self.sort_select = page.locator("[data-test-selector='sorting-select-field']")
        self.basket_total_locator = page.locator(
            "[data-test-selector='view-basket'] [data-test-selector='basket-total-amount']"
        )

    def sort_by_price_ascending(self):
        self.sort_select.select_option(label="Price: Low to High")

    def add_random_product(self):
        self._close_cart_drawer_if_open()

        available_products = self.page.locator("[data-test-selector='product-list-item']").filter(has=self.page.locator(
        "[data-test-selector='add-to-basket-button'], [data-test-selector='increase-quantity-button']"))
        available_products.first.wait_for()

        selected_product = random.choice(available_products.all())

        name = selected_product.locator("[data-test-selector='product-list-item-name']").inner_text().strip()
        price_string = selected_product.locator("[data-test-selector='product-tile-price']").inner_text().strip()
        price = self.parse_price(price_string)

        add_to_basket_button = selected_product.locator("[data-test-selector='add-to-basket-button']")
        increase_quantity_button = selected_product.locator("[data-test-selector='increase-quantity-button']")
        with self.page.expect_response("**/Basket-updateBasketItemQuantity*"):
            add_to_basket_button.or_(increase_quantity_button).click()
        return name, price
    
    def parse_price(self, text):
        text = text.strip()
        if text.lower().endswith("p"):
            return round(int(text[:-1].strip()) / 100, 2)
        return float(text.replace("£", "").replace(",", "").strip())

    def get_basket_total(self) -> float:
        text = self.basket_total_locator.text_content().strip()
        return self.parse_price(text)

    def add_random_products_until_threshold(self, threshold, added_products):
        previous_total = self.get_basket_total() if self.basket_total_locator.count() else 0.0
        while previous_total <= threshold:
            name, price = self.add_random_product()
            new_total = self.get_basket_total()
            if name in added_products:
                added_products[name]["qty"] += 1
            else:
                added_products[name] = {"price": price, "qty": 1}
            previous_total = new_total

    def _close_cart_drawer_if_open(self):
        cart_drawer = self.page.locator("[data-test-selector='cart-drawer']")
        if cart_drawer.is_visible():
            cart_drawer.locator("[data-test-selector='close-nav-mobile']").click()
            cart_drawer.wait_for(state="hidden")

    def verify_basket_total_exceeds_threshold(self, threshold):
        total = self.get_basket_total()
        assert total > threshold, f"Expected basket total to be above £{threshold}, got £{total}"