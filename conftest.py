import os
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright
from config.settings import HEADLESS, SLOW_MO

SCREENSHOT_DIR = Path("reports/screenshots")


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=HEADLESS,
            slow_mo=SLOW_MO
        )
        yield browser
        browser.close()


@pytest.fixture
def page(browser):
    context = browser.new_context()
    page = context.new_page()
    page.set_default_timeout(10_000)
    yield page
    context.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page:
            SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
            safe_name = item.name.replace("/", "_")
            screenshot_path = SCREENSHOT_DIR / f"{safe_name}.png"
            page.screenshot(path=str(screenshot_path), full_page=True)
            print(f"Failure screenshot saved: {screenshot_path}")
