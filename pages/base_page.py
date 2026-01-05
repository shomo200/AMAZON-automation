"""
Base Page class with common methods for all page objects
Follows Single Responsibility Principle (SRP) and provides reusable methods
"""
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from utils.config import DEFAULT_TIMEOUT, SCREENSHOT_DIR
import os
from datetime import datetime


class BasePage:
    """Base page class that all page objects inherit from"""
    
    def __init__(self, page: Page):
        """
        Initialize the base page
        
        Args:
            page: Playwright Page object
        """
        self.page = page
        self.timeout = DEFAULT_TIMEOUT
    
    def navigate_to(self, url: str):
        """
        Navigate to a specific URL
        
        Args:
            url: URL to navigate to
        """
        self.page.goto(url, wait_until="domcontentloaded")
    
    def get_title(self) -> str:
        """Get the page title"""
        return self.page.title()
    
    def click_element(self, selector: str, timeout: int = None):
        """
        Click on an element
        
        Args:
            selector: Element selector
            timeout: Optional timeout override
        """
        timeout = timeout or self.timeout
        self.page.click(selector, timeout=timeout)
    
    def fill_input(self, selector: str, text: str, timeout: int = None):
        """
        Fill an input field with text
        
        Args:
            selector: Input field selector
            text: Text to fill
            timeout: Optional timeout override
        """
        timeout = timeout or self.timeout
        self.page.fill(selector, text, timeout=timeout)
    
    def get_text(self, selector: str, timeout: int = None) -> str:
        """
        Get text from an element
        
        Args:
            selector: Element selector
            timeout: Optional timeout override
            
        Returns:
            Element text content
        """
        timeout = timeout or self.timeout
        return self.page.text_content(selector, timeout=timeout)
    
    def is_visible(self, selector: str, timeout: int = 5000) -> bool:
        """
        Check if an element is visible
        
        Args:
            selector: Element selector
            timeout: Timeout for visibility check
            
        Returns:
            True if visible, False otherwise
        """
        try:
            return self.page.is_visible(selector, timeout=timeout)
        except PlaywrightTimeoutError:
            return False
    
    def wait_for_selector(self, selector: str, timeout: int = None, state: str = "visible"):
        """
        Wait for a selector to appear
        
        Args:
            selector: Element selector
            timeout: Optional timeout override
            state: Element state to wait for (visible, attached, hidden, detached)
        """
        timeout = timeout or self.timeout
        self.page.wait_for_selector(selector, timeout=timeout, state=state)
    
    def wait_for_load_state(self, state: str = "networkidle", timeout: int = None):
        """
        Wait for page load state
        
        Args:
            state: Load state (load, domcontentloaded, networkidle)
            timeout: Optional timeout override
        """
        timeout = timeout or self.timeout
        self.page.wait_for_load_state(state, timeout=timeout)
    
    def get_element_count(self, selector: str) -> int:
        """
        Get count of elements matching selector
        
        Args:
            selector: Element selector
            
        Returns:
            Number of matching elements
        """
        return self.page.locator(selector).count()
    
    def get_elements(self, selector: str):
        """
        Get all elements matching selector
        
        Args:
            selector: Element selector
            
        Returns:
            Locator for matching elements
        """
        return self.page.locator(selector)
    
    def get_attribute(self, selector: str, attribute: str, timeout: int = None) -> str:
        """
        Get attribute value from an element
        
        Args:
            selector: Element selector
            attribute: Attribute name
            timeout: Optional timeout override
            
        Returns:
            Attribute value
        """
        timeout = timeout or self.timeout
        return self.page.get_attribute(selector, attribute, timeout=timeout)
    
    def take_screenshot(self, name: str = None) -> str:
        """
        Take a screenshot of the current page
        
        Args:
            name: Optional screenshot name
            
        Returns:
            Screenshot file path
        """
        if not os.path.exists(SCREENSHOT_DIR):
            os.makedirs(SCREENSHOT_DIR)
        
        if not name:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name = f"screenshot_{timestamp}"
        
        filepath = os.path.join(SCREENSHOT_DIR, f"{name}.png")
        self.page.screenshot(path=filepath, full_page=True)
        return filepath
    
    def scroll_to_element(self, selector: str):
        """
        Scroll to make element visible
        
        Args:
            selector: Element selector
        """
        self.page.locator(selector).scroll_into_view_if_needed()
    
    def press_key(self, key: str):
        """
        Press a keyboard key
        
        Args:
            key: Key to press (e.g., 'Enter', 'Escape')
        """
        self.page.keyboard.press(key)
    
    def get_current_url(self) -> str:
        """Get current page URL"""
        return self.page.url
    
    def go_back(self):
        """Navigate back in browser history"""
        self.page.go_back()
    
    def reload(self):
        """Reload current page"""
        self.page.reload()
    
    def wait_for_timeout(self, timeout: int):
        """
        Wait for specified timeout (use sparingly, prefer smart waits)
        
        Args:
            timeout: Timeout in milliseconds
        """
        self.page.wait_for_timeout(timeout)
