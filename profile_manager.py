# profile_manager.py
import pandas as pd
import csv
import json
from typing import List, Dict

class ProfileManager:
    def __init__(self, data_file="profiles.csv"):
        self.data_file = data_file
        
    def load_profiles_from_csv(self, csv_file: str) -> List[str]:
        """Load LinkedIn profile URLs from a CSV file"""
        try:
            df = pd.read_csv(csv_file)
            
            # Look for common column names that might contain LinkedIn URLs
            url_columns = [col for col in df.columns if any(keyword in col.lower() 
                          for keyword in ['url', 'linkedin', 'profile', 'link'])]
            
            if not url_columns:
                print("No URL column found. Please ensure your CSV has a column with LinkedIn URLs.")
                return []
                
            # Use the first URL column found
            url_column = url_columns[0]
            print(f"Using column: {url_column}")
            
            # Extract URLs and clean them
            urls = []
            for url in df[url_column].dropna():
                url = str(url).strip()
                if 'linkedin.com/in/' in url:
                    # Ensure URL is properly formatted
                    if not url.startswith('http'):
                        url = 'https://www.linkedin.com/in/' + url.split('linkedin.com/in/')[-1]
                    urls.append(url)
                    
            print(f"Loaded {len(urls)} valid LinkedIn profile URLs")
            return urls
            
        except Exception as e:
            print(f"Error loading CSV: {e}")
            return []
    
    def save_profiles_to_csv(self, profiles: List[str], output_file: str = "profiles_to_invite.csv"):
        """Save profile URLs to a CSV file"""
        try:
            df = pd.DataFrame({'linkedin_url': profiles})
            df.to_csv(output_file, index=False)
            print(f"Saved {len(profiles)} profiles to {output_file}")
        except Exception as e:
            print(f"Error saving CSV: {e}")
    
    def filter_profiles(self, profiles: List[str], exclude_file: str = "invited_profiles.json") -> List[str]:
        """Filter out already invited profiles"""
        try:
            with open(exclude_file, 'r') as f:
                invited_data = json.load(f)
            
            invited_urls = set(invited_data.keys())
            filtered_profiles = [url for url in profiles if url not in invited_urls]
            
            print(f"Filtered {len(profiles)} profiles, {len(filtered_profiles)} remaining after excluding already invited")
            return filtered_profiles
            
        except FileNotFoundError:
            print("No previous invite data found, using all profiles")
            return profiles
    
    def create_sample_csv(self, filename: str = "sample_profiles.csv"):
        """Create a sample CSV file with the expected format"""
        sample_data = [
            {'name': 'Jane Doe', 'linkedin_url': 'https://www.linkedin.com/in/jane-doe-123456/', 'company': 'Tech Corp'},
            {'name': 'John Smith', 'linkedin_url': 'https://www.linkedin.com/in/john-smith-789012/', 'company': 'Design Studio'},
            {'name': 'Alice Johnson', 'linkedin_url': 'https://www.linkedin.com/in/alice-johnson-345678/', 'company': 'Marketing Agency'}
        ]
        
        df = pd.DataFrame(sample_data)
        df.to_csv(filename, index=False)
        print(f"Created sample CSV file: {filename}")
        print("Please replace the URLs with real LinkedIn profile URLs you want to invite")

if __name__ == "__main__":
    # Example usage
    manager = ProfileManager()
    
    # Create a sample CSV file
    manager.create_sample_csv()
    
    # Load profiles from CSV
    profiles = manager.load_profiles_from_csv("sample_profiles.csv")
    
    # Filter out already invited profiles
    filtered_profiles = manager.filter_profiles(profiles)
    
    print(f"Ready to invite: {filtered_profiles}") 