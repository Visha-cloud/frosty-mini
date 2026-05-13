from __future__ import annotations

import json
import logging
import os

import pytest
from dotenv import load_dotenv
from playwright.sync_api import Page

from pages.basket_page import BasketPage
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.product_page import ProductPage

log = logging.getLogger(__name__)

load_dotenv()

_json_path = os.path.join(os.path.dirname(__file__), "constants/test_data.json")
with open(_json_path) as f:
    _test_data = json.load(f)

_test_data["username"] = os.getenv("ICELAND_USERNAME", "")
_test_data["password"] = os.getenv("ICELAND_PASSWORD", "")

if not _test_data["username"] or not _test_data["password"]:
    raise EnvironmentError(
        "ICELAND_USERNAME and ICELAND_PASSWORD must be set in .env or environment"
    )


# ── Screenshot on failure ─────────────────────────────────────────────────────

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Take a screenshot automatically when a test fails."""
    outcome = yield
    report  = outcome.get_result()

    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page:
            os.makedirs("reports/screenshots", exist_ok=True)
            screenshot_path = f"reports/screenshots/{item.name}.png"
            page.screenshot(path=screenshot_path)
            log.info("Screenshot saved: %s", screenshot_path)


# ── Global timeouts ───────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def set_default_timeouts(page: Page) -> None:
    """Set global timeouts for all Playwright operations."""
    page.set_default_timeout(30_000)
    page.set_default_navigation_timeout(30_000)


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def test_data() -> dict:
    """Shared test data loaded once for the entire session."""
    return _test_data


@pytest.fixture
def home_page(page: Page, base_url: str, test_data: dict) -> HomePage:
    return HomePage(page, base_url, test_data)


@pytest.fixture
def login_page(page: Page, test_data: dict) -> LoginPage:
    return LoginPage(page, test_data)


@pytest.fixture
def product_page(page: Page) -> ProductPage:
    return ProductPage(page)


@pytest.fixture
def basket_page(page: Page, base_url: str) -> BasketPage:
    return BasketPage(page, base_url)


@pytest.fixture
def context_store() -> dict:
    return {}


@pytest.fixture(autouse=True)
def clear_basket_after_test(basket_page: BasketPage):
    yield
    basket_page.clear_basket()