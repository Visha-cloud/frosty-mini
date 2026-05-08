from playwright.sync_api import Page


class BasePage:

    def __init__(self, page: Page):
        self.page = page

    def click(self, locator):
        self.page.locator(locator).click()

    def fill(self, locator, value):
        self.page.locator(locator).fill(value)

    def text(self, locator):
        return self.page.locator(locator).inner_text().strip()

    def wait(self, timeout=2000):
        self.page.wait_for_timeout(timeout)