from playwright.sync_api import Page, expect


class ShoppingPage:
    # Keep a record of the products added to the basket for later verification.
    added_products = []

    # Capture basket totals and fees to compare later during checkout.
    captured_total = 0.0
    captured_delivery = 0.0
    captured_sbf = 0.0  # Small Basket Fee

    def __init__(self, page: Page):
        self.page = page

    def navigate_to_random_category(self):
        # Navigate to the promotional offers category for product selection.
        self.page.locator("[data-test-selector='menu-item-button']").filter(
            has_text="Offers"
        ).click()

    def sort_product_listing_by_price(self):
        # Sort the product listing by ascending price to choose lower-cost items first.
        self.page.locator("#sorting-select-field").select_option(
            "r1_iceuk_production__products__price_asc"
        )

    def add_random_product_to_basket_until_total_above_25(self):
        # Randomly add products until the basket total exceeds £25.
        import random
        current_total = 0.0
        while current_total <= 25.00:
            # Filter for cards that actually have an ADD or PLUS button to avoid "Out of Stock" crashes
            clickable_cards_locator = self.page.locator(
                "[data-test-selector='product-list-item']"
            ).filter(
                has=self.page.locator(
                    "[data-test-selector='add-to-basket-button'], [data-test-selector='increase-quantity-button']"
                )
            )
            clickable_cards_locator.first.wait_for()
            all_cards = clickable_cards_locator.all()
            random_card = random.choice(all_cards)
            name = (
                random_card.locator("[data-test-selector='product-list-item-name']")
                .inner_text()
                .strip()
            )
            price_text = (
                random_card.locator("[data-test-selector='product-tile-price']")
                .inner_text()
                .strip()
            )
            # Check if we already added this item to group quantities together, matching cart behavior
            existing_item = next(
                (item for item in self.added_products if item["name"] == name), None
            )
            if existing_item:
                existing_item["qty"] += 1
            else:
                self.added_products.append(
                    {"name": name, "price": price_text, "qty": 1}
                )
            add_btn = random_card.locator("[data-test-selector='add-to-basket-button']")
            plus_btn = random_card.locator(
                "[data-test-selector='increase-quantity-button']"
            )
            add_btn.or_(plus_btn).click(timeout=5000)
            self.page.wait_for_timeout(1500)
            self.page.keyboard.press("Escape")
            total_text = self.page.locator(
                "[data-test-selector='basket-total-amount']"
            ).first.inner_text()
            current_total = float(total_text.replace("£", "").replace(",", "").strip())
            print(f"Current Total: £{current_total:.2f} | Last Added: {name}")

    def open_mini_cart(self):
        # Open the mini cart drawer by clicking the visible basket total.
        self.page.locator("[data-test-selector='basket-total-amount']:visible").click()
        self.page.wait_for_timeout(1000)

    def verify_basket_contents(self):
        # Verify the basket contains each previously added product with the correct details.
        for item in ShoppingPage.added_products:
            expect(self.page.get_by_text(item["name"]).first).to_be_visible()
            expect(self.page.get_by_text(item["price"]).first).to_be_visible()
            item_container = (
                self.page.locator("div")
                .filter(has_text=item["name"])
                .filter(
                    has=self.page.locator("[data-test-selector='cart-quantity-value']")
                )
                .last
            )
            expect(
                item_container.locator("[data-test-selector='cart-quantity-value']")
            ).to_have_text(str(item["qty"]))
            print(
                f"✅ Verified: {item['qty']}x {item['name']} ({item['price']}) is in the basket!"
            )

    def capture_basket_charges(self):
        # Expand the basket summary and capture the current fees for later comparison.
        self.page.locator(
            "[data-test-selector='chevron-down-nav-mobile']:visible"
        ).first.click(force=True)
        self.page.wait_for_timeout(500)
        total_text = self.page.locator(
            "[data-test-selector='basket-total-amount']:visible"
        ).last.inner_text()
        ShoppingPage.captured_total = float(
            total_text.replace("£", "").replace(",", "").strip()
        )
        del_text = (
            self.page.locator("[data-test-selector='delivery-value']:visible")
            .first.inner_text()
            .strip()
            .upper()
        )
        if "FREE" in del_text:
            ShoppingPage.captured_delivery = 0.0
        else:
            ShoppingPage.captured_delivery = float(del_text.replace("£", "").strip())
        # Use .count() > 0 instead of is_visible() to bypass Playwright Strict Mode 
        # because Iceland renders multiple hidden SBF elements on the page.
        sbf_locator = self.page.locator(
            "[data-test-selector='small-basket-charge-value']:visible"
        )
        if sbf_locator.count() > 0:
            sbf_text = sbf_locator.first.inner_text().strip()
            ShoppingPage.captured_sbf = float(sbf_text.replace("£", "").strip())
        else:
            ShoppingPage.captured_sbf = 0.0
        print(
            f"💰 Captured -> Total: £{ShoppingPage.captured_total} | Delivery: £{ShoppingPage.captured_delivery} | SBF: £{ShoppingPage.captured_sbf}"
        )

    def proceed_to_checkout(self):
        # Proceed through checkout, skipping any upsell pages until the summary page appears.
        self.page.locator(
            "[data-test-selector='checkout-securely-button']:visible"
        ).first.click()
        for i in range(5):
            # Wait for the browser URL to actually change to prevent Race Conditions 
            # where Playwright checks the page before the redirect starts.
            self.page.wait_for_function(
                "() => window.location.href.includes('BeforeYouGo') || window.location.href.includes('summary')",
                timeout=15000,
            )
            if "BeforeYouGo" in self.page.url:
                print(f"🛑 Upsell page {i+1} detected. Bypassing...")
                self.page.locator(
                    "[data-test-selector='continue-checkout']"
                ).first.click()
                self.page.wait_for_timeout(1500)
            else:
                print("✨ No more upsells. Reached the summary page.")
                break
        self.page.wait_for_url("**/checkout/summary", timeout=15000)

    def verify_charges_in_shopping_basket(self):
        # Compare the checkout page delivery and small basket fee values to the previously captured values.
        del_text = (
            self.page.locator("[data-test-selector='delivery-value']:visible")
            .first.inner_text()
            .strip()
            .upper()
        )
        page_delivery = (
            0.0 if "FREE" in del_text else float(del_text.replace("£", "").strip())
        )
        assert (
            page_delivery == ShoppingPage.captured_delivery
        ), f"Delivery Mismatch! Expected £{ShoppingPage.captured_delivery}, saw £{page_delivery}"
        sbf_locator = self.page.locator(
            "[data-test-selector='small-basket-charge-value']:visible"
        )
        page_sbf = (
            float(sbf_locator.first.inner_text().replace("£", "").strip())
            if sbf_locator.count() > 0
            else 0.0
        )
        assert (
            page_sbf == ShoppingPage.captured_sbf
        ), f"SBF Mismatch! Expected £{ShoppingPage.captured_sbf}, saw £{page_sbf}"
        print("✅ SUCCESS! Final fees perfectly match the mini-cart!")
