# scheduler.py
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import logging
from datetime import datetime
import os

from auto_invite import LinkedInAutomator
from profile_manager import ProfileManager

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('linkedin_automation.log'),
        logging.StreamHandler()
    ]
)

class LinkedInScheduler:
    def __init__(self):
        self.scheduler = BlockingScheduler()
        self.automator = LinkedInAutomator()
        self.profile_manager = ProfileManager()
        
    def run_invitation_job(self):
        """Scheduled job to run LinkedIn invitations"""
        try:
            logging.info("Starting scheduled LinkedIn invitation job")
            
            # Load profiles from CSV
            profiles = self.profile_manager.load_profiles_from_csv("profiles.csv")
            if not profiles:
                logging.warning("No profiles found in CSV file")
                return
                
            # Filter out already invited profiles
            filtered_profiles = self.profile_manager.filter_profiles(profiles)
            if not filtered_profiles:
                logging.info("No new profiles to invite")
                return
                
            # Run invitations
            self.automator.run_invites(filtered_profiles)
            logging.info("Completed scheduled invitation job")
            
        except Exception as e:
            logging.error(f"Error in invitation job: {e}")
    
    def run_followup_job(self):
        """Scheduled job to run LinkedIn follow-ups"""
        try:
            logging.info("Starting scheduled LinkedIn follow-up job")
            
            # Get profiles that were invited but not yet followed up
            invited_profiles = self.automator.load_invited_profiles()
            followup_candidates = [
                url for url, data in invited_profiles.items() 
                if data["status"] == "invited"
            ]
            
            if not followup_candidates:
                logging.info("No profiles ready for follow-up")
                return
                
            # Run follow-ups
            self.automator.run_followups(followup_candidates)
            logging.info("Completed scheduled follow-up job")
            
        except Exception as e:
            logging.error(f"Error in follow-up job: {e}")
    
    def schedule_jobs(self):
        """Schedule the LinkedIn automation jobs"""
        
        # Schedule invitation job - run every day at 9 AM
        self.scheduler.add_job(
            self.run_invitation_job,
            CronTrigger(hour=9, minute=0),
            id='linkedin_invitations',
            name='LinkedIn Invitations',
            max_instances=1
        )
        
        # Schedule follow-up job - run every day at 2 PM
        self.scheduler.add_job(
            self.run_followup_job,
            CronTrigger(hour=14, minute=0),
            id='linkedin_followups',
            name='LinkedIn Follow-ups',
            max_instances=1
        )
        
        logging.info("Scheduled LinkedIn automation jobs:")
        logging.info("- Invitations: Daily at 9:00 AM")
        logging.info("- Follow-ups: Daily at 2:00 PM")
    
    def start(self):
        """Start the scheduler"""
        self.schedule_jobs()
        logging.info("Starting LinkedIn automation scheduler...")
        self.scheduler.start()
    
    def stop(self):
        """Stop the scheduler"""
        self.scheduler.shutdown()
        logging.info("LinkedIn automation scheduler stopped")

def manual_run():
    """Run the automation manually for testing"""
    logging.info("Running LinkedIn automation manually")
    
    automator = LinkedInAutomator()
    profile_manager = ProfileManager()
    
    # Check if profiles.csv exists
    if not os.path.exists("profiles.csv"):
        logging.info("Creating sample profiles.csv file")
        profile_manager.create_sample_csv("profiles.csv")
        logging.info("Please edit profiles.csv with real LinkedIn URLs and run again")
        return
    
    # Load and filter profiles
    profiles = profile_manager.load_profiles_from_csv("profiles.csv")
    filtered_profiles = profile_manager.filter_profiles(profiles)
    
    if filtered_profiles:
        automator.run_invites(filtered_profiles)
    else:
        logging.info("No new profiles to invite")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "manual":
        manual_run()
    else:
        scheduler = LinkedInScheduler()
        try:
            scheduler.start()
        except KeyboardInterrupt:
            scheduler.stop() 