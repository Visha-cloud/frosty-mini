from pages.base_page import BasePage


class HomePage(BasePage):
    COOKIE_ACCEPT = "button:has-text('Accept All Cookies'), button:has-text('Accept cookies'), #onetrust-accept-btn-handler"
    SIGN_IN_LINK = "a[href='/login']:visible, button:has-text('Sign in'):visible"

    BOOK_A_DELIVERY_BUTTON = "button:has-text('Book a Delivery'):visible"
    POSTCODE_INPUT = "[data-test-selector='postcode-input']:visible, input[name='postcode']:visible"
    CHECK_BUTTON = "button:has-text('Check'):visible"
    BOOK_DELIVERY_BUTTON = "[data-test-selector='book-delivery-button']:visible, button:has-text('Book Delivery'):visible"

    GROCERIES_BUTTON = "button[data-test-selector='menu-item-button']:has-text('Groceries'):visible"
    FRESH_LINK = "a:has-text('Fresh'):visible"
    MEAT_AND_CHICKEN_LINK = "a:has-text('Fresh Meat & Chicken'):visible, a:has-text('Meat & Chicken'):visible"
    LAMB_LINK = "a:has-text('Lamb'):visible"

    def accept_cookies(self):
        button = self.page.locator(self.COOKIE_ACCEPT).first
        if button.is_visible():
            button.click()
            self.wait(1000)

    def open_sign_in(self):
        sign_in_link = self.page.locator(self.SIGN_IN_LINK).first
        sign_in_link.wait_for(state="visible", timeout=10000)
        sign_in_link.click()
        self.wait(2000)

    def book_delivery_with_postcode(self, postcode="CH4 0FZ"):
        book_delivery = self.page.locator(self.BOOK_A_DELIVERY_BUTTON).first
        book_delivery.wait_for(state="visible", timeout=10000)
        book_delivery.click()

        postcode_input = self.page.locator(self.POSTCODE_INPUT).first
        postcode_input.wait_for(state="visible", timeout=10000)
        postcode_input.fill("")
        postcode_input.fill(postcode)

        check_button = self.page.locator(self.CHECK_BUTTON).first
        check_button.wait_for(state="visible", timeout=10000)
        check_button.click()

        self.wait(2000)

        final_book_button = self.page.locator(self.BOOK_DELIVERY_BUTTON).first
        final_book_button.wait_for(state="visible", timeout=10000)
        final_book_button.click()

        self.wait(3000)

    def open_groceries(self):
        groceries = self.page.locator(self.GROCERIES_BUTTON).first
        groceries.wait_for(state="visible", timeout=10000)
        groceries.click(force=True)
        self.wait(1500)

    def open_fresh(self):
        fresh = self.page.locator(self.FRESH_LINK).first
        fresh.wait_for(state="visible", timeout=10000)
        fresh.click()
        self.wait(2000)

    def open_meat_and_chicken(self):
        meat = self.page.locator(self.MEAT_AND_CHICKEN_LINK).first
        meat.wait_for(state="visible", timeout=10000)
        meat.click()
        self.wait(2000)

    def open_lamb(self):
        lamb = self.page.locator(self.LAMB_LINK).first
        lamb.wait_for(state="visible", timeout=10000)
        lamb.click()
        self.wait(2000)