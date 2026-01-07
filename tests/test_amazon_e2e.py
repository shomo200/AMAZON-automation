"""
Amazon E2E Test Suite
Tests for Amazon shopping flow: search, add to cart, validate
"""
import pytest
import allure
from pages.amazon_e2e_flow import AmazonE2EFlow
from utils.config import load_test_data


# Load test data from YAML
test_data = load_test_data()
test_scenarios = test_data.get('test_scenarios', []) if test_data else []


@allure.feature('Amazon E2E Shopping')
@allure.story('Search and Add to Cart')
class TestAmazonE2E:
    """Test suite for Amazon end-to-end shopping flow"""
    
    @allure.title("Search items and add to cart - {search_term}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("scenario", test_scenarios, ids=[s['scenario_name'] for s in test_scenarios])
    def test_amazon_search_add_to_cart_data_driven(self, page, scenario):
        """
        Test: Search for items under price limit and add to cart (Data-Driven from YAML)
        
        Steps:
        1. Authenticate (guest mode)
        2. Search for items
        3. Collect items under max price
        4. Add items to cart
        5. Validate cart contents
        6. Assert cart total does not exceed budget
        """
        flow = AmazonE2EFlow(page)
        
        # Extract test data from scenario
        search_term = scenario['search_term']
        max_price = scenario['max_price']
        items_count = scenario['items_count']
        
        # Authentication (guest mode)
        auth_success = flow.authenticate(use_guest=True)
        assert auth_success, "Authentication failed"
        
        # Search and collect items
        collected_urls = flow.search_items_by_name_under_price(
            search_term=search_term,
            max_price=max_price,
            max_items=items_count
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
        
        # Assert cart total does not exceed budget
        budget_validation = flow.assert_cart_total_not_exceeds(
            max_price_per_item=max_price,
            items_count=added_count
        )
        assert budget_validation['success'], f"Cart total ${budget_validation['subtotal']:.2f} exceeds budget ${budget_validation['max_budget']:.2f}"
    
    @allure.title("Search items and add to cart - {search_term}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("search_term,max_price", [
        ("wireless mouse", 120),
        ("wireless keyboard", 150),
        ("bluetooth earphones", 150),
    ])
    def test_amazon_search_add_to_cart(self, page, search_term, max_price):
        """
        Test: Search for items under price limit and add to cart (Legacy test)
        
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
    
    @allure.title("Full flow test with budget validation")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_full_flow_complete(self, page):
        """
        Test: Complete E2E flow using execute_full_flow method
        
        Steps:
        1. Execute full flow (authenticate → search → add to cart → validate → assert budget)
        2. Verify success
        """
        flow = AmazonE2EFlow(page)
        
        result = flow.execute_full_flow(
            search_term="wireless mouse",
            max_price=120.0,
            target_items=2,
            use_login=False  # Guest mode
        )
        
        assert result['success'], result.get('message', 'Flow failed')
        assert result['collected_count'] > 0, "No items collected"
        assert result['added_count'] > 0, "No items added to cart"
        assert result['budget_validation']['success'], "Budget validation failed"
    
    @allure.title("Authentication test - Guest mode")
    @allure.severity(allure.severity_level.NORMAL)
    def test_authentication_guest_mode(self, page):
        """
        Test: Verify guest authentication works
        
        Steps:
        1. Authenticate as guest
        2. Verify success
        """
        flow = AmazonE2EFlow(page)
        
        auth_success = flow.authenticate(use_guest=True)
        assert auth_success, "Guest authentication failed"
