"""
Amazon Login Page Object
Handles user authentication and login functionality
"""
from pages.base_page import BasePage
from utils.config import AMAZON_BASE_URL
import time


class AmazonLoginPage(BasePage):
    """Amazon Login Page class for authentication"""
    
    # Locators (XPath)
    SIGN_IN_BUTTON = '//a[@id="nav-link-accountList"]'
    EMAIL_INPUT = '//input[@id="ap_email"]'
    CONTINUE_BUTTON = '//input[@id="continue"]'
    PASSWORD_INPUT = '//input[@id="ap_password"]'
    SIGN_IN_SUBMIT = '//input[@id="signInSubmit"]'
    ERROR_MESSAGE = '//div[@id="auth-error-message-box"]'
    ACCOUNT_NAME = '//span[@id="nav-link-accountList-nav-line-1"]'
    CAPTCHA = '//div[contains(@class, "a-row") and contains(@class, "a-text-center")]//img'
    
    # Guest checkout
    GUEST_EMAIL_INPUT = '//input[@name="email"]'
    
    def __init__(self, page):
        """
        Initialize Amazon Login Page
        
        Args:
            page: Playwright Page object
        """
        super().__init__(page)
        self.url = f"{AMAZON_BASE_URL}/ap/signin"
    
    def navigate_to_login(self):
        """Navigate to login page"""
        try:
            # Click on sign-in button from home page
            if self.is_visible(self.SIGN_IN_BUTTON, timeout=5000):
                self.click_element(self.SIGN_IN_BUTTON)
                self.wait_for_load_state("domcontentloaded")
                time.sleep(2)
                return True
        except Exception as e:
            print(f"Could not navigate to login: {e}")
        return False
    
    def login(self, email: str, password: str) -> bool:
        """
        Perform login with email and password
        
        Args:
            email: User email address
            password: User password
            
        Returns:
            True if login successful, False otherwise
        """
        try:
            print(f"\n🔐 Attempting login for: {email}")
            
            # Navigate to login page
            if not self.navigate_to_login():
                print("Failed to navigate to login page")
                return False
            
            # Enter email
            if self.is_visible(self.EMAIL_INPUT, timeout=5000):
                self.fill_input(self.EMAIL_INPUT, email)
                print("✓ Email entered")
            else:
                print("✗ Email input not found")
                return False
            
            # Click continue
            if self.is_visible(self.CONTINUE_BUTTON, timeout=3000):
                self.click_element(self.CONTINUE_BUTTON)
                time.sleep(2)
            
            # Check for CAPTCHA
            if self.is_visible(self.CAPTCHA, timeout=3000):
                print("⚠️  CAPTCHA detected - manual intervention required")
                print("Please solve the CAPTCHA manually and press Enter...")
                input()
            
            # Enter password
            if self.is_visible(self.PASSWORD_INPUT, timeout=5000):
                self.fill_input(self.PASSWORD_INPUT, password)
                print("✓ Password entered")
            else:
                print("✗ Password input not found")
                return False
            
            # Click sign in
            if self.is_visible(self.SIGN_IN_SUBMIT, timeout=3000):
                self.click_element(self.SIGN_IN_SUBMIT)
                time.sleep(3)
            
            # Check for errors
            if self.is_visible(self.ERROR_MESSAGE, timeout=3000):
                error_text = self.get_text(self.ERROR_MESSAGE)
                print(f"✗ Login failed: {error_text}")
                return False
            
            # Verify login success
            if self.is_logged_in():
                print("✓ Login successful!")
                return True
            else:
                print("✗ Login verification failed")
                return False
                
        except Exception as e:
            print(f"✗ Login failed with error: {e}")
            return False
    
    def is_logged_in(self) -> bool:
        """
        Check if user is currently logged in
        
        Returns:
            True if logged in, False otherwise
        """
        try:
            # Check if account name is visible (not "Hello, Sign in")
            if self.is_visible(self.ACCOUNT_NAME, timeout=5000):
                account_text = self.get_text(self.ACCOUNT_NAME)
                # If it says "Hello, Sign in" - not logged in
                if "sign in" in account_text.lower():
                    return False
                # Any other text (like "Hello, John") means logged in
                return True
        except Exception as e:
            print(f"Could not verify login status: {e}")
        return False
    
    def proceed_as_guest(self) -> bool:
        """
        Proceed with checkout as guest (no login required)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            print("\n👤 Proceeding as guest (no authentication)")
            # For Amazon, shopping cart works without login
            # Items are stored in session cookies
            print("✓ Guest mode enabled - no login required for shopping")
            return True
        except Exception as e:
            print(f"✗ Guest mode failed: {e}")
            return False
    
    def logout(self) -> bool:
        """
        Logout from Amazon account
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Hover over account & lists
            if self.is_visible(self.SIGN_IN_BUTTON, timeout=5000):
                account_element = self.get_element(self.SIGN_IN_BUTTON)
                account_element.hover()
                time.sleep(1)
                
                # Click sign out
                sign_out_link = '//a[@id="nav-item-signout"]'
                if self.is_visible(sign_out_link, timeout=3000):
                    self.click_element(sign_out_link)
                    time.sleep(2)
                    print("✓ Logged out successfully")
                    return True
        except Exception as e:
            print(f"Logout failed: {e}")
        return False
