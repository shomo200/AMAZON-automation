"""
Helper functions for the test framework
"""
import os
from datetime import datetime
from utils.config import SCREENSHOT_DIR


def take_screenshot(page, name: str = None) -> str:
    """
    Take a screenshot and save it
    
    Args:
        page: Playwright Page object
        name: Screenshot name (without extension)
        
    Returns:
        Path to saved screenshot
    """
    if not os.path.exists(SCREENSHOT_DIR):
        os.makedirs(SCREENSHOT_DIR)
    
    if not name:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        name = f"screenshot_{timestamp}"
    
    filepath = os.path.join(SCREENSHOT_DIR, f"{name}.png")
    page.screenshot(path=filepath, full_page=True)
    return filepath


def create_directory_if_not_exists(directory: str):
    """
    Create directory if it doesn't exist
    
    Args:
        directory: Directory path
    """
    if not os.path.exists(directory):
        os.makedirs(directory)


def get_timestamp() -> str:
    """
    Get formatted timestamp
    
    Returns:
        Timestamp string in format YYYYMMDD_HHMMSS
    """
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def wait_for_page_load(page, timeout: int = 30000):
    """
    Wait for page to fully load
    
    Args:
        page: Playwright Page object
        timeout: Timeout in milliseconds
    """
    page.wait_for_load_state("networkidle", timeout=timeout)
