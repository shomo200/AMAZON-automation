"""
Amazon Search Results Page Object
Handles search results, filtering, and item collection
"""
from pages.base_page import BasePage
from typing import List
import re
import time


class AmazonSearchResultsPage(BasePage):
    """Amazon Search Results Page class with smart filtering and pagination"""
    
    # Locators - XPath
    RESULT_ITEMS = '//div[@data-component-type="s-search-result"]'
    ITEM_TITLE = '//h2//a//span'
    ITEM_PRICE = '//span[contains(@class, "a-price")]//span[contains(@class, "a-offscreen")]'
    ITEM_LINK = '//h2//a'
    NEXT_PAGE_BUTTON = '//a[contains(@class, "s-pagination-next")]'
    RESULTS_COUNT = '//span[contains(@class, "s-pagination-item") and contains(@class, "s-pagination-disabled")]'
    NO_RESULTS = '//span[contains(@class, "a-size-medium") and contains(@class, "a-color-base")]'
    SORT_DROPDOWN = '//span[@id="a-autoid-0-announce"]'
    SORT_PRICE_LOW = '//a[@id="s-result-sort-select_1"]'
    
    def __init__(self, page):
        """
        Initialize Amazon Search Results Page
        
        Args:
            page: Playwright Page object
        """
        super().__init__(page)
    
    def sort_by_price_low_to_high(self):
        """Sort results by price from lowest to highest"""
        try:
            # Click sort dropdown
            if self.is_visible(self.SORT_DROPDOWN, timeout=5000):
                self.click_element(self.SORT_DROPDOWN)
                time.sleep(1)
                
                # Click "Price: Low to High" option
                if self.is_visible(self.SORT_PRICE_LOW, timeout=3000):
                    self.click_element(self.SORT_PRICE_LOW)
                    self.wait_for_load_state("domcontentloaded")
                    time.sleep(2)
                    print("Sorted by price: lowest first")
        except Exception as e:
            print(f"Could not sort by price: {e}")
            # Continue anyway - sorting is optional
    
    def _parse_price(self, price_text: str) -> float:
        """
        Parse price text to float (supports $ and ₪)
        
        Args:
            price_text: Price text (e.g., "$123.45", "₪100.50", "$100 to $200")
            
        Returns:
            Parsed price as float
        """
        try:
            # Remove common symbols and clean up
            price_text = price_text.replace(',', '').replace('$', '').replace('₪', '').replace('ILS', '').replace('&nbsp;', '').strip()
            
            # Handle price ranges (take the lower price)
            if 'to' in price_text.lower():
                price_text = price_text.lower().split('to')[0].strip()
            
            # Extract first number found
            match = re.search(r'\d+\.?\d*', price_text)
            if match:
                return float(match.group())
            return 0.0
        except Exception as e:
            print(f"Error parsing price '{price_text}': {e}")
            return 0.0
    
    def search_items_by_name_under_price(self, search_term: str, max_price: float, 
                                         max_items: int = 5, max_pages: int = 5) -> List[str]:
        """
        Core function: Search for items and collect URLs under specified price
        
        Args:
            search_term: Search query
            max_price: Maximum price threshold
            max_items: Maximum number of items to collect
            max_pages: Maximum number of pages to search
            
        Returns:
            List of item URLs that meet criteria
        """
        collected_urls = []
        current_page = 1
        
        # Wait for page to load
        self.wait_for_load_state("domcontentloaded")
        time.sleep(3)  # Let page settle
        
        # Sort by price: lowest first
        self.sort_by_price_low_to_high()
        
        # Check if we have results
        try:
            self.wait_for_selector(self.RESULT_ITEMS, timeout=10000)
        except Exception as e:
            print(f"No results found: {e}")
            return collected_urls
        
        while len(collected_urls) < max_items and current_page <= max_pages:
            print(f"Searching page {current_page}...")
            
            time.sleep(1)  # Allow dynamic content to settle
            
            # Get all items on current page
            items = self.get_elements(self.RESULT_ITEMS)
            items_count = items.count()
            
            print(f"Found {items_count} items on page {current_page}")
            
            for i in range(items_count):
                if len(collected_urls) >= max_items:
                    break
                
                try:
                    item = items.nth(i)
                    
                    # Get all text from item and search for price pattern
                    item_text = item.inner_text()
                    
                    # Clean RTL marks and other invisible characters
                    item_text = item_text.replace('\u200f', '').replace('\u200e', '').replace('\xa0', ' ')
                    
                    # Search for price patterns: $X.XX, ₪X.XX, or X.XX ILS
                    import re
                    price_patterns = [
                        r'(\d+\.?\d*)\s*ILS',  # 19.99 ILS
                        r'(\d+\.?\d*)\s*₪',    # 19.99₪
                        r'₪(\d+\.?\d*)',       # ₪19.99
                        r'\$(\d+\.?\d*)',      # $19.99
                    ]
                    
                    price = 0.0
                    for pattern in price_patterns:
                        match = re.search(pattern, item_text)
                        if match:
                            try:
                                price = float(match.group(1) if '(' in pattern else match.group(0).replace('$','').replace('₪','').strip())
                                if price > 0:
                                    break
                            except:
                                continue
                    
                    if price == 0:
                        continue
                    
                    # Skip if price couldn't be parsed
                    if price == 0:
                        continue
                    
                    # Check if price is within budget
                    if price > 0 and price <= max_price:
                        # Get item link - try multiple selectors for different Amazon versions
                        link_element = None
                        link_selectors = [
                            '//h2//a',  # Standard Amazon
                            '//a[contains(@class, "a-link-normal")]',  # Any link with class
                            '//a[contains(@href, "/dp/")]',  # Any link to product page
                            '//a',  # Last resort: any link
                        ]
                        
                        for selector in link_selectors:
                            link_element = item.locator(selector).first
                            if link_element.count() > 0:
                                break
                        
                        link_count = link_element.count() if link_element else 0
                        
                        if link_count > 0:
                            item_url = link_element.get_attribute('href')
                            
                            # Make URL absolute if needed
                            if item_url and not item_url.startswith('http'):
                                item_url = f"https://www.amazon.com{item_url}"
                            
                            if item_url and item_url not in collected_urls:
                                # Get title for logging
                                title_element = item.locator(self.ITEM_TITLE).first
                                title = title_element.text_content() if title_element.count() > 0 else "Unknown"
                                
                                print(f"✓ Item {len(collected_urls) + 1}: {title[:50]}... - ${price}")
                                collected_urls.append(item_url)
                    else:
                        if price > max_price:
                            print(f"  Item {i}: Price ${price} exceeds budget ${max_price}")
                
                except Exception as e:
                    print(f"Error processing item {i}: {e}")
                    continue
            
            # Check if we need to go to next page
            if len(collected_urls) < max_items and current_page < max_pages:
                if self.has_next_page():
                    self.go_to_next_page()
                    current_page += 1
                else:
                    print("No more pages available")
                    break
            else:
                break
        
        print(f"\nCollected {len(collected_urls)} items within budget of ${max_price}")
        return collected_urls
    
    def has_next_page(self) -> bool:
        """
        Check if there is a next page available
        
        Returns:
            True if next page exists, False otherwise
        """
        return self.is_visible(self.NEXT_PAGE_BUTTON, timeout=3000)
    
    def go_to_next_page(self):
        """Navigate to next page of results"""
        if self.has_next_page():
            self.scroll_to_element(self.NEXT_PAGE_BUTTON)
            self.click_element(self.NEXT_PAGE_BUTTON)
            self.wait_for_load_state("domcontentloaded")
            time.sleep(2)  # Wait for page to settle
