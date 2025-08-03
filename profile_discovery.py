# profile_discovery.py
import requests
import re
import time
import json
from urllib.parse import quote_plus, unquote
from typing import List, Dict, Set
import logging

class ProfileDiscovery:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        self.discovered_profiles = set()
        
    def create_xray_query(self, keywords: List[str], exclude_keywords: List[str] = None) -> str:
        """Create a Google X-Ray search query for LinkedIn profiles"""
        # Base query for LinkedIn profiles
        base_query = 'site:linkedin.com/in/'
        
        # Build keyword search with OR operators
        keyword_query = ' OR '.join([f'"{keyword}"' for keyword in keywords])
        
        # Add exclusions
        exclusions = []
        if exclude_keywords:
            exclusions.extend([f'-{keyword}' for keyword in exclude_keywords])
        
        # Common exclusions for LinkedIn searches
        exclusions.extend(['-jobs', '-dir', '-company', '-recruiter'])
        
        # Combine all parts
        full_query = f'{base_query} ({keyword_query}) {" ".join(exclusions)}'
        return full_query
    
    def search_google_xray(self, query: str, max_results: int = 50) -> List[str]:
        """Search Google using X-Ray query and extract LinkedIn profile URLs"""
        print(f"Searching for: {query}")
        
        # URL encode the query
        encoded_query = quote_plus(query)
        search_url = f"https://www.google.com/search?q={encoded_query}&num=100"
        
        try:
            response = self.session.get(search_url)
            response.raise_for_status()
            
            # Extract LinkedIn profile URLs from search results
            linkedin_urls = self.extract_linkedin_urls(response.text)
            
            print(f"Found {len(linkedin_urls)} LinkedIn profiles")
            return linkedin_urls[:max_results]
            
        except Exception as e:
            print(f"Error searching Google: {e}")
            return []
    
    def extract_linkedin_urls(self, html_content: str) -> List[str]:
        """Extract LinkedIn profile URLs from Google search results"""
        # Pattern to match LinkedIn profile URLs in Google search results
        patterns = [
            r'https://www\.linkedin\.com/in/[a-zA-Z0-9\-_]+/?',
            r'https://linkedin\.com/in/[a-zA-Z0-9\-_]+/?',
            r'linkedin\.com/in/[a-zA-Z0-9\-_]+/?'
        ]
        
        urls = set()
        for pattern in patterns:
            matches = re.findall(pattern, html_content)
            for match in matches:
                # Normalize URLs
                if not match.startswith('http'):
                    match = 'https://www.' + match
                urls.add(match)
        
        return list(urls)
    
    def discover_film_critics(self, max_results: int = 50) -> List[str]:
        """Discover LinkedIn profiles of film critics"""
        film_critic_keywords = [
            "film critic",
            "movie critic", 
            "film reviewer",
            "movie reviewer",
            "cinema critic",
            "film journalist",
            "movie journalist",
            "film writer",
            "cinema writer",
            "film critic at",
            "movie critic at",
            "film reviewer at",
            "cinema critic at"
        ]
        
        exclude_keywords = [
            "jobs",
            "dir", 
            "company",
            "recruiter",
            "hiring",
            "apply"
        ]
        
        query = self.create_xray_query(film_critic_keywords, exclude_keywords)
        return self.search_google_xray(query, max_results)
    
    def discover_by_role(self, role_keywords: List[str], max_results: int = 50) -> List[str]:
        """Discover LinkedIn profiles by specific role keywords"""
        exclude_keywords = [
            "jobs",
            "dir",
            "company", 
            "recruiter",
            "hiring",
            "apply"
        ]
        
        query = self.create_xray_query(role_keywords, exclude_keywords)
        return self.search_google_xray(query, max_results)
    
    def discover_by_company(self, company_name: str, role_keywords: List[str] = None, max_results: int = 50) -> List[str]:
        """Discover LinkedIn profiles at specific companies"""
        base_keywords = [f'"{company_name}"']
        
        if role_keywords:
            base_keywords.extend(role_keywords)
        
        exclude_keywords = [
            "jobs",
            "dir",
            "recruiter", 
            "hiring",
            "apply"
        ]
        
        query = self.create_xray_query(base_keywords, exclude_keywords)
        return self.search_google_xray(query, max_results)
    
    def validate_profile_url(self, url: str) -> bool:
        """Validate that a URL is a proper LinkedIn profile URL"""
        if not url:
            return False
            
        # Check if it's a LinkedIn profile URL
        if not re.match(r'https?://(www\.)?linkedin\.com/in/[a-zA-Z0-9\-_]+/?', url):
            return False
            
        return True
    
    def clean_profile_urls(self, urls: List[str]) -> List[str]:
        """Clean and validate profile URLs"""
        cleaned_urls = []
        
        for url in urls:
            # Remove query parameters and fragments
            clean_url = url.split('?')[0].split('#')[0]
            
            # Ensure it ends with /
            if not clean_url.endswith('/'):
                clean_url += '/'
                
            # Validate the URL
            if self.validate_profile_url(clean_url):
                cleaned_urls.append(clean_url)
        
        return list(set(cleaned_urls))  # Remove duplicates
    
    def save_discovered_profiles(self, profiles: List[str], filename: str = "discovered_profiles.json"):
        """Save discovered profiles to JSON file"""
        data = {
            "discovered_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "total_profiles": len(profiles),
            "profiles": profiles
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"Saved {len(profiles)} discovered profiles to {filename}")
    
    def load_discovered_profiles(self, filename: str = "discovered_profiles.json") -> List[str]:
        """Load previously discovered profiles"""
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            return data.get("profiles", [])
        except FileNotFoundError:
            return []
    
    def merge_with_existing(self, new_profiles: List[str], existing_file: str = "profiles.csv") -> List[str]:
        """Merge newly discovered profiles with existing CSV file"""
        try:
            import pandas as pd
            
            # Load existing profiles
            if os.path.exists(existing_file):
                df = pd.read_csv(existing_file)
                existing_urls = set(df['linkedin_url'].tolist())
            else:
                existing_urls = set()
            
            # Add new profiles
            all_urls = existing_urls.union(set(new_profiles))
            
            # Create new DataFrame
            new_df = pd.DataFrame({'linkedin_url': list(all_urls)})
            new_df.to_csv(existing_file, index=False)
            
            print(f"Merged {len(new_profiles)} new profiles with existing {len(existing_urls)} profiles")
            return list(all_urls)
            
        except Exception as e:
            print(f"Error merging profiles: {e}")
            return new_profiles

def main():
    """Example usage of the profile discovery tool"""
    discovery = ProfileDiscovery()
    
    print("LinkedIn Profile Discovery Tool")
    print("=" * 40)
    
    # Discover film critics
    print("\n1. Discovering film critics...")
    film_critics = discovery.discover_film_critics(max_results=30)
    film_critics = discovery.clean_profile_urls(film_critics)
    
    print(f"Found {len(film_critics)} film critic profiles")
    
    # Save discovered profiles
    discovery.save_discovered_profiles(film_critics, "film_critics_profiles.json")
    
    # Merge with existing profiles.csv
    discovery.merge_with_existing(film_critics)
    
    # Example: Discover other roles
    print("\n2. Discovering film producers...")
    producers = discovery.discover_by_role([
        "film producer",
        "movie producer", 
        "cinema producer",
        "executive producer"
    ], max_results=20)
    
    producers = discovery.clean_profile_urls(producers)
    discovery.save_discovered_profiles(producers, "producers_profiles.json")
    
    print(f"Found {len(producers)} producer profiles")
    
    print("\nDiscovery complete! Check the generated JSON files for results.")

if __name__ == "__main__":
    import os
    main() 