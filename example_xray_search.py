#!/usr/bin/env python3
# example_xray_search.py
# Example of using Google X-Ray search for LinkedIn profiles

from profile_discovery import ProfileDiscovery

def main():
    """Example of the exact Google X-Ray search you provided"""
    
    print("LinkedIn Profile Discovery - Film Critics Example")
    print("=" * 50)
    
    # Your exact search query
    original_query = 'site:linkedin.com/in/ ("film critic" OR "movie critic" OR "film reviewer") -jobs -dir'
    print(f"Original query: {original_query}")
    
    discovery = ProfileDiscovery()
    
    # Method 1: Use the exact query
    print("\n1. Using exact query...")
    profiles = discovery.search_google_xray(original_query, max_results=30)
    profiles = discovery.clean_profile_urls(profiles)
    
    print(f"Found {len(profiles)} profiles using exact query")
    
    # Method 2: Use the built-in film critic discovery
    print("\n2. Using built-in film critic discovery...")
    film_critics = discovery.discover_film_critics(max_results=30)
    film_critics = discovery.clean_profile_urls(film_critics)
    
    print(f"Found {len(film_critics)} profiles using built-in discovery")
    
    # Method 3: Custom search with more keywords
    print("\n3. Using expanded search...")
    expanded_keywords = [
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
        "cinema critic at",
        "film critic for",
        "movie critic for"
    ]
    
    custom_profiles = discovery.discover_by_role(expanded_keywords, max_results=40)
    custom_profiles = discovery.clean_profile_urls(custom_profiles)
    
    print(f"Found {len(custom_profiles)} profiles using expanded search")
    
    # Combine all results
    all_profiles = list(set(profiles + film_critics + custom_profiles))
    print(f"\nTotal unique profiles found: {len(all_profiles)}")
    
    # Save results
    if all_profiles:
        discovery.save_discovered_profiles(all_profiles, "film_critics_complete.json")
        discovery.merge_with_existing(all_profiles)
        
        print("\nFirst 5 profiles found:")
        for i, profile in enumerate(all_profiles[:5], 1):
            print(f"{i}. {profile}")
        
        print(f"\nAll {len(all_profiles)} profiles have been saved to:")
        print("- film_critics_complete.json")
        print("- profiles.csv (merged with existing)")
    else:
        print("No profiles found. This might be due to:")
        print("- Google rate limiting")
        print("- Network connectivity issues")
        print("- Search query restrictions")

if __name__ == "__main__":
    main() 