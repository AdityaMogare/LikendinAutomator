# test_setup.py
import os
import sys

def test_imports():
    """Test that all required modules can be imported"""
    print("Testing imports...")
    
    try:
        import selenium
        print("✅ Selenium imported successfully")
    except ImportError as e:
        print(f"❌ Selenium import failed: {e}")
        return False
    
    try:
        import pandas
        print("✅ Pandas imported successfully")
    except ImportError as e:
        print(f"❌ Pandas import failed: {e}")
        return False
    
    try:
        from apscheduler.schedulers.blocking import BlockingScheduler
        print("✅ APScheduler imported successfully")
    except ImportError as e:
        print(f"❌ APScheduler import failed: {e}")
        return False
    
    return True

def test_config():
    """Test configuration file"""
    print("\nTesting configuration...")
    
    try:
        import config
        print("✅ Config file imported successfully")
        
        # Check if credentials are set
        if config.LINKEDIN_EMAIL and config.LINKEDIN_PASSWORD:
            print("✅ LinkedIn credentials found")
        else:
            print("⚠️  LinkedIn credentials not set - please set LI_EMAIL and LI_PASSWORD environment variables")
        
        # Check Chrome profile path
        if config.CHROME_USER_DATA_DIR and os.path.exists(config.CHROME_USER_DATA_DIR):
            print("✅ Chrome profile directory found")
        else:
            print("⚠️  Chrome profile directory not found - will use default")
            
    except ImportError as e:
        print(f"❌ Config import failed: {e}")
        return False
    
    return True

def test_templates():
    """Test message templates"""
    print("\nTesting templates...")
    
    try:
        from templates import INVITE_BODY, FOLLOWUP_BODY
        print("✅ Templates imported successfully")
        
        # Test template formatting
        test_profile = {
            "first_name": "Test",
            "last_name": "User",
            "role": "Developer",
            "company": "Test Corp",
            "signature": "Test User\nDeveloper, Test Corp\ntest@example.com"
        }
        
        invite_msg = INVITE_BODY.format(first_name="John", my_first_name=test_profile["first_name"])
        followup_msg = FOLLOWUP_BODY.format(first_name="John", signature=test_profile["signature"])
        
        print("✅ Template formatting works")
        print(f"Sample invite message: {invite_msg[:50]}...")
        
    except ImportError as e:
        print(f"❌ Templates import failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Template formatting failed: {e}")
        return False
    
    return True

def test_profile_manager():
    """Test profile manager"""
    print("\nTesting profile manager...")
    
    try:
        from profile_manager import ProfileManager
        print("✅ Profile manager imported successfully")
        
        # Test creating sample CSV
        pm = ProfileManager()
        pm.create_sample_csv("test_profiles.csv")
        
        if os.path.exists("test_profiles.csv"):
            print("✅ Sample CSV created successfully")
            os.remove("test_profiles.csv")  # Clean up
        else:
            print("❌ Sample CSV creation failed")
            return False
            
    except ImportError as e:
        print(f"❌ Profile manager import failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Profile manager test failed: {e}")
        return False
    
    return True

def test_automator():
    """Test automator class (without actually running)"""
    print("\nTesting automator class...")
    
    try:
        from auto_invite import LinkedInAutomator
        print("✅ LinkedInAutomator imported successfully")
        
        # Test instantiation (without starting browser)
        automator = LinkedInAutomator()
        print("✅ LinkedInAutomator instantiated successfully")
        
    except ImportError as e:
        print(f"❌ LinkedInAutomator import failed: {e}")
        return False
    except Exception as e:
        print(f"❌ LinkedInAutomator test failed: {e}")
        return False
    
    return True

def test_profile_discovery():
    """Test profile discovery module"""
    print("\nTesting profile discovery...")
    
    try:
        from profile_discovery import ProfileDiscovery
        print("✅ ProfileDiscovery imported successfully")
        
        # Test instantiation
        discovery = ProfileDiscovery()
        print("✅ ProfileDiscovery instantiated successfully")
        
        # Test query creation
        query = discovery.create_xray_query(["film critic", "movie critic"])
        if "site:linkedin.com/in/" in query:
            print("✅ X-Ray query creation works")
        else:
            print("❌ X-Ray query creation failed")
            return False
        
    except ImportError as e:
        print(f"❌ ProfileDiscovery import failed: {e}")
        return False
    except Exception as e:
        print(f"❌ ProfileDiscovery test failed: {e}")
        return False
    
    return True

def main():
    """Run all tests"""
    print("LinkedIn Automation Tool - Setup Test")
    print("=" * 40)
    
    tests = [
        test_imports,
        test_config,
        test_templates,
        test_profile_manager,
        test_automator,
        test_profile_discovery
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 40)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your setup is ready.")
        print("\nNext steps:")
        print("1. Set your LinkedIn credentials as environment variables:")
        print("   export LI_EMAIL='your-email@example.com'")
        print("   export LI_PASSWORD='your-password'")
        print("2. Create a profiles.csv file with LinkedIn URLs")
        print("3. Run: python auto_invite.py")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main() 