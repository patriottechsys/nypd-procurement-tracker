# NYPD Procurement Dashboard - Quick Start Guide

## Live Web Dashboard for Real-Time Monitoring

This dashboard provides a beautiful, real-time web interface to monitor NYPD procurement opportunities with instant change detection and visualization.

---

## Quick Start (2 Steps)

### Step 1: Install Dependencies

If you haven't already installed the requirements:

```bash
cd C:\Users\dada_\OneDrive\Documents\nypd-procurement-tracker
pip install -r requirements.txt
```

This will install Flask and Flask-CORS for the web dashboard.

### Step 2: Start the Dashboard

```bash
python web/app.py
```

You'll see:
```
======================================================================
NYPD Procurement Tracker - Web Dashboard
======================================================================
Starting server...
Dashboard will be available at: http://localhost:5000
Press Ctrl+C to stop
======================================================================
```

### Step 3: Open in Browser

Navigate to: **http://localhost:5000**

---

## Dashboard Features

### 1. Real-Time Statistics
- **Total Opportunities**: Current count of all procurement opportunities
- **Industries**: Number of unique industries represented
- **Recent New**: Number of new opportunities in last 10 checks
- **Last Updated**: Timestamp of last data scrape

### 2. Industry Breakdown Chart
- Interactive doughnut chart showing distribution by industry
- Hover for percentage breakdown
- Color-coded by category

### 3. Recent Changes Timeline
- Live feed of the last 10 change detection events
- Shows new opportunities added
- Shows opportunities removed
- Timestamps for each change

### 4. Current Opportunities Table
- Searchable table of all current opportunities
- Filter by industry or description
- Sortable columns
- Responsive design

### 5. Manual Refresh Controls
- **Check Now**: Manually trigger scrape and change detection
- **Refresh**: Reload all dashboard data
- Auto-refresh every 5 minutes

---

## Dashboard Interface

### Header
- Title and subtitle
- Action buttons (Check Now, Refresh)

### Statistics Cards (4 Cards)
```
┌─────────────┬─────────────┬─────────────┬─────────────┐
│   Total     │  Industries │ Recent New  │    Last     │
│Opportunities│             │             │  Updated    │
│     76      │      8      │      3      │  Dec 18     │
└─────────────┴─────────────┴─────────────┴─────────────┘
```

### Main Content (2 Columns)
```
┌──────────────────────┬──────────────────────┐
│  Industry Breakdown  │  Recent Changes      │
│   (Doughnut Chart)   │   (Timeline Feed)    │
│                      │                      │
└──────────────────────┴──────────────────────┘
```

### Opportunities Table
```
┌────┬──────────────┬────────────────────────┬─────────────┐
│ #  │  Industry    │  Description           │    Date     │
├────┼──────────────┼────────────────────────┼─────────────┤
│  1 │ Goods        │ Tactical Equipment     │ 2025-12-18  │
│  2 │ Services     │ Consulting Services    │ 2025-12-18  │
└────┴──────────────┴────────────────────────┴─────────────┘
```

---

## API Endpoints

The dashboard uses these REST API endpoints:

### GET `/api/opportunities`
Returns all current opportunities with industry breakdown
```json
{
  "success": true,
  "total": 76,
  "opportunities": [...],
  "industry_breakdown": {...},
  "last_updated": "2025-12-18"
}
```

### GET `/api/history`
Returns change detection history (last 50 changes)
```json
{
  "success": true,
  "history": [...],
  "total_changes": 15,
  "total_new": 5,
  "total_removed": 2
}
```

### GET `/api/check-now`
Manually trigger scrape and change detection
```json
{
  "success": true,
  "changes": {...},
  "timestamp": "2025-12-18 14:30:00"
}
```

### GET `/api/stats`
Dashboard statistics and metrics
```json
{
  "success": true,
  "stats": {
    "total_opportunities": 76,
    "total_checks": 20,
    "industries": 8,
    "last_updated": "2025-12-18",
    "recent_new": 3,
    "recent_removed": 1
  }
}
```

---

## How It Works

### Initial Load
1. Dashboard loads HTML/CSS/JS
2. JavaScript calls all API endpoints in parallel
3. Statistics populate
4. Chart renders
5. History displays
6. Table populates

### Auto-Refresh (Every 5 Minutes)
1. JavaScript timer triggers refresh
2. All data reloads from APIs
3. UI updates automatically
4. No page reload needed

### Manual "Check Now"
1. User clicks "Check Now" button
2. Backend scrapes NYPD website
3. Change detector compares to baseline
4. New opportunities highlighted
5. Email sent if new opportunities found
6. Dashboard updates with results

### Search Functionality
- Type in search box
- Filters table in real-time
- Searches both industry and description
- Case-insensitive

---

## Notifications

The dashboard shows notifications for:
- **Success**: Data loaded, new opportunities found
- **Info**: No changes detected, auto-refresh running
- **Error**: Failed API calls, scraping errors

Notifications auto-dismiss after 5 seconds.

---

## Running in Background

### Option 1: Separate Terminal Windows

**Terminal 1** - Change Detection Monitor:
```bash
python src/scheduler.py --interval 30
```

**Terminal 2** - Web Dashboard:
```bash
python web/app.py
```

This gives you:
- Continuous monitoring every 30 minutes
- Live web dashboard at http://localhost:5000
- Automatic email alerts
- Real-time data visualization

### Option 2: Dashboard Only (Manual Checks)

```bash
python web/app.py
```

Use the "Check Now" button to manually trigger checks whenever you want.

---

## Customization

### Change Auto-Refresh Interval

Edit `web/static/js/dashboard.js`:
```javascript
// Line ~290
autoRefreshInterval = setInterval(() => {
    loadAllData();
}, 300000);  // 300000ms = 5 minutes
```

Change `300000` to your preferred milliseconds:
- 60000 = 1 minute
- 300000 = 5 minutes (default)
- 600000 = 10 minutes

### Change Chart Colors

Edit `web/static/js/dashboard.js`:
```javascript
// Line ~187
backgroundColor: [
    '#0066cc',  // Blue
    '#28a745',  // Green
    '#dc3545',  // Red
    // Add more colors as needed
]
```

### Modify Statistics Cards

Edit `web/templates/index.html` to add/remove stat cards in the stats-grid section.

---

## Troubleshooting

### Dashboard Won't Start
```bash
# Ensure Flask is installed
pip install flask flask-cors

# Check if port 5000 is already in use
# Windows:
netstat -ano | findstr :5000

# If port is busy, change port in web/app.py:
app.run(debug=True, host='0.0.0.0', port=5001)
```

### No Data Showing
1. Check console for errors (F12 in browser)
2. Ensure baseline exists: Run `python src/change_detector.py` first
3. Verify API endpoints work: Navigate to http://localhost:5000/api/opportunities

### Chart Not Displaying
- Ensure Chart.js is loading (check browser console)
- Verify industry_breakdown data exists
- Check browser compatibility (use modern browser)

### Search Not Working
- Open browser console (F12)
- Look for JavaScript errors
- Ensure searchInput element exists

---

## Browser Compatibility

Works best with:
- Chrome/Edge (recommended)
- Firefox
- Safari
- Opera

Requires JavaScript enabled.

---

## File Structure

```
nypd-procurement-tracker/
├── web/
│   ├── app.py                    # Flask application
│   ├── templates/
│   │   └── index.html            # Main dashboard HTML
│   └── static/
│       ├── css/
│       │   └── style.css         # Dashboard styling
│       └── js/
│           └── dashboard.js      # Frontend logic
├── data/
│   ├── baseline.json             # Current opportunities
│   └── history.json              # Change history
├── src/
│   ├── scraper.py                # Web scraper
│   ├── change_detector.py        # Change detection
│   └── scheduler.py              # Automated monitoring
└── requirements.txt              # Python dependencies
```

---

## Deployment Options

### Local Development (Current)
```bash
python web/app.py
```
Access at: http://localhost:5000

### Local Network Access
```bash
# In web/app.py, host is already set to '0.0.0.0'
python web/app.py

# Access from other devices on your network:
# http://YOUR_LOCAL_IP:5000
# Find your IP: ipconfig (Windows) or ifconfig (Mac/Linux)
```

### Production Deployment (Future)
For production deployment, consider:
- **Gunicorn** (WSGI server)
- **Nginx** (reverse proxy)
- **Docker** (containerization)
- **Cloud hosting** (AWS, Azure, Heroku)

---

## Keyboard Shortcuts

- **Ctrl+R** or **F5**: Refresh page
- **Ctrl+F**: Browser search (works on table)
- **Ctrl+C**: Stop server (in terminal)

---

## Best Practices

### For Fastest Response Time
1. Run scheduler in background with 15-minute intervals
2. Keep dashboard open in browser tab
3. Enable browser notifications (future feature)
4. Have email alerts configured

### For Data Accuracy
1. Check "Last Updated" timestamp
2. Use "Check Now" before important decisions
3. Review change history for context
4. Cross-reference with official NYPD page

### For Performance
1. Close dashboard when not in use (frees resources)
2. Clear browser cache if experiencing issues
3. Use modern browser for best performance
4. Limit auto-refresh to 5+ minutes

---

## What's Next

### Upcoming Features (Potential)
- Browser push notifications
- Export to Excel/PDF
- Advanced filtering (by date range, industry)
- Historical trend charts
- Favorites/bookmarks
- Email digest preferences
- Dark mode
- Mobile app

---

## Support

**Dashboard Issues:**
- Check browser console (F12) for errors
- Verify Flask server is running
- Ensure all dependencies installed

**Data Issues:**
- Verify `data/baseline.json` exists
- Run change detector manually: `python src/change_detector.py`
- Check NYPD website accessibility

**Contact NYPD:**
- Email: mwbe@nypd.org
- URL: https://www.nyc.gov/site/nypd/about/about-nypd/mwbe-small-purchases.page

---

**Your real-time NYPD procurement monitoring dashboard is ready!**

Visit http://localhost:5000 to start monitoring.
