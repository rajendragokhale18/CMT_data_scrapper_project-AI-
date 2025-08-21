import pandas as pd
from playwright.sync_api import sync_playwright
import re
import time
from typing import Dict, List

def analyze_excel_columns(df: pd.DataFrame) -> Dict:
    """Dynamically identify column purposes"""
    column_types = {
        'event_name': ['event', 'conference', 'name', 'title'],
        'location': ['location', 'city', 'state', 'country', 'venue'],
        'url': ['url', 'link', 'registration', 'website'],
        'date': ['date', 'time', 'when']
    }
    
    detected_columns = {}
    for col in df.columns:
        col_lower = col.lower()
        for col_type, keywords in column_types.items():
            if any(keyword in col_lower for keyword in keywords):
                detected_columns[col_type] = col
                break
    return detected_columns

def register_for_event(url: str, credentials: Dict) -> Dict:
    """Enhanced registration with detailed feedback"""
    result = {
        'url': url,
        'success': False,
        'steps': [],
        'screenshot': None
    }
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        try:
            # Step 1: Navigation
            result['steps'].append(f"🌐 Navigating to {url}")
            page.goto(url, timeout=60000)
            result['steps'].append("✓ Page loaded successfully")
            
            # Step 2: Field Identification
            email_fields = page.query_selector_all("input[type='email'], input[id*='email'], input[name*='email']")
            name_fields = page.query_selector_all("input[name*='name'], input[id*='name'], input[name*='fullname']")
            
            if not email_fields:
                result['steps'].append("⚠ No email field found")
            if not name_fields:
                result['steps'].append("⚠ No name field found")
            
            # Step 3: Form Filling
            if email_fields:
                email_fields[0].fill(credentials['email'])
                result['steps'].append("✓ Email field filled")
            if name_fields:
                name_fields[0].fill(credentials['name'])
                result['steps'].append("✓ Name field filled")
            
            # Step 4: Form Submission
            submit_buttons = page.query_selector_all(
                "button:has-text('Register'), button:has-text('Submit'), " +
                "input[type='submit'], input[value='Register']"
            )
            
            if submit_buttons:
                submit_buttons[0].click()
                result['steps'].append("✓ Submit button clicked")
                time.sleep(3)  # Wait for submission
                
                # Step 5: Verification
                page_content = page.content().lower()
                success_phrases = ["thank you", "confirmation", "success", "registered"]
                if any(phrase in page_content for phrase in success_phrases):
                    result['success'] = True
                    result['steps'].append("✅ Registration successful (confirmation detected)")
                else:
                    result['steps'].append("⚠ Registration submitted but no confirmation detected")
                
                # Take screenshot
                result['screenshot'] = f"registration_{int(time.time())}.png"
                page.screenshot(path=result['screenshot'])
                result['steps'].append(f"📸 Screenshot saved: {result['screenshot']}")
            else:
                result['steps'].append("❌ No submit button found")
                
        except Exception as e:
            result['steps'].append(f"❌ Error: {str(e)[:200]}")
        finally:
            context.close()
            browser.close()
    
    return result

def main():
    print("=== SMART EVENT REGISTRATION BOT ===")
    print("Now with real-time registration feedback!\n")
    
    # 1. File Loading
    excel_path = input("➤ Drag & drop your Excel file here: ").strip('"')
    try:
        df = pd.read_excel(excel_path)
        columns = analyze_excel_columns(df)
        
        if not all(k in columns for k in ['event_name', 'location', 'url']):
            print("\n❌ Error: Couldn't identify required columns in the Excel file")
            print("Detected columns:", columns)
            return
    except Exception as e:
        print(f"\n❌ Error loading Excel file: {str(e)}")
        return
    
    # 2. User Input
    prompt = input("\n➤ Describe events you want (e.g. 'software conferences in India'): ")
    email = input("➤ Your email: ").strip()
    name = input("➤ Your full name: ").strip()
    
    # 3. Event Filtering
    try:
        location = re.search(r'in\s+([A-Za-z\s]+)', prompt, re.I)
        location = location.group(1).strip() if location else ""
        
        keywords = re.findall(r'\b(software|tech|ai|data)\b', prompt, re.I)
        keyword_pattern = '|'.join(keywords) if keywords else ""
        
        filtered = df[
            df[columns['location']].str.contains(location, case=False, na=False) & 
            df[columns['event_name']].str.contains(keyword_pattern, case=False, na=False)
        ].copy()
        
        if filtered.empty:
            print("\n❌ No matching events found")
            return
            
        print(f"\n Found {len(filtered)} matching events:")
        print(filtered[[columns['event_name'], columns['location']]].to_string(index=False))
        
        # 4. Registration Process
        credentials = {'email': email, 'name': name}
        print("\n🔄 Starting registration process...")
        
        for i, (_, row) in enumerate(filtered.iterrows(), 1):
            print(f"\n\n=== EVENT {i}/{len(filtered)} ===")
            print(f"📌 {row[columns['event_name']]}")
            print(f"📍 {row[columns['location']]}")
            print(f"🔗 {row[columns['url']]}")
            
            result = register_for_event(row[columns['url']], credentials)
            
            print("\n".join(result['steps']))
            if result['success']:
                print("🎉 SUCCESSFULLY REGISTERED!")
            else:
                print("⚠ Please check this one manually")
            
            input("\nPress Enter to continue to next event...")
    
    except Exception as e:
        print(f"\n❌ Processing error: {str(e)}")

if __name__ == "__main__":
    main()