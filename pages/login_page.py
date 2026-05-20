from playwright.sync_api import Page


class LoginPage:
    def __init__(self, page: Page):
        self.page = page


        self.email_field = page.locator("#login-email-field")
        self.password_field = page.locator("#login-password-field")
        self.sign_in_button = page.locator("button").filter(has_text="Sign in securely")

    def login(self, username, password):
            self.email_field.fill(username)
            self.password_field.fill(password)
            self.sign_in_button.click()