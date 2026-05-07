import os
from dotenv import load_dotenv
from playwright.sync_api import Page, expect
from pytest_bdd.parsers import re
from pytest_playwright.pytest_playwright import page

load_dotenv()


class HomePage:
    def __init__(self, page: Page):
        self.page = page

    def navigate(self):
        # Navigate to the site's home page using the configured base URL.
        self.page.goto("/")

    def accept_cookies(self):
        # Accept the cookie banner so the page can be used without interruptions.
        self.page.get_by_role("button", name="THAT'S OK").click()

    def click_sign_in_button(self):
        # Open the sign in form by clicking the main Sign in button.
        self.page.get_by_role("button", name="Sign in").click()

    def login_with_valid_credentials(self):
        # Load credentials from environment variables and submit the login form.
        username = os.getenv("ICELAND_USERNAME")
        password = os.getenv("ICELAND_PASSWORD")
        assert username is not None, "Could not find ICELAND_USERNAME in .env"
        assert password is not None, "Could not find ICELAND_PASSWORD in .env"
        self.page.locator("#login-email-field").fill(username)
        self.page.locator("#login-password-field").fill(password)
        self.page.locator("button").filter(has_text="Sign in securely").click()

    def click_book_delivery_button(self):
        # Click the delivery booking action, handling either new booking or date change flows.
        book_new = self.page.get_by_role("link", name="Book a New Delivery Time")
        change_date = self.page.get_by_role("link", name="Change Delivery Date")
        book_new.or_(change_date).click()

    def enter_postcode(self):
        # Add a new address using postcode entry, save it, choose the suggestion, and confirm a delivery slot.
        self.page.get_by_role("button", name="Add new address").click()
        self.page.get_by_role("combobox").select_option("miss")
        self.page.locator('input[name="firstName"]').fill("User")
        self.page.locator('input[name="lastName"]').fill("Reset")
        self.page.get_by_role("textbox", name="Enter your postcode").fill("LS9 6JP")
        self.page.get_by_text("1 Torre Crescent", exact=True).click()
        self.page.locator('input[name="phone"]').fill("0800 328 0800")
        self.page.wait_for_timeout(1000)
        save_btn = self.page.locator("[data-test-selector='save-changes']")
        save_btn.click()
        save_btn.wait_for(state="hidden")
        self.page.locator('select[name="addressSelection"]').select_option(
            "1 Torre Crescent"
        )
        self.page.get_by_role("button", name="Change My Address").click()
        self.page.locator("[data-test-selector='book-slot']").first.click()
        self.page.get_by_role("button", name="Confirm").click()

    def verify_postcode_success_message(self):
        # Confirm the address text appears, indicating successful postcode selection.
        success_message = self.page.get_by_text("1 Torre Crescent", exact=True)
        expect(success_message).to_be_visible()

    def click_continue_button(self):
        # Continue from the address or delivery slot flow to the next page.
        self.page.get_by_role("button", name="Continue").click()
