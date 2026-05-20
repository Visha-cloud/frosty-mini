from playwright.sync_api import Page, expect, TimeoutError as PlaywrightTimeoutError


class HomePage:
    def __init__(self, page: Page):
        self.page = page

        self.accept_cookie_button = page.get_by_role("button", name="THAT'S OK")
        self.sign_in_button = page.get_by_role("button", name="Sign in")
        self.book_delivery_button = page.get_by_role("button", name="Book a Delivery", exact=True)
        delivery_popover = page.locator("[data-test-selector='book-delivery-popover']")
        self.postcode_field = delivery_popover.locator("[data-test-selector='postcode-input']")
        self.check_postcode_button = delivery_popover.locator("[data-test-selector='postcode-check-button']")
        self.postcode_success_message = delivery_popover.locator("[data-test-selector='delivery-available-message']")
        self.change_postcode_link = delivery_popover.locator("[data-test-selector='change-postcode']")
        self.continue_button = delivery_popover.get_by_role("button", name="Continue")

    def open(self, base_url):
        self.page.goto(base_url)

    def accept_cookies_if_present(self):
        try:
            self.accept_cookie_button.wait_for()
            self.accept_cookie_button.click()
        except PlaywrightTimeoutError:
            pass

    def click_sign_in(self):
        self.sign_in_button.click()

    def click_book_delivery(self):
        self.book_delivery_button.click()

    def enter_postcode(self, postcode):
        self.postcode_field.or_(self.change_postcode_link).first.wait_for()
        self.page.wait_for_timeout(500)
        if self.change_postcode_link.is_visible():
            self.change_postcode_link.click()
        self.postcode_field.wait_for()
        self.postcode_field.fill(postcode)

    def verify_postcode(self, postcode):
        self.check_postcode_button.click()
        expect(self.postcode_success_message).to_contain_text(postcode)

    def click_continue(self):
        self.continue_button.click()