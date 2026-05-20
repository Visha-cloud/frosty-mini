from playwright.sync_api import Page
import random

class NavBar:
    def __init__(self, page: Page):
        self.page = page

    def select_random_category(self, categories):
        chosen = random.choice(categories)
        self.page.get_by_role("banner").get_by_role("link", name=chosen, exact=True).click()
        return chosen