"""
Amazon Cart Page Object
Handles cart operations and validations
"""
from pages.base_page import BasePage
import re


class AmazonCartPage(BasePage):
    """Amazon Cart Page class"""
    
    # Locators (XPath)
    CART_ITEMS = '//div[contains(@class, "sc-list-item")]'
    CART_ITEM_TITLE = '//span[contains(@class, "sc-product-title")]'
    CART_ITEM_PRICE = '//span[contains(@class, "sc-price")]'
    CART_COUNT = '//span[@id="nav-cart-count"]'
    SUBTOTAL = '//span[@id="sc-subtotal-amount-activecart"]//span[contains(@class, "a-color-price")]'
    EMPTY_CART_MESSAGE = '//div[contains(@class, "a-row") and contains(@class, "sc-your-amazon-cart-is-empty")]'
    
    def __init__(self, page):
        """
        Initialize Amazon Cart Page
        
        Args:
            page: Playwright Page object
        """
        super().__init__(page)
        self.url = "https://www.amazon.com/gp/cart/view.html"
    
    def navigate_to_cart(self):
        """Navigate to cart page"""
        self.navigate_to(self.url)
        self.wait_for_load_state("domcontentloaded")
    
    def get_cart_item_count(self) -> int:
        """
        Get number of items in cart
        
        Returns:
            Number of items in cart
        """
        try:
            if self.is_visible(self.CART_COUNT, timeout=5000):
                count_text = self.get_text(self.CART_COUNT)
                return int(count_text.strip())
        except Exception as e:
            print(f"Could not get cart count: {e}")
        return 0
    
    def get_cart_items(self) -> list:
        """
        Get list of items in cart
        
        Returns:
            List of cart items with their details
        """
        items = []
        try:
            if self.is_visible(self.CART_ITEMS, timeout=5000):
                cart_items = self.get_elements(self.CART_ITEMS)
                items_count = cart_items.count()
                
                for i in range(items_count):
                    item = cart_items.nth(i)
                    
                    # Get title
                    title_elem = item.locator(self.CART_ITEM_TITLE).first
                    title = title_elem.text_content() if title_elem.count() > 0 else "Unknown"
                    
                    # Get price
                    price_elem = item.locator(self.CART_ITEM_PRICE).first
                    price = price_elem.text_content() if price_elem.count() > 0 else "$0.00"
                    
                    items.append({
                        'title': title.strip(),
                        'price': price.strip()
                    })
        except Exception as e:
            print(f"Could not get cart items: {e}")
        
        return items
    
    def get_subtotal(self) -> float:
        """
        Get cart subtotal
        
        Returns:
            Subtotal as float
        """
        try:
            if self.is_visible(self.SUBTOTAL, timeout=5000):
                subtotal_text = self.get_text(self.SUBTOTAL)
                # Parse price
                match = re.search(r'[\d,]+\.?\d*', subtotal_text.replace(',', ''))
                if match:
                    return float(match.group())
        except Exception as e:
            print(f"Could not get subtotal: {e}")
        return 0.0
    
    def is_cart_empty(self) -> bool:
        """
        Check if cart is empty
        
        Returns:
            True if cart is empty, False otherwise
        """
        return self.is_visible(self.EMPTY_CART_MESSAGE, timeout=3000)
    
    def validate_items_in_cart(self, expected_count: int) -> bool:
        """
        Validate number of items in cart
        
        Args:
            expected_count: Expected number of items
            
        Returns:
            True if validation passes, False otherwise
        """
        actual_count = self.get_cart_item_count()
        print(f"\nCart Validation:")
        print(f"Expected items: {expected_count}")
        print(f"Actual items: {actual_count}")
        
        if actual_count >= expected_count:
            print("✓ Cart validation passed")
            return True
        else:
            print("✗ Cart validation failed")
            return False
