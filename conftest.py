import pytest
from playwright.sync_api import sync_playwright
import allure
from pytest_bdd import given, when, then
import os

from features.support.context import context

pytest_plugins = [
    "framework.common_steps",
    "framework.ui_steps",
]

# Detect if running in CI/CD
IS_CI = os.getenv('CI', 'false').lower() == 'true'
HEADLESS = os.getenv('PLAYWRIGHT_HEADLESS', 'false').lower() == 'true' or IS_CI

# Hook to add each step to Allure report
@pytest.fixture(autouse=True)
def step_logging():
    """Fixture to ensure steps are logged"""
    pass

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item, nextitem):
    """Add test name to Allure"""
    # Extract scenario name from feature file for better naming
    if "user_logs_into_centrum" in item.name:
        # Use the feature file scenario name
        allure.dynamic.title(
            "01. User logs into Centrum web application, creates an email, selects recipient from contact list, adds attachment, sends an email and logs out"
        )

    outcome = yield

# Playwright browser fixture
@pytest.fixture
def playwright_page():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        context = browser.new_context()
        page = context.new_page()
        yield page
        browser.close()

# Hook to take screenshots on failure
import allure
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and rep.failed:
        if "playwright_page" in item.fixturenames:
            page = item.funcargs["playwright_page"]
            screenshot_path = "screenshots/failed_test.png"
            page.screenshot(path=screenshot_path)
            with open(screenshot_path, "rb") as f:
                allure.attach(f.read(), name="Failed Screenshot", attachment_type=allure.attachment_type.PNG)


@pytest.fixture(scope="session")
def playwright_instance():
    with sync_playwright() as playwright:
        yield playwright


@pytest.fixture(scope="session")
def browser(playwright_instance):
    browser = playwright_instance.chromium.launch(headless=HEADLESS)
    yield browser
    browser.close()

@pytest.fixture
def browser_context(browser):
    context = browser.new_context()
    yield context
    context.close()

def page_object():
    return context["current_page"]
