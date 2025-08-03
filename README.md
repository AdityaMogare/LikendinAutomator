# LinkedIn Automation Tool

A Python-based LinkedIn automation tool that sends personalized connection invites and follow-up messages "as yourself" using Selenium. This tool maintains your LinkedIn session, uses your personal profile information for templating, and includes proper pacing to avoid detection.

## Features

- **Session Management**: Uses your existing Chrome profile to stay logged in
- **Personalized Messages**: Templates automatically inject your name and signature
- **Smart Tracking**: Keeps track of invited profiles to avoid duplicates
- **CSV Integration**: Import profile URLs from CSV files
- **Profile Discovery**: Google X-Ray search to automatically find target profiles
- **Scheduling**: Automated scheduling with APScheduler
- **Error Handling**: Robust error handling and logging
- **Anti-Detection**: Built-in pacing and browser fingerprinting protection

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Your Profile

Edit `config.py` with your information:

```python
# Set these environment variables for security
export LI_EMAIL="your-email@example.com"
export LI_PASSWORD="your-password"

# Or edit config.py directly (less secure)
LINKEDIN_EMAIL = "your-email@example.com"
LINKEDIN_PASSWORD = "your-password"

# Update your personal profile
MY_PROFILE = {
    "first_name": "Your",
    "last_name": "Name",
    "role": "Your Role",
    "company": "Your Company",
    "signature": "Your Name\nYour Role, Your Company\nyour-email@example.com"
}
```

### 3. Customize Message Templates

Edit `templates.py` to match your communication style:

```python
INVITE_BODY = """
Hi {first_name},

I came across your work and would love to connect here on LinkedIn.

Best,
{first_name}
""".strip()

FOLLOWUP_BODY = """
Hi {first_name},

Thanks so much for connecting! I'd love to schedule a brief call to discuss potential collaboration.

Does next week work for you?

Cheers,
{signature}
""".strip()
```

### 4. Prepare Your Profile List

#### Option A: Manual CSV Creation
Create a CSV file with LinkedIn profile URLs:

```csv
name,linkedin_url,company
Jane Doe,https://www.linkedin.com/in/jane-doe-123456/,Tech Corp
John Smith,https://www.linkedin.com/in/john-smith-789012/,Design Studio
```

#### Option B: Automatic Profile Discovery (Recommended)
Use Google X-Ray search to automatically find target profiles:

```bash
# Discover film critics
python run.py
# Then select option 3: "Discover Film Critics (Google X-Ray)"

# Or run directly
python profile_discovery.py
```

The discovery tool will:
- Search for profiles with keywords like "film critic", "movie critic", "film reviewer"
- Clean and validate LinkedIn URLs
- Save results to JSON files
- Automatically merge with your profiles.csv

## Usage

### Manual Run

```bash
# Run invitations manually
python auto_invite.py

# Run with scheduler (manual mode)
python scheduler.py manual
```

### Automated Scheduling

```bash
# Start the scheduler (runs daily at 9 AM and 2 PM)
python scheduler.py
```

### Profile Management

```bash
# Create sample CSV file
python profile_manager.py

# Load profiles from CSV
python -c "from profile_manager import ProfileManager; pm = ProfileManager(); print(pm.load_profiles_from_csv('profiles.csv'))"

# Discover film critics using Google X-Ray
python profile_discovery.py

# Or use the interactive launcher
python run.py
```

## File Structure

```
LinkedinAutomator/
├── config.py              # Configuration and credentials
├── templates.py           # Message templates
├── auto_invite.py         # Main automation script
├── profile_manager.py     # CSV profile management
├── profile_discovery.py   # Google X-Ray profile discovery
├── scheduler.py           # Automated scheduling
├── run.py                 # Interactive launcher
├── test_setup.py          # Setup verification
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── profiles.csv          # Your target profiles (create this)
├── invited_profiles.json # Tracking file (auto-generated)
├── discovered_profiles.json # Discovered profiles (auto-generated)
└── linkedin_automation.log # Log file (auto-generated)
```

## Best Practices

### Security
- Use environment variables for credentials
- Never commit credentials to version control
- Use your existing Chrome profile to maintain 2FA

### Pacing
- The tool includes 5-second delays between actions
- Don't exceed 50-100 invites per day
- Spread activity throughout the day

### Message Personalization
- Keep messages genuine and personal
- Reference specific work or interests
- Include a clear call-to-action

### Compliance
- Respect LinkedIn's terms of service
- Don't spam or send unsolicited messages
- Monitor your account for any warnings

## Troubleshooting

### Common Issues

1. **Chrome Driver Issues**
   ```bash
   # Install webdriver-manager for automatic driver management
   pip install webdriver-manager
   ```

2. **Login Problems**
   - Ensure your Chrome profile path is correct
   - Check if 2FA is enabled and handle it manually
   - Verify credentials are correct

3. **Element Not Found**
   - LinkedIn's interface may have changed
   - Check the XPath selectors in `auto_invite.py`
   - Add more wait time if needed

### Logs

Check `linkedin_automation.log` for detailed error information:

```bash
tail -f linkedin_automation.log
```

## Advanced Configuration

### Custom Scheduling

Edit `scheduler.py` to change timing:

```python
# Run every hour instead of daily
CronTrigger(hour='*', minute=0)

# Run only on weekdays
CronTrigger(day_of_week='mon-fri', hour=9, minute=0)
```

### Multiple Message Templates

Create different templates for different audiences:

```python
# In templates.py
FILM_CRITIC_INVITE = """
Hi {first_name},

I loved your recent review of [film]. Would love to connect!

Best,
{first_name}
""".strip()
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Disclaimer

This tool is for educational purposes. Use responsibly and in compliance with LinkedIn's terms of service. The authors are not responsible for any account restrictions or violations.

## License

MIT License - see LICENSE file for details. 