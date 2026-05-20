from playwright.sync_api import Page, expect


class MiniCart:
    def __init__(self, page: Page):
        self.page = page

        self.view_basket_button = page.get_by_role("button", name="View Basket")
        self.cart_drawer = page.locator("[data-test-selector='cart-drawer']")
        self.basket_total = page.locator("[data-test-selector='basket-total-value']")
        self.delivery_value = page.locator("[data-test-selector='delivery-value']")
        self.small_basket_fee = page.locator("[data-test-selector='small-basket-charge-value']")
        self.checkout_button = page.locator("[data-test-selector='checkout-securely-button']").first

    def open(self):
        self.view_basket_button.click()
        self.cart_drawer.wait_for(state="visible")

    def open_if_closed(self):
        if not self.cart_drawer.is_visible():
            self.open()

    def verify_product(self, name, unit_price, qty):
        self.open_if_closed()
        product_row = self.cart_drawer.locator("div").filter(
            has=self.page.locator("[data-test-selector='cart-item-name']", has_text=name)
        ).filter(
            has=self.page.locator("[data-test-selector='cart-quantity-value']")
        ).last

        expect(product_row.locator("[data-test-selector='cart-quantity-value']")).to_have_text(str(qty))

        actual_price_text = product_row.locator("[data-test-selector='cart-list-item-price']").inner_text()
        actual = self.parse_price(actual_price_text)
        expected = round(unit_price * qty, 2)
        assert round(actual, 2) == expected, \
            f"Price for '{name}': expected £{expected}, cart shows £{actual}"
    
    def capture_charges(self) -> dict:
        self.open_if_closed()

        self.cart_drawer.locator("[data-test-selector='cart-drawer-basket-total']").click()

        basket_total = self.cart_drawer.locator("[data-test-selector='basket-total-value']")
        basket_total.first.wait_for(state="visible", timeout=10_000)
        
        total = self.parse_price(basket_total.first.inner_text())

        delivery_text = self.cart_drawer.locator("[data-test-selector='delivery-value']").first.inner_text().strip().upper()
        delivery = 0.0 if "FREE" in delivery_text else self.parse_price(delivery_text)

        small_basket_fee_locator = self.cart_drawer.locator("[data-test-selector='small-basket-charge-value']")
        small_basket_fee = self.parse_price(small_basket_fee_locator.first.inner_text()) if small_basket_fee_locator.count() > 0 else 0.0

        return {"basket_total": total, "delivery": delivery, "small_basket_fee": small_basket_fee}

    def proceed_to_checkout(self):
        self.open_if_closed()
        self.checkout_button.click()

    def parse_price(self, text):
        text = text.strip()
        if text.lower().endswith("p"):
            return round(int(text[:-1].strip()) / 100, 2)
        return float(text.replace("£", "").replace(",", "").strip())