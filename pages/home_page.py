from __future__ import annotations

import logging

from playwright.sync_api import Page, expect


log = logging.getLogger(__name__)


class HomePage:
    def __init__(self, page: Page, base_url: str, test_data: dict) -> None:
        self.page     = page
        self.base_url = base_url
        self.postcode = test_data["postcode"]

        # ── Locators ──────────────────────────────────────────────────────────
        self.cookie_accept_btn     = page.locator(
            "#onetrust-accept-btn-handler"
        )
        self.cookie_dark_filter    = page.locator(
            ".onetrust-pc-dark-filter"
        )
        self.cookie_sdk            = page.locator(
            "#onetrust-consent-sdk"
        )
        self.sign_in_btn           = page.locator(
            "[data-test-selector='sign-in'] button"
        )
        self.book_delivery_btn     = page.locator(
            "button[data-test-selector='book-delivery-button']"
        )
        self.delivery_continue_btn = page.locator(
            "[data-test-selector='continue-browsing-button']"
        )
        self.change_postcode_link  = page.locator(
            "[data-test-selector='book-delivery-popover'] "
            "[data-test-selector='change-postcode']"
        )
        self.postcode_input        = page.locator(
            "[data-test-selector='book-delivery-popover'] "
            "[data-test-selector='postcode-input']"
        )
        self.postcode_check_btn    = page.locator(
            "[data-test-selector='book-delivery-popover'] "
            "[data-test-selector='postcode-check-button']"
        )
        self.postcode_success_msg  = page.locator(
            "[data-test-selector='delivery-available-message']"
        )
        self.book_delivery_popover = page.locator(
            "[data-test-selector='book-delivery-popover']"
        )

    def open(self) -> None:
        """Navigate to the Iceland home page."""
        self.page.goto(self.base_url)
        log.info("Opened home page: %s ✅", self.base_url)

    def accept_cookies(self) -> None:
        """Dismiss the cookie banner if it appears."""
        try:
            self.cookie_accept_btn.wait_for(state="visible")
            self.cookie_accept_btn.click()
            self.cookie_accept_btn.wait_for(state="hidden")
            self.cookie_dark_filter.wait_for(state="hidden")
            self.cookie_sdk.wait_for(state="hidden")
            log.info("Cookie banner accepted ✅")
        except Exception:
            log.info("Cookie banner not present — skipping")

    def click_sign_in(self) -> None:
        """Click the Sign In button and wait for navigation."""
        self.sign_in_btn.wait_for(state="visible")
        self.sign_in_btn.click()
        self.page.wait_for_load_state("domcontentloaded")
        log.info("Clicked Sign In button ✅")

    def click_book_delivery(self) -> None:
        """Click the Book a Delivery button and wait for the popover."""
        self.book_delivery_btn.wait_for(state="visible")
        self.book_delivery_btn.click()
        self.book_delivery_popover.wait_for(state="visible")
        log.info("Clicked Book Delivery — popover visible ✅")

    def enter_postcode(self) -> None:
        """Enter the delivery postcode and submit the check."""
        self.change_postcode_link.wait_for(state="visible")
        self.change_postcode_link.click()
        self.postcode_input.wait_for(state="visible")
        self.postcode_input.fill(self.postcode)
        log.info("Entered postcode: %s", self.postcode)
        self.postcode_check_btn.wait_for(state="visible")
        self.postcode_check_btn.click()
        self.page.wait_for_load_state("domcontentloaded")
        log.info("Postcode check submitted ✅")

    def verify_postcode_success(self) -> None:
        """Assert the postcode success message contains the expected postcode.

        Raises:
            AssertionError: If the postcode is not found in the success message.
        """
        self.postcode_success_msg.wait_for(state="visible")
        actual_message = self.postcode_success_msg.inner_text()
        assert self.postcode in actual_message, (
            f"Expected postcode '{self.postcode}' not found in: '{actual_message}'"
        )
        log.info("Postcode success message verified: '%s' ✅", actual_message)

    def click_continue(self) -> None:
        """Click the Continue button after postcode is confirmed."""
        self.delivery_continue_btn.click()
        self.page.wait_for_load_state("domcontentloaded")
        log.info("Clicked Continue after postcode confirmation ✅")