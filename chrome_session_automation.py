#!/usr/bin/env python3
# chrome_session_automation.py
# Connect to existing Chrome session instead of opening new window

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import pandas as pd
import json

import config
from templates import INVITE_BODY

class ChromeSessionAutomation:
    def __init__(self):
        self.driver = None
        self.wait = None
        
    def connect_to_existing_chrome(self):
        """Connect to existing Chrome session instead of opening new window"""
        try:
            # Connect to existing Chrome session
            options = webdriver.ChromeOptions()
            options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
            
            print("🔗 Attempting to connect to existing Chrome session...")
            self.driver = webdriver.Chrome(options=options)
            self.wait = WebDriverWait(self.driver, 10)
            
            print("✅ Successfully connected to existing Chrome session!")
            return True
            
        except Exception as e:
            print(f"❌ Could not connect to existing Chrome: {e}")
            print("\n💡 To enable Chrome debugging:")
            print("1. Close all Chrome windows")
            print("2. Open Terminal and run:")
            print("   /Applications/Google\\ Chrome.app/Contents/MacOS/Google\\ Chrome --remote-debugging-port=9222")
            print("3. Then run this script again")
            return False
    
    def check_linkedin_login(self):
        """Check if LinkedIn is open and logged in"""
        try:
            # Get current URL
            current_url = self.driver.current_url
            
            if "linkedin.com" in current_url:
                print(f"✅ Currently on LinkedIn: {current_url}")
                
                # Check if logged in by looking for feed elements
                try:
                    self.driver.find_element(By.XPATH, "//div[contains(@class, 'feed')]")
                    print("✅ Appears to be logged into LinkedIn")
                    return True
                except:
                    print("⚠️ On LinkedIn but may not be logged in")
                    return False
            else:
                print(f"⚠️ Not on LinkedIn (currently on: {current_url})")
                print("🔗 Navigating to LinkedIn...")
                self.driver.get("https://www.linkedin.com/feed/")
                time.sleep(3)
                return self.check_linkedin_login()
                
        except Exception as e:
            print(f"❌ Error checking LinkedIn status: {e}")
            return False
    
    def extract_name_from_url(self, profile_url):
        """Extract first name from LinkedIn profile URL"""
        try:
            name_part = profile_url.split("/in/")[1].split("/")[0]
            name_parts = name_part.split("-")
            first_name = name_parts[0].title()
            return first_name
        except:
            return "there"
    
    def send_connection_request(self, profile_url):
        """Send connection request to a profile"""
        try:
            print(f"\n🔗 Processing: {profile_url}")
            
            # Navigate to profile
            self.driver.get(profile_url)
            time.sleep(3)
            
            # Extract first name for personalization
            first_name = self.extract_name_from_url(profile_url)
            print(f"👤 Extracted name: {first_name}")
            
            # Look for Connect button
            connect_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(),'Connect')]")
            
            if connect_buttons:
                print("✅ Found Connect button")
                connect_btn = connect_buttons[0]
                connect_btn.click()
                time.sleep(2)
                
                # Look for "Add a note" button
                try:
                    add_note_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Add a note')]")))
                    print("✅ Found Add a note button")
                    add_note_btn.click()
                    time.sleep(2)
                    
                    # Enter personalized message
                    textarea = self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "textarea")))
                    msg = INVITE_BODY.format(first_name=first_name, my_first_name=config.MY_PROFILE["first_name"])
                    
                    print(f"💬 Sending message: {msg[:50]}...")
                    textarea.clear()
                    textarea.send_keys(msg)
                    time.sleep(1)
                    
                    # Send the invite
                    send_btn = self.driver.find_element(By.XPATH, "//button[contains(text(),'Send')]")
                    send_btn.click()
                    
                    print(f"✅ Connection request sent to {first_name}")
                    return True
                    
                except TimeoutException:
                    print("⚠️ No Add a note button found, sending basic invite")
                    send_btn = self.driver.find_element(By.XPATH, "//button[contains(text(),'Send')]")
                    send_btn.click()
                    print(f"✅ Basic connection request sent to {first_name}")
                    return True
                    
            else:
                # Look for "More" button
                more_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(),'More')]")
                
                if more_buttons:
                    print("🔍 Found More button, clicking...")
                    more_btn = more_buttons[0]
                    more_btn.click()
                    time.sleep(2)
                    
                    # Look for Connect after clicking More
                    connect_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(),'Connect')]")
                    
                    if connect_buttons:
                        print("✅ Found Connect button after clicking More")
                        connect_btn = connect_buttons[0]
                        connect_btn.click()
                        time.sleep(2)
                        
                        # Try to add note
                        try:
                            add_note_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Add a note')]")))
                            add_note_btn.click()
                            time.sleep(2)
                            
                            textarea = self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "textarea")))
                            msg = INVITE_BODY.format(first_name=first_name, my_first_name=config.MY_PROFILE["first_name"])
                            
                            print(f"💬 Sending message: {msg[:50]}...")
                            textarea.clear()
                            textarea.send_keys(msg)
                            time.sleep(1)
                            
                            send_btn = self.driver.find_element(By.XPATH, "//button[contains(text(),'Send')]")
                            send_btn.click()
                            
                            print(f"✅ Connection request sent to {first_name}")
                            return True
                            
                        except TimeoutException:
                            send_btn = self.driver.find_element(By.XPATH, "//button[contains(text(),'Send')]")
                            send_btn.click()
                            print(f"✅ Basic connection request sent to {first_name}")
                            return True
                    else:
                        print("❌ No Connect button found after clicking More")
                        return False
                else:
                    print("❌ No Connect or More button found - may already be connected")
                    return False
                    
        except Exception as e:
            print(f"❌ Error sending connection request: {e}")
            return False
    
    def load_profiles_from_csv(self, csv_file="profiles.csv"):
        """Load LinkedIn profile URLs from CSV file"""
        try:
            df = pd.read_csv(csv_file)
            
            # Look for URL column
            url_columns = [col for col in df.columns if any(keyword in col.lower() 
                          for keyword in ['url', 'linkedin', 'profile', 'link'])]
            
            if not url_columns:
                print("❌ No URL column found in CSV")
                return []
                
            url_column = url_columns[0]
            print(f"📊 Using column: {url_column}")
            
            # Extract URLs
            urls = []
            for url in df[url_column].dropna():
                url = str(url).strip()
                if 'linkedin.com/in/' in url:
                    if not url.startswith('http'):
                        url = 'https://www.linkedin.com/in/' + url.split('linkedin.com/in/')[-1]
                    urls.append(url)
                    
            print(f"📋 Loaded {len(urls)} LinkedIn profile URLs")
            return urls
            
        except Exception as e:
            print(f"❌ Error loading CSV: {e}")
            return []
    
    def run_automation(self):
        """Main automation function"""
        print("🚀 Starting Chrome Session LinkedIn Automation")
        print("=" * 50)
        
        # Connect to existing Chrome
        if not self.connect_to_existing_chrome():
            return
        
        # Check LinkedIn login
        if not self.check_linkedin_login():
            print("❌ Please log into LinkedIn in your existing Chrome window")
            print("   Then run this script again")
            return
        
        # Load profiles from CSV
        profiles = self.load_profiles_from_csv()
        
        if not profiles:
            print("❌ No profiles found in CSV file")
            return
        
        print(f"\n🎯 Found {len(profiles)} profiles to process")
        
        # Process each profile
        successful_requests = 0
        
        for i, profile_url in enumerate(profiles, 1):
            print(f"\n--- Processing {i}/{len(profiles)} ---")
            
            if self.send_connection_request(profile_url):
                successful_requests += 1
            
            # Pacing between requests
            if i < len(profiles):
                print("⏳ Waiting 5 seconds before next request...")
                time.sleep(5)
        
        print(f"\n🎉 Automation Complete!")
        print(f"✅ Successfully sent {successful_requests}/{len(profiles)} connection requests")
        print("\n🔍 Your Chrome window will remain open")

def main():
    """Main function"""
    automation = ChromeSessionAutomation()
    automation.run_automation()

if __name__ == "__main__":
    main() 