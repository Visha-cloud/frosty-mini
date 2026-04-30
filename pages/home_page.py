from playwright.sync_api import Page


class HomePage:
    def __init__(self, page: Page):
        self.page = page

    # Implement methods for interactions on the home page here