from playwright.sync_api import sync_playwright
import logging

def register_for_event(url, user_details, selectors_db):
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)  # Run browser in headless mode if needed
            page = browser.new_page()
            page.goto(url)

            # Select appropriate form fields based on the selectors_db
            page.fill(selectors_db['name_selector'], user_details['name'])
            page.fill(selectors_db['email_selector'], user_details['email'])
            page.click(selectors_db['submit_selector'])

            # Capture screenshot for debugging
            page.screenshot(path=f"{user_details['name']}_registration.png")

            browser.close()
            print(f"Registration completed for {user_details['name']} at {url}")
    except Exception as e:
        logging.error(f"Error during registration for {url}: {e}")
