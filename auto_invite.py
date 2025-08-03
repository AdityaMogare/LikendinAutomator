# auto_invite.py
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import json
import os

import config
from templates import INVITE_BODY, FOLLOWUP_BODY

class LinkedInAutomator:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.invited_profiles = self.load_invited_profiles()
        
    def get_driver(self):
        """Initialize Chrome driver with user profile"""
        options = webdriver.ChromeOptions()
        # Use your existing Chrome profile so you're already logged in
        if config.CHROME_USER_DATA_DIR and os.path.exists(config.CHROME_USER_DATA_DIR):
            options.add_argument(f"--user-data-dir={config.CHROME_USER_DATA_DIR}")
        
        # Additional options for stability
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # (Optional) set headless for background runs
        # options.add_argument("--headless")
        
        self.driver = webdriver.Chrome(options=options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        self.wait = WebDriverWait(self.driver, 10)
        return self.driver

    def login_if_needed(self):
        """Login to LinkedIn if not already logged in"""
        # Check if credentials are set
        if not config.LINKEDIN_EMAIL or not config.LINKEDIN_PASSWORD:
            print("❌ LinkedIn credentials not set. Please set LI_EMAIL and LI_PASSWORD environment variables.")
            print("Example: export LI_EMAIL='your-email@example.com' && export LI_PASSWORD='your-password'")
            return False
            
        self.driver.get("https://www.linkedin.com/login")
        time.sleep(3)
        
        if "login" in self.driver.current_url:
            print("Logging in to LinkedIn...")
            try:
                # Fill email
                email_el = self.wait.until(EC.presence_of_element_located((By.ID, "username")))
                email_el.clear()
                email_el.send_keys(config.LINKEDIN_EMAIL)
                
                # Fill password
                pwd_el = self.driver.find_element(By.ID, "password")
                pwd_el.clear()
                pwd_el.send_keys(config.LINKEDIN_PASSWORD)
                pwd_el.send_keys(Keys.ENTER)
                
                # Wait for login to complete
                time.sleep(5)
                
                # Check if we're redirected to LinkedIn home
                if "linkedin.com/feed" in self.driver.current_url or "linkedin.com/checkpoint" not in self.driver.current_url:
                    print("Successfully logged in!")
                    return True
                else:
                    print("Login may have failed or requires 2FA")
                    return False
                    
            except Exception as e:
                print(f"Login failed: {e}")
                return False
        else:
            print("Already logged in to LinkedIn")
            return True

    def extract_name_from_url(self, profile_url):
        """Extract first name from LinkedIn profile URL"""
        try:
            # Extract name from URL like "linkedin.com/in/jane-doe-123456/"
            name_part = profile_url.split("/in/")[1].split("/")[0]
            # Remove numbers and get first part
            name_parts = name_part.split("-")
            first_name = name_parts[0].title()
            return first_name
        except:
            return "there"

    def send_invite(self, profile_url):
        """Send connection invite to a profile"""
        try:
            self.driver.get(profile_url)
            time.sleep(3)

            # Extract first name for personalization
            first_name = self.extract_name_from_url(profile_url)
            
            # First, try to find the Connect button directly
            connect_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(),'Connect')]")
            
            if not connect_buttons:
                # If no Connect button, look for "More" button
                more_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(),'More')]")
                
                if more_buttons:
                    print(f"Found 'More' button for {profile_url}, clicking...")
                    more_btn = more_buttons[0]
                    more_btn.click()
                    time.sleep(2)
                    
                    # After clicking More, look for "Connect" or "Join to view profile"
                    connect_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(),'Connect')]")
                    
                    if not connect_buttons:
                        # Look for "Join to view profile" which leads to sign in
                        join_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(),'Join to view profile')]")
                        if join_buttons:
                            print(f"Found 'Join to view profile' for {profile_url} - requires sign in")
                            join_btn = join_buttons[0]
                            join_btn.click()
                            time.sleep(2)
                            
                            # Handle sign in flow
                            return self.handle_sign_in_flow(profile_url, first_name)
                        else:
                            print(f"No Connect or Join button found after clicking More for {profile_url}")
                            return False
                else:
                    print(f"No Connect or More button found for {profile_url} - may already be connected")
                    return False
            
            # If we found Connect button, proceed with invitation
            connect_btn = connect_buttons[0]
            connect_btn.click()
            time.sleep(2)
            
            # Look for "Add a note" button
            try:
                add_note_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Add a note')]")))
                add_note_btn.click()
                time.sleep(2)
                
                # Enter personalized message
                textarea = self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "textarea")))
                msg = INVITE_BODY.format(first_name=first_name, my_first_name=config.MY_PROFILE["first_name"])
                textarea.clear()
                textarea.send_keys(msg)
                time.sleep(1)
                
                # Send the invite
                send_btn = self.driver.find_element(By.XPATH, "//button[contains(text(),'Send')]")
                send_btn.click()
                
                print(f"✅ Invited: {profile_url}")
                self.save_invited_profile(profile_url, "invited")
                return True
                
            except TimeoutException:
                # If no "Add a note" button, just send the basic invite
                send_btn = self.driver.find_element(By.XPATH, "//button[contains(text(),'Send')]")
                send_btn.click()
                print(f"✅ Invited (no note): {profile_url}")
                self.save_invited_profile(profile_url, "invited")
                return True
                
        except Exception as e:
            print(f"❌ Invite failed for {profile_url}: {e}")
            return False

    def handle_sign_in_flow(self, profile_url, first_name):
        """Handle the sign in flow when 'Join to view profile' is clicked"""
        try:
            print("Handling sign in flow...")
            
            # Look for sign in form
            email_field = self.wait.until(EC.presence_of_element_located((By.ID, "username")))
            password_field = self.driver.find_element(By.ID, "password")
            
            # Fill in credentials
            email_field.clear()
            email_field.send_keys(config.LINKEDIN_EMAIL)
            password_field.clear()
            password_field.send_keys(config.LINKEDIN_PASSWORD)
            
            # Submit the form
            password_field.send_keys(Keys.ENTER)
            time.sleep(5)
            
            # After sign in, we should be back on the profile page
            # Try to find Connect button again
            connect_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(),'Connect')]")
            
            if connect_buttons:
                connect_btn = connect_buttons[0]
                connect_btn.click()
                time.sleep(2)
                
                # Look for "Add a note" button
                try:
                    add_note_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Add a note')]")))
                    add_note_btn.click()
                    time.sleep(2)
                    
                    # Enter personalized message
                    textarea = self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "textarea")))
                    msg = INVITE_BODY.format(first_name=first_name, my_first_name=config.MY_PROFILE["first_name"])
                    textarea.clear()
                    textarea.send_keys(msg)
                    time.sleep(1)
                    
                    # Send the invite
                    send_btn = self.driver.find_element(By.XPATH, "//button[contains(text(),'Send')]")
                    send_btn.click()
                    
                    print(f"✅ Invited (after sign in): {profile_url}")
                    self.save_invited_profile(profile_url, "invited")
                    return True
                    
                except TimeoutException:
                    # If no "Add a note" button, just send the basic invite
                    send_btn = self.driver.find_element(By.XPATH, "//button[contains(text(),'Send')]")
                    send_btn.click()
                    print(f"✅ Invited (no note, after sign in): {profile_url}")
                    self.save_invited_profile(profile_url, "invited")
                    return True
            else:
                print(f"Still no Connect button after sign in for {profile_url}")
                return False
                
        except Exception as e:
            print(f"❌ Sign in flow failed for {profile_url}: {e}")
            return False

    def send_followup(self, profile_url):
        """Send follow-up message to connected profiles"""
        try:
            self.driver.get(profile_url)
            time.sleep(3)
            
            # Extract first name for personalization
            first_name = self.extract_name_from_url(profile_url)
            
            # Look for Message button
            try:
                msg_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Message')]")))
                msg_btn.click()
                time.sleep(2)
                
                # Enter message
                textarea = self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "textarea")))
                body = FOLLOWUP_BODY.format(first_name=first_name, **config.MY_PROFILE)
                textarea.clear()
                textarea.send_keys(body)
                time.sleep(1)
                
                # Send message
                textarea.send_keys(Keys.ENTER)
                time.sleep(2)
                
                print(f"✅ Followed up: {profile_url}")
                self.save_invited_profile(profile_url, "followed_up")
                return True
                
            except TimeoutException:
                print(f"No Message button found for {profile_url} - may not be connected yet")
                return False
                
        except Exception as e:
            print(f"❌ Follow-up failed for {profile_url}: {e}")
            return False

    def load_invited_profiles(self):
        """Load previously invited profiles from JSON file"""
        try:
            with open("invited_profiles.json", "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return {}

    def save_invited_profile(self, profile_url, status):
        """Save profile status to JSON file"""
        self.invited_profiles[profile_url] = {
            "status": status,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        with open("invited_profiles.json", "w") as f:
            json.dump(self.invited_profiles, f, indent=2)

    def run_invites(self, profiles_to_invite):
        """Run the invitation process"""
        print(f"Starting LinkedIn automation...")
        print(f"Profiles to invite: {len(profiles_to_invite)}")
        
        self.driver = self.get_driver()
        
        # Try to login
        if not self.login_if_needed():
            print("❌ Cannot proceed without successful login")
            self.driver.quit()
            return
        
        successful_invites = 0
        
        for i, url in enumerate(profiles_to_invite, 1):
            print(f"\n--- Processing {i}/{len(profiles_to_invite)} ---")
            
            if url in self.invited_profiles:
                print(f"Already processed: {url}")
                continue
                
            if self.send_invite(url):
                successful_invites += 1
            
            # Pacing to avoid detection
            time.sleep(5)
            
        print(f"\n✅ Completed! Successfully invited {successful_invites}/{len(profiles_to_invite)} profiles")
        self.driver.quit()

    def run_followups(self, profiles_to_followup):
        """Run the follow-up process"""
        print(f"Starting follow-up process...")
        print(f"Profiles to follow up: {len(profiles_to_followup)}")
        
        self.driver = self.get_driver()
        
        # Try to login
        if not self.login_if_needed():
            print("❌ Cannot proceed without successful login")
            self.driver.quit()
            return
        
        successful_followups = 0
        
        for i, url in enumerate(profiles_to_followup, 1):
            print(f"\n--- Following up {i}/{len(profiles_to_followup)} ---")
            
            if self.send_followup(url):
                successful_followups += 1
            
            # Pacing to avoid detection
            time.sleep(5)
            
        print(f"\n✅ Completed! Successfully followed up with {successful_followups}/{len(profiles_to_followup)} profiles")
        self.driver.quit()


if __name__ == "__main__":
    automator = LinkedInAutomator()
    
    # Example list—replace with your DB query or CSV read
    profiles_to_invite = [
        "https://www.linkedin.com/in/jane-doe-123456/",
        "https://www.linkedin.com/in/john-smith-789012/"
    ]
    
    # Run invitations
    automator.run_invites(profiles_to_invite)
    
    # Later on, for follow-ups (uncomment when ready):
    # accepted_profiles = [url for url, data in automator.invited_profiles.items() 
    #                     if data["status"] == "invited"]
    # automator.run_followups(accepted_profiles) 