"""
Configuration settings for the Amazon E2E test framework
"""
import os
import yaml
import json
import csv
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Browser settings
BROWSER_TYPE = os.getenv("BROWSER_TYPE", "chromium")
HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
SLOW_MO = int(os.getenv("SLOW_MO", "0"))

# Timeout settings
DEFAULT_TIMEOUT = int(os.getenv("DEFAULT_TIMEOUT", "30000"))
NAVIGATION_TIMEOUT = int(os.getenv("NAVIGATION_TIMEOUT", "60000"))
ELEMENT_TIMEOUT = int(os.getenv("ELEMENT_TIMEOUT", "15000"))

# Screenshot settings
SCREENSHOT_ON_FAILURE = os.getenv("ENABLE_SCREENSHOTS", "true").lower() == "true"
SCREENSHOT_DIR = "screenshots"

# Trace settings
ENABLE_TRACE = os.getenv("ENABLE_TRACE", "true").lower() == "true"
TRACE_DIR = "traces"

# Base URL
AMAZON_BASE_URL = os.getenv("AMAZON_BASE_URL", "https://www.amazon.com")

# Test data paths
TEST_DATA_DIR = "test_data"
TEST_DATA_FILE = os.path.join(TEST_DATA_DIR, "search_data.yaml")
TEST_DATA_JSON = os.path.join(TEST_DATA_DIR, "search_data.json")
TEST_DATA_CSV = os.path.join(TEST_DATA_DIR, "search_data.csv")
TEST_DATA_DIR = "test_data"
TEST_DATA_FILE = os.path.join(TEST_DATA_DIR, "search_data.yaml")

# Max items to collect
MAX_ITEMS_TO_COLLECT = int(os.getenv("MAX_ITEMS_TO_COLLECT", "5"))

# Max pages to search
MAX_PAGES_TO_SEARCH = int(os.getenv("MAX_PAGES_TO_SEARCH", "5"))

# Test environment
TEST_ENV = os.getenv("TEST_ENV", "production")

# Authentication (optional)
AMAZON_EMAIL = os.getenv("AMAZON_EMAIL", "")
AMAZON_PASSWORD = os.getenv("AMAZON_PASSWORD", "")

# Currency
DEFAULT_CURRENCY = os.getenv("DEFAULT_CURRENCY", "USD")

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
def load_test_data():
    """Load test data from YAML file"""
    if os.path.exists(TEST_DATA_FILE):
        with open(TEST_DATA_FILE, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    return None


def load_test_data_json():
    """Load test data from JSON file"""
    if os.path.exists(TEST_DATA_JSON):
        with open(TEST_DATA_JSON, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def load_test_data_csv():
    """Load test data from CSV file"""
    if os.path.exists(TEST_DATA_CSV):
        scenarios = []
        with open(TEST_DATA_CSV, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                scenarios.append({
                    'scenario_name': row['scenario_name'],
                    'search_term': row['search_term'],
                    'max_price': float(row['max_price']),
                    'budget_per_item': float(row['budget_per_item']),
                    'items_count': int(row['items_count']),
                    'description': row.get('description', '')
                })
        return {'test_scenarios': scenarios}
    return None


def load_test_data_by_format(file_format='yaml'):
    """
    Load test data by specified format
    
    Args:
        file_format: Format to load ('yaml', 'json', or 'csv')
        
    Returns:
        Test data dictionary or None
    """
    loaders = {
        'yaml': load_test_data,
        'json': load_test_data_json,
        'csv': load_test_data_csv
    }
    
    loader = loaders.get(file_format.lower())
    if loader:
        return loader()
    
    print(f"Unsupported format: {file_format}")
    return None
