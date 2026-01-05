"""
Pytest fixtures for Playwright tests with Allure integration
"""
import pytest
from playwright.sync_api import sync_playwright
from utils.helpers import take_screenshot
from utils.config import ENABLE_TRACE, TRACE_DIR
import os
import allure


@pytest.fixture(scope="session")
def browser_context_args():
    """Configure browser context"""
    return {
        "viewport": {"width": 1920, "height": 1080},
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }


@pytest.fixture(scope="session")
def playwright_instance():
    """Create Playwright instance"""
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(playwright_instance, browser_context_args):
    """Create browser instance"""
    browser = playwright_instance.chromium.launch(
        headless=False,
        args=['--start-maximized']
    )
    yield browser
    browser.close()


@pytest.fixture(scope="function")
def context(browser, browser_context_args):
    """Create browser context with tracing"""
    context = browser.new_context(**browser_context_args)
    
    # Start tracing if enabled
    if ENABLE_TRACE:
        context.tracing.start(screenshots=True, snapshots=True, sources=True)
    
    yield context
    
    # Stop tracing and save
    if ENABLE_TRACE:
        try:
            if not os.path.exists(TRACE_DIR):
                os.makedirs(TRACE_DIR)
            trace_path = os.path.join(TRACE_DIR, f"trace_{pytest.current_test_name}.zip")
            context.tracing.stop(path=trace_path)
        except Exception as e:
            print(f"Failed to save trace: {e}")
    
    context.close()


@pytest.fixture(scope="function")
def page(context):
    """Create new page"""
    page = context.new_page()
    yield page
    page.close()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Take screenshot on test failure and attach to Allure"""
    outcome = yield
    rep = outcome.get_result()
    
    if rep.when == "call" and rep.failed:
        if "page" in item.funcargs:
            page = item.funcargs["page"]
            try:
                screenshot_path = take_screenshot(page, f"failure_{item.name}")
                # Attach to Allure report
                if screenshot_path and os.path.exists(screenshot_path):
                    allure.attach.file(
                        screenshot_path,
                        name=f"Failure Screenshot - {item.name}",
                        attachment_type=allure.attachment_type.PNG
                    )
            except Exception as e:
                print(f"Failed to take screenshot: {e}")


def pytest_configure(config):
    """Store current test name for tracing"""
    pytest.current_test_name = None


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item, nextitem):
    """Store test name before execution"""
    pytest.current_test_name = item.name
    yield
