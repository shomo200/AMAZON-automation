"""
Configuration settings for the Amazon E2E test framework
"""
import os
import yaml

# Browser settings
BROWSER_TYPE = "chromium"
HEADLESS = False
SLOW_MO = 0

# Timeout settings
DEFAULT_TIMEOUT = 30000
NAVIGATION_TIMEOUT = 60000
ELEMENT_TIMEOUT = 15000

# Screenshot settings
SCREENSHOT_ON_FAILURE = True
SCREENSHOT_DIR = "screenshots"

# Trace settings
ENABLE_TRACE = True
TRACE_DIR = "traces"

# Base URL
AMAZON_BASE_URL = "https://www.amazon.com"

# Test data paths
TEST_DATA_DIR = "test_data"
TEST_DATA_FILE = os.path.join(TEST_DATA_DIR, "search_data.yaml")

# Max items to collect
MAX_ITEMS_TO_COLLECT = 5

# Max pages to search
MAX_PAGES_TO_SEARCH = 5


def load_test_data():
    """Load test data from YAML file"""
    if os.path.exists(TEST_DATA_FILE):
        with open(TEST_DATA_FILE, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    return None
