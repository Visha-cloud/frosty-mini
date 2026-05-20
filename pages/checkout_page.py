from playwright.sync_api import Page, expect, TimeoutError as PlaywrightTimeoutError


class CheckoutPage:
    def __init__(self, page: Page):
        self.page = page
        self.basket_total = page.locator("[data-test-selector='basket-total-value']")
        self.delivery_value = page.locator("[data-test-selector='delivery-value']")
        self.small_basket_fee = page.locator("[data-test-selector='small-basket-charge-value']")
        self.order_total = page.locator("[data-test-selector='order-total-value']")
        self.remove_item_buttons = page.locator("[data-test-selector='remove-icon']")
        self.empty_basket_message = page.locator("[data-test-selector='empty-basket-message']")

    def open(self, base_url: str):
        self.page.goto(f"{base_url.rstrip('/')}/basket")

    def wait_for_loaded(self):
        self.basket_total.first.wait_for()

    def clear_basket(self, base_url):
        self.open(base_url)
        try:
            self.remove_item_buttons.first.wait_for(timeout=5000)
        except PlaywrightTimeoutError:
            return
        while True:
            count = self.remove_item_buttons.count()
            if count == 0:
                break
            self.remove_item_buttons.first.click()
            expect(self.remove_item_buttons).to_have_count(count - 1)

    def verify_charges_match(self, captured: dict):
        self.wait_for_loaded()

        delivery_text = self.delivery_value.first.inner_text().strip().upper()
        page_delivery = 0.0 if "FREE" in delivery_text else self.parse_price(delivery_text)

        if self.small_basket_fee.count() > 0:
            page_small_basket_fee = self.parse_price(self.small_basket_fee.first.inner_text())
        else:
            page_small_basket_fee = 0.0

        assert round(page_delivery, 2) == round(captured["delivery"], 2), \
            f"Delivery mismatch: captured £{captured['delivery']:.2f}, " \
            f"checkout shows £{page_delivery:.2f}"

        assert round(page_small_basket_fee, 2) == round(captured["small_basket_fee"], 2), \
            f"Small basket fee mismatch: captured £{captured['small_basket_fee']:.2f}, " \
            f"checkout shows £{page_small_basket_fee:.2f}"

    def parse_price(self, text):
        return float(text.replace("£", "").replace(",", "").strip())