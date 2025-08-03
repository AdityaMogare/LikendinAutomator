#!/usr/bin/env python3
# manual_linkedin_guide.py
# Manual guide for sending LinkedIn connection requests

import pandas as pd
import config
from templates import INVITE_BODY

def show_manual_guide():
    """Show manual guide for LinkedIn connection requests"""
    
    print("🔗 MANUAL LINKEDIN CONNECTION GUIDE")
    print("=" * 50)
    
    # Load profiles from CSV
    try:
        df = pd.read_csv("profiles.csv")
        url_column = [col for col in df.columns if 'url' in col.lower()][0]
        profiles = df[url_column].dropna().tolist()
        
        print(f"\n📋 Found {len(profiles)} profiles in profiles.csv:")
        for i, profile in enumerate(profiles, 1):
            print(f"{i}. {profile}")
            
    except Exception as e:
        print(f"❌ Error loading profiles: {e}")
        profiles = []
    
    print("\n" + "=" * 50)
    print("📝 STEP-BY-STEP INSTRUCTIONS:")
    print("=" * 50)
    
    print("\n1️⃣ OPEN LINKEDIN")
    print("   - Go to https://www.linkedin.com")
    print("   - Make sure you're logged in")
    
    print("\n2️⃣ FOR EACH PROFILE:")
    for i, profile_url in enumerate(profiles, 1):
        print(f"\n   Profile {i}: {profile_url}")
        
        # Extract name for personalization
        try:
            name_part = profile_url.split("/in/")[1].split("/")[0]
            name_parts = name_part.split("-")
            first_name = name_parts[0].title()
        except:
            first_name = "there"
        
        # Generate personalized message
        message = INVITE_BODY.format(first_name=first_name, my_first_name=config.MY_PROFILE["first_name"])
        
        print(f"   👤 Name: {first_name}")
        print(f"   💬 Message: {message}")
        
        print(f"\n   Steps for Profile {i}:")
        print(f"   a) Click the profile link above")
        print(f"   b) Look for 'Connect' button")
        print(f"   c) If not visible, click 'More' button")
        print(f"   d) Click 'Connect' from dropdown")
        print(f"   e) Click 'Add a note'")
        print(f"   f) Copy and paste this message:")
        print(f"      '{message}'")
        print(f"   g) Click 'Send'")
        print(f"   h) Wait 5 seconds before next profile")
    
    print("\n" + "=" * 50)
    print("🎯 QUICK COPY MESSAGES:")
    print("=" * 50)
    
    for i, profile_url in enumerate(profiles, 1):
        try:
            name_part = profile_url.split("/in/")[1].split("/")[0]
            name_parts = name_part.split("-")
            first_name = name_parts[0].title()
        except:
            first_name = "there"
        
        message = INVITE_BODY.format(first_name=first_name, my_first_name=config.MY_PROFILE["first_name"])
        
        print(f"\n📋 Profile {i} ({first_name}):")
        print("-" * 30)
        print(message)
        print("-" * 30)
    
    print("\n" + "=" * 50)
    print("💡 TIPS:")
    print("=" * 50)
    print("✅ Send max 50-100 invites per day")
    print("✅ Wait 5-10 seconds between invites")
    print("✅ Personalize messages when possible")
    print("✅ Monitor your account for any warnings")
    print("✅ Keep track of who you've invited")

def show_automated_alternative():
    """Show alternative automated approach"""
    print("\n" + "=" * 50)
    print("🤖 AUTOMATED ALTERNATIVE:")
    print("=" * 50)
    print("If you want to try automation again:")
    print("1. Make sure you're logged into LinkedIn in Chrome")
    print("2. Run: python simple_linkedin_automation.py")
    print("3. The script will use your existing Chrome session")
    print("4. It will automatically navigate and send requests")

if __name__ == "__main__":
    show_manual_guide()
    show_automated_alternative() 