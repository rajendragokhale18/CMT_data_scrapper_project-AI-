import pandas as pd
import re
import time
import requests
from bs4 import BeautifulSoup
import phonenumbers
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor, as_completed
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
import threading
import warnings
warnings.filterwarnings("ignore")

# Config
INPUT_EXCEL = r"C:\Users\91915\Desktop\event-bot_automation\conference_list.xlsx"
OUTPUT_EXCEL = r"conference_contacts_COMPLETE______111.xlsx"
MAX_THREADS = 10  # Increased parallelism
REQUEST_TIMEOUT = 20
MAX_RETRIES = 3
USE_SELENIUM = True

# Priority sections to crawl
PRIORITY_SECTIONS = [
    'contact', 'about', 'committee', 'organiz', 
    'speaker', 'regist', 'program', 'important'
]

# Regex patterns
EMAIL_REGEX = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b"
PHONE_REGEX = r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{2,3}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}\b"
DATE_REGEX = r"(?:\d{1,2}[-/]\d{1,2}[-/]\d{2,4})|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4}"

# Thread-safe driver management
driver_pool = []
driver_lock = threading.Lock()

def init_driver():
    """Initialize Selenium driver"""
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--disable-gpu")
    return webdriver.Chrome(options=chrome_options)

def get_driver():
    """Get driver from pool"""
    with driver_lock:
        if not driver_pool:
            return init_driver()
        return driver_pool.pop()

def return_driver(driver):
    """Return driver to pool"""
    with driver_lock:
        driver_pool.append(driver)

def extract_phones(text, region='IN'):
    """Advanced phone extraction"""
    phones = set()
    try:
        for match in phonenumbers.PhoneNumberMatcher(text, region):
            phones.add(phonenumbers.format_number(
                match.number,
                phonenumbers.PhoneNumberFormat.INTERNATIONAL
            ))
    except:
        pass
    phones.update(re.findall(PHONE_REGEX, text))
    return phones

def scrape_url(url, use_selenium=False):
    """Scrape a single URL with retries"""
    for attempt in range(MAX_RETRIES):
        try:
            if use_selenium:
                driver = get_driver()
                try:
                    driver.get(url)
                    time.sleep(2)
                    ActionChains(driver).move_to_element(
                        driver.find_element(By.TAG_NAME, 'body')
                    ).perform()
                    text = driver.find_element(By.TAG_NAME, 'body').text
                    return {
                        "text": text,
                        "soup": BeautifulSoup(driver.page_source, 'html.parser'),
                        "method": "selenium"
                    }
                finally:
                    return_driver(driver)
            else:
                response = requests.get(url, timeout=REQUEST_TIMEOUT, verify=False)
                soup = BeautifulSoup(response.text, 'html.parser')
                return {
                    "text": soup.get_text(separator=" ", strip=True),
                    "soup": soup,
                    "method": "requests"
                }
        except Exception as e:
            if attempt == MAX_RETRIES - 1:
                print(f"⚠️ Failed {url} after {MAX_RETRIES} attempts: {str(e)}")
                return None
            time.sleep(2 ** attempt)  # Exponential backoff

def find_section_links(soup, base_url):
    """Find all relevant section links"""
    sections = set()
    for a in soup.find_all('a', href=True):
        href = a['href'].lower()
        for section in PRIORITY_SECTIONS:
            if section in href or section in a.text.lower():
                full_url = urljoin(base_url, a['href'])
                sections.add(full_url)
    return list(sections)

def extract_from_page(result):
    """Extract data from page content"""
    if not result:
        return set(), set(), set()
    
    emails = set(re.findall(EMAIL_REGEX, result['text'], re.I))
    phones = extract_phones(result['text'])
    dates = set(re.findall(DATE_REGEX, result['text'], re.I))
    
    # Additional extraction from HTML
    if result['soup']:
        for tag in result['soup'].find_all(['span', 'div', 'p']):
            text = tag.get_text()
            emails.update(re.findall(EMAIL_REGEX, text, re.I))
            phones.update(extract_phones(text))
            dates.update(re.findall(DATE_REGEX, text, re.I))
    
    return emails, phones, dates

def process_conference(conference):
    """Process a conference with all sections"""
    name = conference['Name']
    url = conference['External URL']
    print(f"\n🔍 Processing: {name}")
    
    all_emails = set()
    all_phones = set()
    all_dates = set()
    
    # First try main URL
    main_result = scrape_url(url, use_selenium=False)
    if main_result:
        emails, phones, dates = extract_from_page(main_result)
        all_emails.update(emails)
        all_phones.update(phones)
        all_dates.update(dates)
        
        # Find and process section links
        section_links = find_section_links(main_result['soup'], url)
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(scrape_url, link) for link in section_links]
            for future in as_completed(futures):
                section_result = future.result()
                if section_result:
                    emails, phones, dates = extract_from_page(section_result)
                    all_emails.update(emails)
                    all_phones.update(phones)
                    all_dates.update(dates)
    
    # Fallback to Selenium if enabled and no data
    if USE_SELENIUM and (not all_emails or not all_phones):
        print(f"🔄 Trying Selenium for {name}")
        selenium_result = scrape_url(url, use_selenium=True)
        if selenium_result:
            emails, phones, dates = extract_from_page(selenium_result)
            all_emails.update(emails)
            all_phones.update(phones)
            all_dates.update(dates)
    
    return {
        "Conference Name": name,
        "Start Date": conference['Start Date'],
        "Location": conference['Location'],
        "URL": url,
        "Emails": "; ".join(list(all_emails)[:10]) if all_emails else "Not found",
        "Phones": "; ".join(list(all_phones)[:5]) if all_phones else "Not found",
        "Important Dates": "; ".join(list(all_dates)[:5]) if all_dates else "Not found",
        "Sections Crawled": len(section_links) if 'section_links' in locals() else 0
    }

def main():
    print("🚀 Starting COMPLETE conference scraper...")
    
    # Read input
    df = pd.read_excel(INPUT_EXCEL)
    conferences = df.to_dict('records')
    
    # Process conferences in parallel
    results = []
    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        futures = [executor.submit(process_conference, conf) for conf in conferences]
        
        for future in as_completed(futures):
            results.append(future.result())
            # Save progress periodically
            if len(results) % 5 == 0:
                pd.DataFrame(results).to_excel("progress_" + OUTPUT_EXCEL, index=False)
    
    # Final save
    pd.DataFrame(results).to_excel(OUTPUT_EXCEL, index=False)
    print(f"\n✅ Saved complete results to {OUTPUT_EXCEL}")

if __name__ == "__main__":
    try:
        main()
    finally:
        # Clean up Selenium drivers
        for driver in driver_pool:
            driver.quit()