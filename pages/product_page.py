from __future__ import annotations

import logging
import random

from playwright.sync_api import Page

from constants.urls import EXCLUDED_HREFS
from utils.helpers import parse_price

log = logging.getLogger(__name__)


class ProductPage:
    def __init__(self, page: Page) -> None:
        self.page           = page
        self.added_products = []

        # ── Navigation locators ────────────────────────────────────────────
        self.menu_items    = page.locator(
            "[data-test-selector='menu-desktop'] "
            "a[data-test-selector='menu-item-button']"
        )
        self.sort_dropdown = page.locator(
            "[data-test-selector='sorting-select-field']"
        )
        self.product_cards = page.locator(
            "[data-test-selector='product-list-item']"
        )
        self.next_page_btn = page.locator(
            "[data-test-selector='pagination-next-button']"
        )

        # ── Header basket total (visible on all pages) ─────────────────────
        self.header_basket_total = page.locator(
            "[data-test-selector='view-basket'] "
            "[data-test-selector='basket-total-amount']"
        )

        # ── Selector strings for relative lookups ──────────────────────────
        self._name_sel    = "[data-test-selector='product-list-item-name']"
        self._price_sel   = "[data-test-selector='product-tile-price']"
        self._add_btn_sel = "[data-test-selector='add-to-basket-button']"

    # ── Category & sorting ───────────────────────────────────────────────────

    def select_random_category(self) -> None:
        """Click a random valid category from the navigation menu.

        Raises:
            RuntimeError: If no valid categories are found.
        """
        self.menu_items.first.wait_for(state="visible")
        valid_items = [
            item for item in self.menu_items.all()
            if (item.get_attribute("href") or "") not in EXCLUDED_HREFS
        ]

        if not valid_items:
            raise RuntimeError("No valid categories found in navigation menu")

        chosen = random.choice(valid_items)
        log.info("Selected category: '%s' ✅", chosen.inner_text().strip())
        chosen.click()
        self.page.wait_for_load_state("domcontentloaded")

    def sort_by_price(self) -> None:
        """Sort the product listing by low to high."""
        self.sort_dropdown.wait_for(state="visible")
        self.sort_dropdown.select_option(
            value="r1_iceuk_production__products__price_asc"
        )
        self.page.wait_for_load_state("domcontentloaded")
        log.info("Product listing sorted by low to high. ✅")

    # ── Product card helpers ─────────────────────────────────────────────────

    def _get_product_info(self, card) -> dict:
        """Return name, price_text and qty from a product card, or empty dict on failure."""
        try:
            name       = card.locator(self._name_sel).inner_text().strip()
            price_text = card.locator(self._price_sel).first.inner_text().strip()
            return {"name": name, "price_text": price_text, "qty": 1}
        except Exception as e:
            log.warning("Could not extract product info from card: %s", e)
            return {}

    def _get_available_cards(self) -> list:
        """Return product cards with an enabled add-to-basket button."""
        self.product_cards.first.wait_for(state="visible")
        return [
            card for card in self.product_cards.all()
            if card.locator(self._add_btn_sel).is_visible()
            and not card.locator(self._add_btn_sel).is_disabled()
        ]

    def _get_current_total(self) -> float:
        """Return the current basket total from the header."""
        return parse_price(self.header_basket_total.inner_text())

    def _close_auto_opened_drawer(self) -> None:
        """Close the cart drawer if it was auto-opened after adding a product."""
        cart_drawer    = self.page.locator("[data-test-selector='cart-drawer']")
        close_btn      = self.page.locator("[data-test-selector='close-nav-mobile']").first
        try:
            if cart_drawer.is_visible():
                close_btn.click()
                cart_drawer.wait_for(state="hidden")
                log.debug("Auto-opened cart drawer closed ✅")
        except Exception as e:
            log.warning("Could not close auto-opened cart drawer: %s", e)

    def _wait_for_total_increase(self, previous_total: float) -> None:
        """Wait until the header basket total increases above previous_total."""
        self.page.wait_for_function(
            f"""() => {{
                const el = document.querySelector(
                    "[data-test-selector='view-basket'] "
                    + "[data-test-selector='basket-total-amount']"
                );
                if (!el) return false;
                const text = el.innerText.replace('£', '').replace(',', '').trim();
                return parseFloat(text) > {previous_total:.2f};
            }}""",
            timeout=8_000,
        )

    def _click_add_to_basket(self, card) -> bool:
        """Click the add-to-basket button with one retry on failure.

        Returns:
            True if the click succeeded, False otherwise.
        """
        add_btn = card.locator(self._add_btn_sel)
        card.evaluate("el => el.scrollIntoView({block: 'end'})")

        try:
            add_btn.click()
            return True
        except Exception as e:
            log.debug("First click attempt failed — retrying: %s", e)
            self.page.evaluate("window.scrollTo(0, 0)")
            card.evaluate("el => el.scrollIntoView({block: 'end'})")
            try:
                add_btn.click()
                return True
            except Exception as e:
                log.warning("Add to basket failed after retry — skipping card: %s", e)
                return False

    def _go_to_next_page(self) -> bool:
        """Click the next page button.

        Returns:
            True if navigated, False if no next page exists.
        """
        try:
            self.next_page_btn.wait_for(state="visible", timeout=3_000)
            if self.next_page_btn.is_disabled():
                log.info("Pagination: no more pages available")
                return False
            self.next_page_btn.scroll_into_view_if_needed()
            self.next_page_btn.click()
            self.page.wait_for_load_state("domcontentloaded")
            log.info("Moved to next page ✅")
            return True
        except Exception as e:
            log.info("No next page available: %s", e)
            return False

    # ── Core step method ─────────────────────────────────────────────────────

    def add_products_until_total_exceeds(self, threshold: float) -> None:
        """Add products to the basket until the total exceeds the threshold.

        Args:
            threshold: Target basket total in GBP.
        """
        self.page.wait_for_load_state("domcontentloaded")

        actual = self._get_current_total()
        log.info("Starting basket total: £%.2f | Target: £%.2f", actual, threshold)

        if actual >= threshold:
            log.info("Basket already exceeds £%.2f — skipping ✅", threshold)
            return

        while True:
            available_cards = self._get_available_cards()
            log.info("Found %d available product(s) on current page", len(available_cards))

            for card in available_cards:
                try:
                    info         = self._get_product_info(card)
                    total_before = self._get_current_total()

                    if not self._click_add_to_basket(card):
                        continue

                    try:
                        self._wait_for_total_increase(total_before)
                        actual = self._get_current_total()
                        self._close_auto_opened_drawer()
                    except Exception:
                        log.warning("Total did not increase after click — skipping product")
                        continue

                    if info:
                        existing = next(
                            (p for p in self.added_products if p["name"] == info["name"]),
                            None,
                        )
                        if existing:
                            existing["qty"] += 1
                            log.info(
                                "Incremented qty for '%s' → qty %d | Basket: £%.2f",
                                info["name"], existing["qty"], actual,
                            )
                        else:
                            self.added_products.append(info)
                            log.info(
                                "Added '%s' | %s | Basket: £%.2f",
                                info["name"], info["price_text"], actual,
                            )

                    if actual > threshold:
                        log.info("Target reached: £%.2f > £%.2f ✅", actual, threshold)
                        return

                except Exception as e:
                    log.warning("Unexpected error processing product card: %s", e)
                    continue

            log.info("Page exhausted — moving to next page")
            if not self._go_to_next_page():
                log.warning("No more pages — stopping before threshold was reached")
                break