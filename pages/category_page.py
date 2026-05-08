import re
import random
from pages.base_page import BasePage


class CategoryPage(BasePage):

    SORT_DROPDOWN = "select"
    PRODUCT_CARDS = "li, article, div[data-product-id], div[class*='product']"
    PRODUCT_NAME = "h2, h3, a[href*='/p/'], [data-test='product-title']"
    PRODUCT_PRICE = "text=/£\\d+(\\.\\d{2})?/"
    ADD_BUTTON = "button:has-text('Add'), button:has-text('Add to basket'), button:has-text('Quick add')"
    MINI_CART_BUTTON = "[aria-label*='basket'], [aria-label*='cart'], [data-test='mini-cart-button']"
    CATEGORY_LINKS = "a[href*='/frozen'], a[href*='/offers'], a[href*='/price-cuts'], a[href*='/big-brands-low-prices']"

    def select_random_category(self):
        categories = self.page.locator(self.CATEGORY_LINKS)
        count = categories.count()

        if count == 0:
            raise AssertionError("No category links found. Check CATEGORY_LINKS locator.")

        random_index = random.randint(0, count - 1)
        categories.nth(random_index).click()
        self.page.wait_for_load_state("networkidle")

    def sort_by_price_low_to_high(self):
        dropdown = self.page.locator(self.SORT_DROPDOWN).first
        dropdown.wait_for(state="visible", timeout=10000)
        dropdown.select_option(label="Price: Low to High")
        self.page.wait_for_load_state("networkidle")

    def add_products_until_total_exceeds(self, minimum_total=25):
        products = self.page.locator(self.PRODUCT_CARDS)
        count = products.count()

        if count == 0:
            raise AssertionError("No product cards found on category page.")

        added_products = []
        running_total = 0.0

        for index in range(count):
            product = products.nth(index)

            try:
                name = product.locator(self.PRODUCT_NAME).first.inner_text().strip()
                price_text = product.locator(self.PRODUCT_PRICE).first.inner_text().strip()
                price = float(re.sub(r"[^0-9.]", "", price_text))

                add_btn = product.locator(self.ADD_BUTTON).first
                try:
                    add_btn.wait_for(state="visible", timeout=3000)
                except Exception:
                    continue

                add_btn.click()
                self.wait(1500)

                added_products.append({
                    "name": name,
                    "price": price,
                    "qty": 1
                })
                running_total += price

                if running_total > minimum_total:
                    break

            except Exception:
                continue

        if not added_products:
            raise AssertionError("No products were added to the basket.")

        return added_products, running_total

    def open_mini_cart(self):
        cart_button = self.page.locator(self.MINI_CART_BUTTON).first
        cart_button.wait_for(state="visible", timeout=10000)
        cart_button.click()
        self.wait(3000)