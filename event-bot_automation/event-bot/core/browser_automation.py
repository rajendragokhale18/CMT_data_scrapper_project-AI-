from playwright.sync_api import sync_playwright, TimeoutError
import time
from typing import Dict, Optional
import os

class BrowserAutomator:
    def __init__(self, headless: bool = False):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            headless=headless,
            args=["--start-maximized"],
            slow_mo=500  # Adds delay between actions for visibility
        )
        self.context = self.browser.new_context(viewport={'width': 1920, 'height': 1080})
        self.page = self.context.new_page()
        
        # Site-specific selectors database
        self.selectors_db = {
            "default": {
                "email": ["input[type='email']", "input[id*='email']"],
                "name": ["input[name*='name']", "input[id*='name']"],
                "submit": ["button:has-text('Register')", "input[value='Register']"]
            },
            "acss.cucse.org": {
                "email": ["input#email"],
                "name": ["input#fullname"],
                "submit": ["button.register-btn"]
            }
        }

    def _get_selectors(self, url: str) -> Dict:
        """Get appropriate selectors for the current URL"""
        for domain in self.selectors_db:
            if domain in url:
                return self.selectors_db[domain]
        return self.selectors_db["default"]

    def _try_actions(self, selectors: list, action: str, value: Optional[str] = None) -> bool:
        """Attempt multiple selector variations for robustness"""
        for selector in selectors:
            try:
                if self.page.wait_for_selector(selector, timeout=5000):
                    if action == "fill":
                        self.page.fill(selector, value)
                    elif action == "click":
                        self.page.click(selector)
                    return True
            except TimeoutError:
                continue
        return False

    def register(self, url: str, credentials: Dict) -> Dict:
        """Enhanced registration flow with smart recovery"""
        result = {
            "url": url,
            "success": False,
            "screenshot": None,
            "log": []
        }

        try:
            # Step 1: Navigation
            result["log"].append(f"🌐 Navigating to {url}")
            self.page.goto(url, timeout=60000)
            result["log"].append("✓ Page loaded")

            # Step 2: Field filling
            selectors = self._get_selectors(url)
            
            # Email field
            if self._try_actions(selectors["email"], "fill", credentials["email"]):
                result["log"].append("✓ Email filled")
            else:
                result["log"].append("⚠ No email field detected")

            # Name field
            if self._try_actions(selectors["name"], "fill", credentials["name"]):
                result["log"].append("✓ Name filled")
            else:
                result["log"].append("⚠ No name field detected")

            # Step 3: Form submission
            if self._try_actions(selectors["submit"], "click"):
                result["log"].append("✓ Submit clicked")
                time.sleep(3)  # Wait for submission

                # Verification
                if any(word in self.page.content().lower() 
                      for word in ["thank you", "confirmation"]):
                    result["success"] = True
                    result["log"].append("✅ Confirmation detected")
                else:
                    result["log"].append("⚠ No confirmation detected")

            else:
                result["log"].append("❌ No submit button found")

            # Capture proof
            screenshot_path = f"registration_{int(time.time())}.png"
            self.page.screenshot(path=screenshot_path)
            result["screenshot"] = screenshot_path
            result["log"].append(f"📸 Screenshot saved: {screenshot_path}")

        except Exception as e:
            result["log"].append(f"❌ Critical error: {str(e)[:200]}")

        return result

    def __del__(self):
        """Cleanup resources"""
        self.context.close()
        self.browser.close()
        self.playwright.stop()