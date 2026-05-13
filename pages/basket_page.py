from __future__ import annotations

import logging

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

from utils.helpers import parse_price

log = logging.getLogger(__name__)


class _CartRow:
    """Holds the three locators for a single cart row."""
    def __init__(self, name_el, price_el, qty_el) -> None:
        self.name_el  = name_el
        self.price_el = price_el
        self.qty_el   = qty_el


class BasketPage:
    def __init__(self, page: Page, base_url: str) -> None:
        self.page    = page
        self.base_url = base_url

        self.captured_basket_total = 0.0
        self.captured_delivery     = 0.0
        self.captured_small_basket = 0.0

        # ── Header basket (always visible) ─────────────────────────────────
        self.view_basket_btn     = page.locator(
            "[data-test-selector='view-basket']"
        )
        self.header_basket_total = page.locator(
            "[data-test-selector='view-basket'] "
            "[data-test-selector='basket-total-amount']"
        )

        # ── Cart drawer locators ────────────────────────────────────────────
        self.cart_drawer       = page.locator(
            "[data-test-selector='cart-drawer']"
        )
        self.close_drawer_btn  = page.locator(
            "[data-test-selector='close-nav-mobile']"
        ).first
        self.cart_item_name    = page.locator(
            "[data-test-selector='cart-item-name']"
        )
        self.basket_total      = page.locator(
            "[data-test-selector='cart-drawer-basket-total']"
        )
        self.delivery_value    = page.locator(
            "[data-test-selector='delivery-value']"
        ).first
        self.small_basket_fee  = page.locator(
            "[data-test-selector='small-basket-charge-value']"
        ).first
        self.checkout_btn      = page.locator(
            "[data-test-selector='checkout-securely-button']"
        )
        self.header_checkout_btn = page.locator(
            "[data-test-selector='checkout-button']"
        )

        # ── Cart row selector strings ───────────────────────────────────────
        self._row_name_sel  = "[data-test-selector='cart-item-name']"
        self._row_price_sel = "[data-test-selector='cart-list-item-price']"
        self._row_qty_sel   = "[data-test-selector='cart-quantity-value']"

        # ── Basket page locators ────────────────────────────────────────────
        self.shopping_product_list = page.locator(
            "[data-test-selector='shopping-product-list']"
        )
        self.remove_icon = page.locator(
            "[data-test-selector='remove-icon']"
        )

    # ── Private helpers ──────────────────────────────────────────────────────

    def _open_cart_drawer(self) -> None:
        """Open the cart drawer. No-op if already visible."""
        if not self.cart_drawer.is_visible():
            self.view_basket_btn.click()
            self.cart_drawer.wait_for(state="visible", timeout=5_000)
            self.page.wait_for_timeout(500)

    def _close_cart_drawer(self) -> None:
        """Close the cart drawer if it is open."""
        try:
            if self.cart_drawer.is_visible():
                log.info("Cart drawer is open — closing it")
                self.close_drawer_btn.click()
                self.cart_drawer.wait_for(state="hidden")
                log.info("Cart drawer closed ✅")
        except Exception as e:
            log.warning("Could not close cart drawer: %s", e)

    def _find_cart_row(self, name: str) -> _CartRow:
        """Find a cart row by product name and return its locators.

        Raises:
            AssertionError: If the product is not found in the drawer.
        """
        all_name_els = self.page.locator(self._row_name_sel)
        for i in range(all_name_els.count()):
            name_el     = all_name_els.nth(i)
            drawer_text = name_el.inner_text().strip()
            if drawer_text in name or name in drawer_text:
                return _CartRow(
                    name_el  = name_el,
                    price_el = self.page.locator(self._row_price_sel).nth(i),
                    qty_el   = self.page.locator(self._row_qty_sel).nth(i),
                )
        raise AssertionError(f"Product '{name}' not found in cart drawer!")

    # ── Total helpers ────────────────────────────────────────────────────────

    def get_basket_total(self, silent: bool = False) -> float:
        """Return the basket total from the header."""
        text = self.header_basket_total.inner_text()
        if not silent:
            log.info("Basket total: '%s'", text)
        return parse_price(text)

    def get_drawer_basket_total(self) -> float:
        """Open the drawer, read the basket total, then close it."""
        self._open_cart_drawer()
        text = self.basket_total.inner_text()
        log.info("Drawer basket total: '%s'", text)
        self._close_cart_drawer()
        return parse_price(text)

    def wait_for_total_change(self, previous_total: float) -> None:
        """Wait until the header basket total changes from a previous value."""
        self.page.wait_for_function(
            f"""() => {{
                const el = document.querySelector(
                    "[data-test-selector='view-basket'] "
                    "[data-test-selector='basket-total-amount']"
                );
                if (!el) return false;
                const text = el.innerText.replace('£', '').replace(',', '').trim();
                return parseFloat(text) !== {previous_total:.2f};
            }}"""
        )

    # ── Step methods ─────────────────────────────────────────────────────────

    def verify_mini_cart_has_products(self, threshold: float) -> None:
        """Assert the header basket total exceeds the threshold."""
        self._close_cart_drawer()  # close auto-opened drawer from adding products
        actual = parse_price(self.header_basket_total.inner_text())
        assert actual > threshold, (
            f"Basket total £{actual:.2f} does not exceed threshold £{threshold:.2f}"
        )
        log.info("Basket total £%.2f exceeds threshold £%.2f ✅", actual, threshold)

    def verify_product_details(self, added_products: list) -> None:
        """Verify name, price and quantity of each added product in the cart drawer.
        Also captures basket total, delivery and small basket fee.

        Args:
            added_products: List of dicts with keys 'name', 'price_text', 'qty'.

        Raises:
            AssertionError: If any product is missing, or price/quantity mismatches.
        """
        assert added_products, (
            "No products were captured — cannot verify basket contents."
        )

        self._open_cart_drawer()
        self.cart_item_name.first.wait_for(state="visible", timeout=10_000)

        for product in added_products:
            name       = product["name"]
            price_text = product["price_text"]
            qty        = product["qty"]

            row = self._find_cart_row(name)
            log.info("Found '%s' in cart drawer ✅", name)

            listing_price = parse_price(price_text)
            drawer_price  = parse_price(row.price_el.inner_text())
            assert drawer_price == listing_price, (
                f"Price mismatch for '{name}': "
                f"listing '{price_text}' (£{listing_price:.2f}) "
                f"but basket shows £{drawer_price:.2f}"
            )
            log.info("Price verified for '%s': %s ✅", name, price_text)

            actual_qty = int(row.qty_el.inner_text().strip())
            assert actual_qty == qty, (
                f"Quantity mismatch for '{name}': expected {qty} but got {actual_qty}"
            )
            log.info("Quantity verified for '%s': %d ✅", name, qty)

        self.basket_total.wait_for(state="visible", timeout=10_000)
        self.captured_basket_total = parse_price(self.basket_total.inner_text())
        self.captured_delivery     = parse_price(self.delivery_value.inner_text())

        try:
            self.captured_small_basket = parse_price(self.small_basket_fee.inner_text())
        except PlaywrightTimeoutError:
            log.info("Small basket fee not present — defaulting to £0.00")
            self.captured_small_basket = 0.0

        log.info("Basket total:     £%.2f", self.captured_basket_total)
        log.info("Delivery:         £%.2f", self.captured_delivery)
        log.info("Small basket fee: £%.2f", self.captured_small_basket)

        self._close_cart_drawer()

    def capture_charges(self) -> dict:
        """Return the basket total, delivery and small basket fee captured
        during verify_product_details.

        Returns:
            dict with keys 'basket_total', 'delivery', 'small_basket_fee'.
        """
        return {
            "basket_total":     self.captured_basket_total,
            "delivery":         self.captured_delivery,
            "small_basket_fee": self.captured_small_basket,
        }

    def proceed_to_checkout(self) -> None:
        """Click the Checkout button in the header — no drawer interaction.

        Raises:
            AssertionError: If the checkout button is disabled.
        """
        self.header_checkout_btn.wait_for(state="visible")

        if self.header_checkout_btn.is_disabled():
            actual_total = self.header_basket_total.inner_text()
            raise AssertionError(
                f"Checkout button is disabled — basket total {actual_total} "
                f"may be below £25 minimum spend."
            )

        self.header_checkout_btn.click()
        self.page.wait_for_load_state("domcontentloaded")
        log.info("Proceeded to checkout ✅")

    def verify_charges_on_basket_page(
        self,
        expected_delivery: float,
        expected_small_basket: float,
    ) -> None:
        """Verify delivery charge and small basket fee on the checkout page.

        Args:
            expected_delivery:     Expected delivery charge.
            expected_small_basket: Expected small basket fee.

        Raises:
            AssertionError: If either charge does not match.
        """
        self.page.wait_for_load_state("domcontentloaded")

        actual_delivery = parse_price(self.delivery_value.inner_text())
        assert actual_delivery == expected_delivery, (
            f"Delivery mismatch: expected £{expected_delivery:.2f} "
            f"but got £{actual_delivery:.2f}"
        )
        log.info("Delivery charge verified: £%.2f ✅", actual_delivery)

        try:
            actual_small_basket = parse_price(self.small_basket_fee.inner_text())
            assert actual_small_basket == expected_small_basket, (
                f"Small basket fee mismatch: expected £{expected_small_basket:.2f} "
                f"but got £{actual_small_basket:.2f}"
            )
            log.info("Small basket fee verified: £%.2f ✅", actual_small_basket)
        except AssertionError:
            raise
        except PlaywrightTimeoutError:
            log.info("Small basket fee not present on checkout page — skipping")

    # ── Teardown ─────────────────────────────────────────────────────────────

    def clear_basket(self) -> None:
        """Remove all products from the basket page.
        Navigates to basket only if not already there.
        """
        try:
            if "/basket" not in self.page.url:
                self.page.goto(f"{self.base_url}/basket")
                self.page.wait_for_load_state("domcontentloaded")

            if not self.shopping_product_list.is_visible():
                log.info("Basket already empty ✅")
                return

            self.page.evaluate("window.scrollTo(0, 0)")

            while self.remove_icon.count() > 0:
                self.remove_icon.first.scroll_into_view_if_needed()
                self.remove_icon.first.click()
                self.page.wait_for_timeout(2_000)

            log.info("Basket cleared ✅")
        except Exception as e:
            log.warning("Could not clear basket: %s", e)