#!/usr/bin/env python3
# run.py - LinkedIn Automation Launcher

import sys
import os
import time
from profile_manager import ProfileManager

def show_menu():
    """Display the main menu"""
    print("\n" + "="*50)
    print("LinkedIn Automation Tool")
    print("="*50)
    print("1. Test Setup")
    print("2. Create Sample Profiles CSV")
    print("3. Discover Film Critics (Google X-Ray)")
    print("4. Discover Custom Profiles")
    print("5. Run Invitations (Manual)")
    print("6. Run Follow-ups (Manual)")
    print("7. Start Automated Scheduler")
    print("8. View Invited Profiles")
    print("9. Exit")
    print("="*50)

def test_setup():
    """Run the setup test"""
    print("\nRunning setup test...")
    os.system("python test_setup.py")

def create_sample_csv():
    """Create a sample profiles CSV file"""
    print("\nCreating sample profiles CSV...")
    pm = ProfileManager()
    pm.create_sample_csv("profiles.csv")
    print("✅ Created profiles.csv")
    print("Please edit this file with real LinkedIn profile URLs")

def discover_film_critics():
    """Discover film critics using Google X-Ray search"""
    print("\nDiscovering film critics using Google X-Ray...")
    
    try:
        from profile_discovery import ProfileDiscovery
        
        discovery = ProfileDiscovery()
        
        # Get user input for number of results
        try:
            max_results = int(input("How many profiles to discover? (default: 30): ") or "30")
        except ValueError:
            max_results = 30
        
        print(f"Searching for film critics (max {max_results} profiles)...")
        
        # Discover film critics
        film_critics = discovery.discover_film_critics(max_results=max_results)
        film_critics = discovery.clean_profile_urls(film_critics)
        
        if film_critics:
            print(f"✅ Found {len(film_critics)} film critic profiles")
            
            # Save to JSON
            discovery.save_discovered_profiles(film_critics, "film_critics_profiles.json")
            
            # Merge with existing CSV
            discovery.merge_with_existing(film_critics)
            
            print("Profiles have been added to profiles.csv")
        else:
            print("❌ No film critic profiles found")
            
    except ImportError:
        print("❌ Profile discovery module not available")
    except Exception as e:
        print(f"❌ Error discovering profiles: {e}")

def discover_custom_profiles():
    """Discover profiles using custom search criteria"""
    print("\nCustom Profile Discovery")
    print("-" * 30)
    
    try:
        from profile_discovery import ProfileDiscovery
        
        discovery = ProfileDiscovery()
        
        # Get search criteria from user
        print("Enter search keywords (comma-separated):")
        print("Examples: 'film producer', 'movie director', 'cinema writer'")
        keywords_input = input("Keywords: ").strip()
        
        if not keywords_input:
            print("❌ No keywords provided")
            return
        
        keywords = [kw.strip() for kw in keywords_input.split(',')]
        
        try:
            max_results = int(input("How many profiles to discover? (default: 20): ") or "20")
        except ValueError:
            max_results = 20
        
        print(f"Searching for: {', '.join(keywords)}")
        
        # Discover profiles
        profiles = discovery.discover_by_role(keywords, max_results=max_results)
        profiles = discovery.clean_profile_urls(profiles)
        
        if profiles:
            print(f"✅ Found {len(profiles)} profiles")
            
            # Save to JSON
            filename = f"custom_profiles_{int(time.time())}.json"
            discovery.save_discovered_profiles(profiles, filename)
            
            # Merge with existing CSV
            discovery.merge_with_existing(profiles)
            
            print(f"Profiles saved to {filename} and added to profiles.csv")
        else:
            print("❌ No profiles found")
            
    except ImportError:
        print("❌ Profile discovery module not available")
    except Exception as e:
        print(f"❌ Error discovering profiles: {e}")

def run_invitations():
    """Run the invitation process manually"""
    print("\nRunning LinkedIn invitations...")
    
    # Check if profiles.csv exists
    if not os.path.exists("profiles.csv"):
        print("❌ profiles.csv not found. Please create it first (option 2).")
        return
    
    # Import and run
    from auto_invite import LinkedInAutomator
    from profile_manager import ProfileManager
    
    automator = LinkedInAutomator()
    pm = ProfileManager()
    
    profiles = pm.load_profiles_from_csv("profiles.csv")
    filtered_profiles = pm.filter_profiles(profiles)
    
    if filtered_profiles:
        print(f"Found {len(filtered_profiles)} profiles to invite")
        automator.run_invites(filtered_profiles)
    else:
        print("No new profiles to invite")

def run_followups():
    """Run the follow-up process manually"""
    print("\nRunning LinkedIn follow-ups...")
    
    from auto_invite import LinkedInAutomator
    
    automator = LinkedInAutomator()
    invited_profiles = automator.load_invited_profiles()
    
    followup_candidates = [
        url for url, data in invited_profiles.items() 
        if data["status"] == "invited"
    ]
    
    if followup_candidates:
        print(f"Found {len(followup_candidates)} profiles for follow-up")
        automator.run_followups(followup_candidates)
    else:
        print("No profiles ready for follow-up")

def start_scheduler():
    """Start the automated scheduler"""
    print("\nStarting automated scheduler...")
    print("This will run invitations daily at 9 AM and follow-ups at 2 PM")
    print("Press Ctrl+C to stop")
    
    try:
        from scheduler import LinkedInScheduler
        scheduler = LinkedInScheduler()
        scheduler.start()
    except KeyboardInterrupt:
        print("\nScheduler stopped by user")

def view_invited_profiles():
    """Display the list of invited profiles"""
    print("\nInvited Profiles:")
    print("-" * 50)
    
    try:
        import json
        with open("invited_profiles.json", "r") as f:
            invited_data = json.load(f)
        
        if not invited_data:
            print("No profiles have been invited yet.")
            return
        
        for url, data in invited_data.items():
            status = data.get("status", "unknown")
            timestamp = data.get("timestamp", "unknown")
            print(f"Status: {status.upper()}")
            print(f"URL: {url}")
            print(f"Time: {timestamp}")
            print("-" * 30)
            
    except FileNotFoundError:
        print("No invited profiles data found.")
    except Exception as e:
        print(f"Error reading invited profiles: {e}")

def main():
    """Main launcher function"""
    while True:
        show_menu()
        
        try:
            choice = input("\nEnter your choice (1-9): ").strip()
            
            if choice == "1":
                test_setup()
            elif choice == "2":
                create_sample_csv()
            elif choice == "3":
                discover_film_critics()
            elif choice == "4":
                discover_custom_profiles()
            elif choice == "5":
                run_invitations()
            elif choice == "6":
                run_followups()
            elif choice == "7":
                start_scheduler()
            elif choice == "8":
                view_invited_profiles()
            elif choice == "9":
                print("\nGoodbye!")
                break
            else:
                print("Invalid choice. Please enter a number between 1-9.")
                
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main() 