from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import pandas as pd

import config
from templates import INVITE_BODY

class WorkingLinkedInAutomation:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.service = None
        
    def setup_driver(self):
        """Setup Chrome driver with webdriver-manager and optional profile"""
        options = webdriver.ChromeOptions()
        
        # Optionally reuse a minimal Chrome profile
        if config.CHROME_USER_DATA_DIR:
            options.add_argument(f"--user-data-dir={config.CHROME_USER_DATA_DIR}")
        
        # Headless (uncomment to run without UI)
        # options.add_argument('--headless=new')
        # Faster page load strategy
        options.page_load_strategy = 'eager'

        # Stealth / stability flags
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        print("🔧 Installing and setting up ChromeDriver...")
        self.service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=self.service, options=options)
        self.wait = WebDriverWait(self.driver, 15)

        # Log versions
        print(f"🚀 Using ChromeDriver: {self.service.path}")
        print(f"🚀 Browser version: {self.driver.capabilities.get('browserVersion')}")
        print("✅ Chrome driver setup complete")
        return self.driver
    
    def check_login_status(self):
        """Check if already logged into LinkedIn"""
        try:
            print("🔍 Checking LinkedIn login status...")
            self.driver.get("https://www.linkedin.com/feed/")
            # Wait for feed or login redirect
            time.sleep(3)
            if "linkedin.com/feed" in self.driver.current_url:
                print("✅ Already logged into LinkedIn")
                return True
            else:
                print("❌ Not logged into LinkedIn")
                return False
        except Exception as e:
            print(f"❌ Error checking login status: {e}")
            return False

    def extract_name_from_url(self, profile_url):
        """Extract first name from LinkedIn profile URL"""
        try:
            name_part = profile_url.split("/in/")[1].split("/")[0]
            first_name = name_part.split("-")[0].title()
            return first_name
        except:
            return "there"
    
    def send_connection_request(self, profile_url):
        """Send connection request to a profile"""
        try:
            print(f"\n🔗 Processing: {profile_url}")
            self.driver.get(profile_url)
            # Wait for Connect button to appear
            connect_btn = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Connect') or contains(.,'Connect') or contains(text(),'Follow')]"))
            )
            first_name = self.extract_name_from_url(profile_url)
            print(f"👤 Extracted name: {first_name}")

            connect_btn.click()
            time.sleep(1)

            # Try to add note
            try:
                add_note = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Add a note')]") )
                )
                add_note.click()
                time.sleep(1)
                textarea = self.wait.until(
                    EC.presence_of_element_located((By.TAG_NAME, "textarea"))
                )
                msg = INVITE_BODY.format(
                    first_name=first_name,
                    my_first_name=config.MY_PROFILE['first_name']
                )
                print(f"💬 Sending message: {msg[:50]}…")
                textarea.clear()
                textarea.send_keys(msg)
                time.sleep(1)
                send_btn = self.driver.find_element(By.XPATH, "//button[contains(text(),'Send')]")
                send_btn.click()
                print(f"✅ Connection request sent to {first_name}")
                return True
            except TimeoutException:
                print("⚠️ No note option; sent basic invite")
                # Fall back to basic invite
                send_btn = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Send')]") )
                )
                send_btn.click()
                print(f"✅ Basic connection request sent to {first_name}")
                return True

        except Exception as e:
            print(f"❌ Error sending connection request: {e}")
            return False
    
    def load_profiles_from_csv(self, csv_file="profiles.csv"):
        """Load LinkedIn profile URLs from CSV file"""
        try:
            df = pd.read_csv(csv_file)
            # Detect URL column
            url_cols = [c for c in df.columns if 'linkedin.com' in c.lower() or 'url' in c.lower()]
            if not url_cols:
                print("❌ No URL column found in CSV")
                return []
            urls = df[url_cols[0]].dropna().astype(str).tolist()
            print(f"📋 Loaded {len(urls)} LinkedIn profile URLs")
            return [u.strip() for u in urls]
        except Exception as e:
            print(f"❌ Error loading CSV: {e}")
            return []

    def run_automation(self):
        print("🚀 Starting Working LinkedIn Automation")
        print("="*50)
        self.setup_driver()

        if not self.check_login_status():
            print("❌ Please log into LinkedIn manually, then press Enter...")
            input()

        profiles = self.load_profiles_from_csv()
        if not profiles:
            print("❌ No profiles; exiting")
            self.driver.quit()
            return

        successful = 0
        for i, url in enumerate(profiles, 1):
            print(f"\n--- Processing {i}/{len(profiles)} ---")
            if self.send_connection_request(url):
                successful += 1
            if i < len(profiles): time.sleep(5)

        print(f"\n🎉 Done! Sent {successful}/{len(profiles)} requests.")
        print("Press Enter to close browser...")
        input()
        self.driver.quit()

if __name__ == "__main__":
    WorkingLinkedInAutomation().run_automation()