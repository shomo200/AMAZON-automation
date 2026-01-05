"""
Amazon E2E Flow Manager
Orchestrates the complete end-to-end flow: search, collect, add to cart, and validate
"""
from pages.amazon_home_page import AmazonHomePage
from pages.amazon_search_results_page import AmazonSearchResultsPage
from pages.amazon_product_page import AmazonProductPage
from pages.amazon_cart_page import AmazonCartPage
from typing import List
import time


class AmazonE2EFlow:
    """
    Main E2E flow manager following SRP
    Coordinates between different page objects to complete user journey
    """
    
    def __init__(self, page):
        """
        Initialize E2E flow with all page objects
        
        Args:
            page: Playwright Page object
        """
        self.page = page
        self.home_page = AmazonHomePage(page)
        self.search_page = AmazonSearchResultsPage(page)
        self.product_page = AmazonProductPage(page)
        self.cart_page = AmazonCartPage(page)
    
    def search_items_by_name_under_price(self, search_term: str, max_price: float, 
                                         max_items: int = 5) -> List[str]:
        """
        Core Function 1: Search for items and collect URLs under price threshold
        
        Args:
            search_term: Product name to search
            max_price: Maximum price per item
            max_items: Maximum number of items to collect (default 5)
            
        Returns:
            List of product URLs meeting criteria
        """
        print(f"\n{'='*60}")
        print(f"Starting search for: '{search_term}'")
        print(f"Max price: ${max_price}")
        print(f"Target items: {max_items}")
        print(f"{'='*60}\n")
        
        # Navigate to Amazon home page
        self.home_page.load()
        
        # Perform search
        self.home_page.search_for_item(search_term)
        
        # Collect items from search results
        collected_urls = self.search_page.search_items_by_name_under_price(
            search_term=search_term,
            max_price=max_price,
            max_items=max_items,
            max_pages=5
        )
        
        return collected_urls
    
    def add_items_to_cart(self, item_urls: List[str]) -> int:
        """
        Core Function 2: Add collected items to cart with variant handling
        
        Args:
            item_urls: List of product URLs to add
            
        Returns:
            Number of items successfully added
        """
        print(f"\n{'='*60}")
        print(f"Adding {len(item_urls)} items to cart")
        print(f"{'='*60}\n")
        
        added_count = 0
        
        for index, url in enumerate(item_urls, 1):
            try:
                print(f"\n[{index}/{len(item_urls)}] Processing item...")
                
                # Navigate to product page
                self.page.goto(url, wait_until="domcontentloaded")
                time.sleep(1)
                
                # Get product info
                title = self.product_page.get_product_title()
                price = self.product_page.get_product_price()
                print(f"Product: {title[:60]}...")
                print(f"Price: {price}")
                
                # Add to cart (handles variants automatically)
                if self.product_page.add_to_cart():
                    added_count += 1
                    print(f"Progress: {added_count}/{len(item_urls)} items added")
                else:
                    print(f"Warning: Could not add item {index}")
                
                time.sleep(1)  # Brief pause between items
                
            except Exception as e:
                print(f"✗ Error processing item {index}: {e}")
                continue
        
        print(f"\n{'='*60}")
        print(f"Successfully added {added_count} out of {len(item_urls)} items")
        print(f"{'='*60}\n")
        
        return added_count
    
    def validate_cart_and_checkout(self, expected_item_count: int) -> dict:
        """
        Core Function 3: Validate cart contents and prepare for checkout
        
        Args:
            expected_item_count: Expected number of items in cart
            
        Returns:
            Dictionary with validation results
        """
        print(f"\n{'='*60}")
        print("Validating cart contents")
        print(f"{'='*60}\n")
        
        # Navigate to cart
        self.cart_page.navigate_to_cart()
        time.sleep(2)
        
        # Get cart details
        cart_count = self.cart_page.get_cart_item_count()
        cart_items = self.cart_page.get_cart_items()
        subtotal = self.cart_page.get_subtotal()
        
        # Print cart summary
        print(f"\n📊 Cart Summary:")
        print(f"{'='*60}")
        print(f"Total items in cart: {cart_count}")
        print(f"Subtotal: ${subtotal:.2f}")
        print(f"\nItems:")
        for i, item in enumerate(cart_items, 1):
            print(f"  {i}. {item['title'][:50]}... - {item['price']}")
        print(f"{'='*60}\n")
        
        # Validate
        validation_passed = self.cart_page.validate_items_in_cart(expected_item_count)
        
        return {
            'success': validation_passed,
            'cart_count': cart_count,
            'expected_count': expected_item_count,
            'subtotal': subtotal,
            'items': cart_items
        }
    
    def execute_full_flow(self, search_term: str, max_price: float, 
                          target_items: int = 3) -> dict:
        """
        Execute complete E2E flow: search → add to cart → validate
        
        Args:
            search_term: Product to search for
            max_price: Maximum price per item
            target_items: Number of items to collect and add
            
        Returns:
            Dictionary with flow results
        """
        print(f"\n{'#'*60}")
        print(f"# STARTING FULL E2E FLOW")
        print(f"# Search: {search_term}")
        print(f"# Max Price: ${max_price}")
        print(f"# Target Items: {target_items}")
        print(f"{'#'*60}\n")
        
        try:
            # Step 1: Search and collect items
            collected_urls = self.search_items_by_name_under_price(
                search_term=search_term,
                max_price=max_price,
                max_items=target_items
            )
            
            if len(collected_urls) == 0:
                return {
                    'success': False,
                    'message': 'No items found matching criteria',
                    'collected_count': 0,
                    'added_count': 0
                }
            
            # Step 2: Add items to cart
            added_count = self.add_items_to_cart(collected_urls)
            
            if added_count == 0:
                return {
                    'success': False,
                    'message': 'No items were added to cart',
                    'collected_count': len(collected_urls),
                    'added_count': 0
                }
            
            # Step 3: Validate cart
            validation_result = self.validate_cart_and_checkout(added_count)
            
            print(f"\n{'#'*60}")
            print(f"# E2E FLOW COMPLETED")
            print(f"# Status: {'SUCCESS ✓' if validation_result['success'] else 'FAILED ✗'}")
            print(f"# Items collected: {len(collected_urls)}")
            print(f"# Items added: {added_count}")
            print(f"# Cart total: ${validation_result['subtotal']:.2f}")
            print(f"{'#'*60}\n")
            
            return {
                'success': validation_result['success'],
                'collected_count': len(collected_urls),
                'added_count': added_count,
                'cart_validation': validation_result
            }
            
        except Exception as e:
            print(f"\n✗ E2E Flow failed with error: {e}")
            return {
                'success': False,
                'message': f'Flow error: {str(e)}',
                'collected_count': 0,
                'added_count': 0
            }
