"""
Amazon E2E Test Suite
Tests for Amazon shopping flow: search, add to cart, validate
"""
import pytest
import allure
from pages.amazon_e2e_flow import AmazonE2EFlow


@allure.feature('Amazon E2E Shopping')
@allure.story('Search and Add to Cart')
class TestAmazonE2E:
    """Test suite for Amazon end-to-end shopping flow"""
    
    @allure.title("Search items and add to cart - {search_term}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("search_term,max_price", [
        ("wireless mouse", 120),
        ("wireless keyboard", 150),
        ("bluetooth earphones", 150),
    ])
    def test_amazon_search_add_to_cart(self, page, search_term, max_price):
        """
        Test: Search for items under price limit and add to cart
        
        Steps:
        1. Search for items
        2. Collect items under max price
        3. Add items to cart
        4. Validate cart contents
        """
        flow = AmazonE2EFlow(page)
        
        # Search and collect items
        collected_urls = flow.search_items_by_name_under_price(
            search_term=search_term,
            max_price=max_price,
            max_items=3
        )
        
        # Verify items were found
        assert len(collected_urls) > 0, f"No items found for '{search_term}' under ${max_price}"
        
        # Add items to cart
        added_count = flow.add_items_to_cart(collected_urls)
        
        # Verify items were added
        assert added_count > 0, "No items were added to cart"
        
        # Validate cart
        validation = flow.validate_cart_and_checkout(added_count)
        assert validation['success'], "Cart validation failed"
    
    @allure.title("Search items only - {search_term}")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("search_term,max_price", [
        ("wireless mouse", 120),
        ("wireless keyboard", 150),
    ])
    def test_search_items_only(self, page, search_term, max_price):
        """
        Test: Search for items and verify results
        
        Steps:
        1. Search for items
        2. Collect items under price limit
        3. Verify at least one item was found
        """
        flow = AmazonE2EFlow(page)
        
        collected_urls = flow.search_items_by_name_under_price(
            search_term=search_term,
            max_price=max_price,
            max_items=5
        )
        
        assert len(collected_urls) > 0, f"No items found for '{search_term}' under ${max_price}"
        print(f"\n✓ Successfully found {len(collected_urls)} items")
    
    @allure.title("Full flow test")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_full_flow_complete(self, page):
        """
        Test: Complete E2E flow using execute_full_flow method
        
        Steps:
        1. Execute full flow (search → add to cart → validate)
        2. Verify success
        """
        flow = AmazonE2EFlow(page)
        
        result = flow.execute_full_flow(
            search_term="wireless mouse",
            max_price=120.0,
            target_items=2
        )
        
        assert result['success'], result.get('message', 'Flow failed')
        assert result['collected_count'] > 0, "No items collected"
        assert result['added_count'] > 0, "No items added to cart"
