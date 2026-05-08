import re
from pages.base_page import BasePage


class BasketPage(BasePage):

    MINI_CART_PRODUCTS = "li, div[class*='mini-cart'], div[class*='basket-item'], article"
    PRODUCT_NAME = "h2, h3, .product-name, a"
    PRODUCT_PRICE = "text=/£\\d+(\\.\\d{2})?/"
    PRODUCT_QTY = "input, select, [class*='qty'], [class*='quantity']"

    BASKET_TOTAL = "[data-test='basket-total'], [data-test-selector='basket-total'], text=/Basket total/i"
    DELIVERY_CHARGE = "[data-test='delivery-charge'], [data-test-selector='delivery-charge'], text=/delivery/i"
    SMALL_BASKET_FEE = "[data-test='small-basket-fee'], [data-test-selector='small-basket-fee'], text=/small basket/i"

    CHECKOUT_BUTTON = "[data-test-selector='checkout-button'], button:has-text('Checkout')"

    def _extract_price(self, text):
        match = re.search(r"\d+(?:\.\d{1,2})?", text.replace(",", ""))
        if not match:
            raise AssertionError(f"Could not extract price from text: {text}")
        return float(match.group())

    def validate_products(self, expected_products):
        products = self.page.locator(self.MINI_CART_PRODUCTS)
        count = products.count()

        assert count > 0, "No mini cart products found."

        for expected in expected_products:
            matched = False

            for index in range(count):
                product = products.nth(index)
                block_text = product.inner_text().strip()

                if expected["name"].lower() in block_text.lower():
                    price = self._extract_price(block_text)
                    assert abs(price - expected["price"]) < 0.01, (
                        f"Price mismatch for {expected['name']}. "
                        f"Expected {expected['price']}, found {price}"
                    )
                    matched = True
                    break

            assert matched, f"Expected product not found in mini cart: {expected['name']}"

    def get_price_value(self, locator):
        text = self.page.locator(locator).first.inner_text().strip()
        return self._extract_price(text)

    def get_basket_summary(self):
        return {
            "basket_total": self.get_price_value(self.BASKET_TOTAL),
            "delivery_charge": self.get_price_value(self.DELIVERY_CHARGE),
            "small_basket_fee": self.get_price_value(self.SMALL_BASKET_FEE)
        }

    def proceed_to_checkout(self):
        button = self.page.locator(self.CHECKOUT_BUTTON).first
        button.wait_for(state="visible", timeout=10000)
        assert button.is_enabled(), "Checkout button is disabled."
        button.click()
        self.wait(5000)