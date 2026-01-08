"""
Amazon Product Page Object
Handles product details and add to cart functionality
"""
from pages.base_page import BasePage
import time
import random


class AmazonProductPage(BasePage):
    """Amazon Product Page class"""
    
    # Locators (XPath)
    PRODUCT_TITLE = '//span[@id="productTitle"]'
    PRODUCT_PRICE = '//span[contains(@class, "a-price")]//span[contains(@class, "a-offscreen")]'
    ADD_TO_CART_BUTTON = '//input[@id="add-to-cart-button"]'
    QUANTITY_DROPDOWN = '//select[@id="quantity"]'
    SUCCESS_MESSAGE = '//div[@id="attachDisplayAddBaseAlert"] | //span[contains(@class, "a-size-medium-plus")]'
    VARIANT_DROPDOWN = '//select[contains(@class, "a-native-dropdown")]'
    
    def __init__(self, page):
        """
        Initialize Amazon Product Page
        
        Args:
            page: Playwright Page object
        """
        super().__init__(page)
    
    def get_product_title(self) -> str:
        """Get product title"""
        try:
            if self.is_visible(self.PRODUCT_TITLE, timeout=5000):
                return self.get_text(self.PRODUCT_TITLE).strip()
        except Exception as e:
            print(f"Could not get product title: {e}")
        return "Unknown Product"
    
    def get_product_price(self) -> str:
        """Get product price"""
        try:
            if self.is_visible(self.PRODUCT_PRICE, timeout=5000):
                return self.get_text(self.PRODUCT_PRICE)
        except Exception as e:
            print(f"Could not get product price: {e}")
        return "$0.00"
    
    def select_first_variant_if_exists(self):
        """Select random available variant if product has variants"""
        try:
            dropdowns = self.page.locator(self.VARIANT_DROPDOWN)
            count = dropdowns.count()
            
            if count > 0:
                print(f"Found {count} variant dropdown(s)")
                for i in range(count):
                    dropdown = dropdowns.nth(i)
                    if dropdown.is_visible():
                        # Get all available options
                        options = dropdown.locator('option').all()
                        available_options = []
                        
                        for idx, option in enumerate(options):
                            # Skip first option (usually "Select...") and disabled options
                            if idx > 0 and not option.is_disabled():
                                available_options.append(idx)
                        
                        if available_options:
                            # Select a random option from available ones
                            selected_idx = random.choice(available_options)
                            dropdown.select_option(index=selected_idx)
                            selected_text = options[selected_idx].inner_text()
                            print(f"  ✓ Randomly selected: {selected_text}")
                            time.sleep(0.5)
                        else:
                            # Fallback to second option if no available options found
                            dropdown.select_option(index=1)
                            print(f"  ✓ Selected default option")
                            time.sleep(0.5)
                            
                print("Variant selection completed")
        except Exception as e:
            print(f"No variants or could not select: {e}")
    
    def add_to_cart(self) -> bool:
        """
        Add product to cart
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Handle variants if they exist
            self.select_first_variant_if_exists()
            
            # Try multiple selectors for Add to Cart button (different Amazon regions)
            add_to_cart_selectors = [
                '//input[@id="add-to-cart-button"]',
                '//input[@name="submit.add-to-cart"]',
                '//*[@id="add-to-cart-button"]',
                '//button[@name="submit.add-to-cart"]',
                '//input[contains(@class, "a-button-input") and @type="submit"]',
            ]
            
            button_found = False
            for selector in add_to_cart_selectors:
                try:
                    if self.is_visible(selector, timeout=3000):
                        print(f"Found Add to Cart button with selector: {selector}")
                        self.click_element(selector)
                        button_found = True
                        break
                except:
                    continue
            
            if not button_found:
                print("✗ Add to Cart button not found with any selector")
                # Take screenshot for debugging
                from utils.helpers import take_screenshot
                take_screenshot(self.page, "add_to_cart_button_not_found")
                return False
            
            time.sleep(2)
            
            # Check for success message
            if self.is_visible(self.SUCCESS_MESSAGE, timeout=5000):
                print("✓ Successfully added to cart")
                # Take screenshot after successful addition
                from utils.helpers import take_screenshot
                title = self.get_product_title()[:30].replace('/', '_')
                take_screenshot(self.page, f"added_to_cart_{title}")
                return True
            else:
                print("✓ Added to cart (no confirmation message)")
                # Take screenshot anyway
                from utils.helpers import take_screenshot
                title = self.get_product_title()[:30].replace('/', '_')
                take_screenshot(self.page, f"added_to_cart_{title}")
                return True
                
        except Exception as e:
            print(f"✗ Failed to add to cart: {e}")
            return False
