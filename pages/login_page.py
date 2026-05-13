from __future__ import annotations

import logging

from playwright.sync_api import Page

log = logging.getLogger(__name__)


class LoginPage:
    def __init__(self, page: Page, test_data: dict) -> None:
        self.page      = page
        self.test_data = test_data

        # ── Locators ──────────────────────────────────────────────────────────
        self.email_input    = page.locator(
            "[data-test-selector='email-field']"
        )
        self.password_input = page.locator(
            "[data-test-selector='password-field']"
        )
        self.sign_in_submit = page.locator(
            "[data-test-selector='sign-in-securely-button']"
        )
        self.account_link   = page.locator(
            "[data-test-selector='desktop-account-button']"
        )

    def login(self) -> None:
        """Fill and submit the login form."""
        username = self.test_data["username"]
        password = self.test_data["password"]

        log.info("Logging in as test user ✅")

        self.email_input.wait_for(state="visible")
        self.email_input.clear()
        self.email_input.fill(username)

        self.password_input.wait_for(state="visible")
        self.password_input.clear()
        self.password_input.fill(password)

        self.sign_in_submit.wait_for(state="visible")
        self.sign_in_submit.click()
        log.info("Login form submitted ✅")

    def verify_login_success(self) -> None:
        """Assert the account link is visible confirming successful login.

        Raises:
            AssertionError: If the account link is not visible after login.
        """
        self.account_link.wait_for(state="visible")
        assert self.account_link.is_visible(), "Login failed — account link not visible!"
        log.info("Login verified successfully ✅")