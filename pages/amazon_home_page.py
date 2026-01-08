"""
Amazon Home Page Object
Handles interactions with Amazon home page including search functionality
"""
from pages.base_page import BasePage
from utils.config import AMAZON_BASE_URL


class AmazonHomePage(BasePage):
    """Amazon Home Page class following POM pattern"""
    
    # Locators (XPath)
    SEARCH_INPUT = '//input[@id="twotabsearchtextbox"]'
    SEARCH_BUTTON = '//input[@id="nav-search-submit-button"]'
    LOGO = '//a[@id="nav-logo-sprites"]'
    CART_ICON = '//a[@id="nav-cart"]'
    
    def __init__(self, page):
        """
        Initialize Amazon Home Page
        
        Args:
            page: Playwright Page object
        """
        super().__init__(page)
        self.url = AMAZON_BASE_URL
    
    def load(self):
        """Navigate to Amazon home page"""
        self.navigate_to(self.url)
        self.wait_for_load_state("domcontentloaded")
        import time
        time.sleep(2)
    
    def search_for_item(self, search_term: str):
        """
        Search for an item on Amazon
        
        Args:
            search_term: Item to search for
        """
        self.wait_for_selector(self.SEARCH_INPUT, timeout=10000)
        self.fill_input(self.SEARCH_INPUT, search_term)
        self.click_element(self.SEARCH_BUTTON)
        self.wait_for_load_state("domcontentloaded")
        import time
        time.sleep(2)  # Additional wait for search results to render
    
    def is_loaded(self) -> bool:
        """
        Check if home page is loaded
        
        Returns:
            True if loaded, False otherwise
        """
        return self.is_visible(self.LOGO, timeout=5000)
