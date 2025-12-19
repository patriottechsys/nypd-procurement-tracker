# NYPD Procurement Tracker - Setup Guide

## Complete Setup for Change Detection & Email Alerts

This guide will get you monitoring NYPD procurement opportunities with automatic change detection and email alerts in 10 minutes.

---

## Quick Start (3 Steps)

### Step 1: Install Dependencies

```bash
cd C:\Users\dada_\OneDrive\Documents\nypd-procurement-tracker
pip install -r requirements.txt
```

### Step 2: Configure Email Alerts (Optional but Recommended)

**For Gmail:**

1. **Generate App Password:**
   - Go to https://myaccount.google.com/apppasswords
   - Select "Mail" and "Windows Computer"
   - Copy the 16-character password

2. **Set Environment Variables:**

**Windows (PowerShell):**
```powershell
$env:ALERT_EMAIL = "your-email@example.com"
$env:EMAIL_USERNAME = "your-gmail@gmail.com"
$env:EMAIL_PASSWORD = "your-app-password"
```

**Windows (Command Prompt):**
```cmd
set ALERT_EMAIL=your-email@example.com
set EMAIL_USERNAME=your-gmail@gmail.com
set EMAIL_PASSWORD=your-app-password
```

**Or create a `.env` file:**
```bash
# Copy the example file
copy .env.example .env

# Edit .env and fill in your details
```

### Step 3: Run the Monitor

**Option A: Run Once (Manual Check)**
```bash
python src/change_detector.py
```

**Option B: Continuous Monitoring (Every Hour)**
```bash
python src/scheduler.py
```

**Option C: Custom Interval**
```bash
# Check every 30 minutes
python src/scheduler.py --interval 30

# Check every 3 hours
python src/scheduler.py --interval 180
```

---

## How It Works

### First Run - Establishes Baseline
```bash
python src/change_detector.py
```

Output:
```
[OK] No new opportunities detected
```

This creates a baseline of current opportunities in `data/baseline.json`

### Subsequent Runs - Detects Changes

When NYPD adds new opportunities, you'll see:

```
[NEW] OPPORTUNITIES: 3
----------------------------------------------------------------------
  Industry: Goods
  Description: New Tactical Equipment

  Industry: Professional Services
  Description: Cybersecurity Consulting

  Industry: Construction
  Description: Facility Renovations
```

**AND you'll receive an email alert immediately!**

---

## Features

### ✅ Change Detection
- Compares current opportunities against last known state
- Identifies NEW opportunities (additions)
- Identifies REMOVED opportunities (no longer listed)
- Creates unique fingerprint for each opportunity

### ✅ Email Alerts
- HTML and plain text email formats
- Sent ONLY when new opportunities appear
- Highlights industry and description
- Includes direct link to NYPD page
- Professional formatting

### ✅ Automated Monitoring
- Runs checks at specified intervals (default: hourly)
- Logs all checks to output folder
- Maintains change history
- Graceful error handling

### ✅ Data Storage
- **`data/baseline.json`** - Current state of opportunities
- **`data/history.json`** - Complete change history (last 100 changes)
- **`output/`** - Reports and CSVexports with timestamps

---

## Email Configuration Options

### Gmail (Recommended)
```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USERNAME=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
```

### Outlook/Office365
```env
SMTP_SERVER=smtp.office365.com
SMTP_PORT=587
EMAIL_USERNAME=your-email@outlook.com
EMAIL_PASSWORD=your-password
```

### Yahoo Mail
```env
SMTP_SERVER=smtp.mail.yahoo.com
SMTP_PORT=587
EMAIL_USERNAME=your-email@yahoo.com
EMAIL_PASSWORD=your-app-password
```

### Custom SMTP Server
```env
SMTP_SERVER=your-smtp-server.com
SMTP_PORT=587
EMAIL_USERNAME=your-username
EMAIL_PASSWORD=your-password
```

---

## Running as a Background Service

### Windows - Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Trigger: "When I log on" or "At startup"
4. Action: Start a program
5. Program: `python`
6. Arguments: `C:\Users\dada_\OneDrive\Documents\nypd-procurement-tracker\src\scheduler.py --interval 60`
7. Start in: `C:\Users\dada_\OneDrive\Documents\nypd-procurement-tracker`

### Python in Background (Simple)

**Windows:**
```powershell
# Run in background
Start-Process python -ArgumentList "src\scheduler.py" -WindowStyle Hidden
```

**Mac/Linux:**
```bash
# Run in background
nohup python src/scheduler.py > monitor.log 2>&1 &
```

---

## Command Reference

### Manual Scraping
```bash
python src/scraper.py
```
Scrapes current opportunities, saves to CSV/JSON, no change detection.

### Change Detection (One Time)
```bash
python src/change_detector.py
```
Checks for changes once, updates baseline, sends email if new opportunities found.

### Automated Monitoring
```bash
# Default (every 60 minutes)
python src/scheduler.py

# Custom interval
python src/scheduler.py --interval 30

# Run once and exit
python src/scheduler.py --once
```

---

## Troubleshooting

### "Package not installed" Errors
```bash
pip install -r requirements.txt --upgrade
```

### Email Not Sending
1. Check environment variables are set:
   ```bash
   echo %ALERT_EMAIL%
   echo %EMAIL_USERNAME%
   ```

2. For Gmail, ensure:
   - 2-Factor Authentication is enabled
   - Using App Password (not regular password)
   - "Less secure app access" is NOT needed with App Passwords

3. Test email credentials:
   ```python
   python -c "import os; print(f'Email: {os.getenv(\"EMAIL_USERNAME\")}')"
   ```

### No Changes Detected
- This is normal! Opportunities only update periodically
- First run establishes baseline
- Subsequent runs detect changes
- Keep monitoring running to catch updates

### Unicode Errors
Already fixed in code - emojis removed for Windows compatibility

---

## Files & Directories

```
nypd-procurement-tracker/
├── src/
│   ├── scraper.py           # Web scraper
│   ├── change_detector.py   # Change detection + email alerts
│   └── scheduler.py          # Automated monitoring
├── data/
│   ├── baseline.json        # Current state (auto-created)
│   └── history.json         # Change history (auto-created)
├── output/
│   ├── *.csv                # Scraped data exports
│   ├── *.json               # JSON exports
│   └── change_report_*.txt  # Change detection reports
├── .env                     # Your email config (create from .env.example)
├── requirements.txt         # Python dependencies
├── README.md                # Project overview
└── SETUP_GUIDE.md          # This file
```

---

## Best Practices

### For Maximum Speed
1. **Run continuous monitoring:**
   ```bash
   python src/scheduler.py --interval 15
   ```
   Checks every 15 minutes for fastest response

2. **Set up mobile email:** Forward alerts to SMS or use push notifications

3. **Have response template ready:** Draft email to mwbe@nypd.org expressing interest

### For Reliability
1. **Run as background service:** Use Task Scheduler (Windows) or cron (Linux/Mac)

2. **Monitor the monitor:** Check output folder periodically to ensure it's running

3. **Test email alerts:** Manually trigger by temporarily deleting `data/baseline.json` and running detector

---

## What Happens When New Opportunities Appear

1. **Scraper runs** (every X minutes based on your schedule)
2. **Change detector compares** current vs. baseline
3. **New opportunities identified** - unique fingerprint matching
4. **Email alert sent IMMEDIATELY** with HTML formatting
5. **History updated** in `data/history.json`
6. **Baseline updated** to include new opportunities
7. **Report saved** to `output/` folder

**Total time from NYPD update to your inbox: < 2 minutes** (depending on check interval)

---

## Next Steps

Once monitoring is running:

1. **Test it:** Delete `data/baseline.json` and run detector - should see all 76 opportunities as "new"

2. **Set aggressive schedule:** 15-30 minute intervals for competitive advantage

3. **Prepare response template:** Have email ready to send to mwbe@nypd.org

4. **Monitor your inbox:** New opportunities = immediate action required

5. **Review history:** Check `data/history.json` to see patterns in when opportunities are added

---

## Support

**NYPD Procurement Questions:**
- Email: mwbe@nypd.org
- URL: https://www.nyc.gov/site/nypd/about/about-nypd/mwbe-small-purchases.page

**Technical Issues:**
- Check `output/` folder for error logs
- Ensure all dependencies installed
- Verify email credentials if alerts not working

---

**You're now set up to be FIRST to respond to new NYPD procurement opportunities!**
