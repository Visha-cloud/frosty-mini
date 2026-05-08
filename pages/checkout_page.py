import re
from math import isclose
from pages.base_page import BasePage


class CheckoutPage(BasePage):
    DELIVERY_CHARGE = "[data-test='delivery-charge']:visible, [data-test-selector='delivery-charge']:visible"
    SMALL_BASKET_FEE = "[data-test='small-basket-fee']:visible, [data-test-selector='small-basket-fee']:visible"

    def get_price(self, locator):
        text = self.page.locator(locator).first.inner_text().strip()

        if "free" in text.lower():
            return 0.0

        match = re.search(r"\d+(?:\.\d{1,2})?", text.replace(",", ""))
        if not match:
            raise AssertionError(f"Could not extract price from text: {text}")

        return float(match.group())

    def sort_by_price_low_to_high(self):
        try:
          dropdown = self.page.locator("select").first
          if dropdown.is_visible():
            dropdown.select_option(label="Price Low to High")
            self.wait(2000)
        except Exception:
         pass

    def validate_charges(self, basket_summary):
        checkout_delivery_charge = self.get_price(self.DELIVERY_CHARGE)
        checkout_small_basket_fee = self.get_price(self.SMALL_BASKET_FEE)

        assert isclose(checkout_delivery_charge, basket_summary["delivery_charge"], abs_tol=0.01)
        assert isclose(checkout_small_basket_fee, basket_summary["small_basket_fee"], abs_tol=0.01)