from pages.base_page import BasePage


class LoginPage(BasePage):
    EMAIL_INPUT = "input[type='email']:visible, input[name='email']:visible"
    PASSWORD_INPUT = "input[type='password']:visible, input[name='password']:visible"
    SIGN_IN_BUTTON = "form button[type='submit']:visible, button:has-text('Sign in securely'):visible, button:has-text('Sign in'):visible"

    def login(self, email, password):
        email_input = self.page.locator(self.EMAIL_INPUT).first
        email_input.wait_for(state="visible", timeout=15000)
        email_input.click()
        email_input.fill("")
        email_input.press_sequentially(email, delay=50)

        password_input = self.page.locator(self.PASSWORD_INPUT).first
        password_input.wait_for(state="visible", timeout=15000)
        password_input.click()
        password_input.fill("")
        password_input.press_sequentially(password, delay=50)
        password_input.press("Tab")

        sign_in_button = self.page.locator(self.SIGN_IN_BUTTON).first
        sign_in_button.wait_for(state="visible", timeout=10000)
        sign_in_button.click(force=True)

        self.wait(5000)