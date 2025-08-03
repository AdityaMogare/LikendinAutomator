#!/usr/bin/env python3
# start_chrome_debug.py
# Helper script to start Chrome with debugging enabled

import subprocess
import os
import time

def start_chrome_with_debugging():
    """Start Chrome with remote debugging enabled"""
    
    print("🔧 Starting Chrome with debugging enabled...")
    print("=" * 50)
    
    # Chrome path on macOS
    chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    
    # Check if Chrome is already running
    try:
        result = subprocess.run(['pgrep', '-f', 'Google Chrome'], capture_output=True, text=True)
        if result.returncode == 0:
            print("⚠️ Chrome is already running")
            print("💡 Please close all Chrome windows first, then run this script")
            return False
    except Exception as e:
        print(f"❌ Error checking Chrome status: {e}")
    
    # Start Chrome with debugging
    try:
        cmd = [
            chrome_path,
            "--remote-debugging-port=9222",
            "--user-data-dir=/tmp/chrome-debug",
            "--no-first-run",
            "--no-default-browser-check"
        ]
        
        print("🚀 Starting Chrome with debugging...")
        print(f"Command: {' '.join(cmd)}")
        
        # Start Chrome in background
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        print("✅ Chrome started with debugging enabled!")
        print("🔗 Debug port: 9222")
        print("⏳ Waiting 3 seconds for Chrome to fully start...")
        time.sleep(3)
        
        print("\n🎯 Next steps:")
        print("1. Log into LinkedIn in the new Chrome window")
        print("2. Run: python chrome_session_automation.py")
        print("3. The automation will connect to this Chrome session")
        
        return True
        
    except Exception as e:
        print(f"❌ Error starting Chrome: {e}")
        return False

def check_debug_port():
    """Check if Chrome debugging port is available"""
    try:
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', 9222))
        sock.close()
        
        if result == 0:
            print("✅ Chrome debugging port 9222 is available")
            return True
        else:
            print("❌ Chrome debugging port 9222 is not available")
            return False
            
    except Exception as e:
        print(f"❌ Error checking debug port: {e}")
        return False

def main():
    """Main function"""
    print("🔧 Chrome Debug Setup")
    print("=" * 30)
    
    # Check if debug port is already available
    if check_debug_port():
        print("🎉 Chrome debugging is already enabled!")
        print("You can now run: python chrome_session_automation.py")
        return
    
    # Start Chrome with debugging
    if start_chrome_with_debugging():
        print("\n🎉 Setup complete! Chrome is ready for automation.")
    else:
        print("\n❌ Setup failed. Please try manually:")
        print("1. Close all Chrome windows")
        print("2. Open Terminal and run:")
        print("   /Applications/Google\\ Chrome.app/Contents/MacOS/Google\\ Chrome --remote-debugging-port=9222")
        print("3. Then run: python chrome_session_automation.py")

if __name__ == "__main__":
    main() 