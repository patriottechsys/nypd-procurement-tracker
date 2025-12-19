# NYPD Procurement Tracker

Real-time web scraper and monitoring dashboard for NYC NYPD M/WBE Small Purchase procurement opportunities with change detection and email alerts.

## Overview

This tool automatically scrapes and tracks procurement opportunities from the NYPD M/WBE Small Purchases page, helping vendors identify opportunities up to $1,500,000. Features include real-time change detection, email alerts, and a live web dashboard for monitoring.

## Source

- **URL:** https://www.nyc.gov/site/nypd/about/about-nypd/mwbe-small-purchases.page
- **Contact:** mwbe@nypd.org
- **Max Award:** $1,500,000 for City-certified M/WBEs

## Quick Start

### Option A: Web Dashboard (Recommended)

**Start the live monitoring dashboard:**

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the web dashboard
python web/app.py
```

**Then open your browser to:** http://localhost:5000

You'll see a beautiful real-time dashboard with:
- Live opportunity counts and statistics
- Industry breakdown chart
- Change detection history
- Searchable opportunities table
- Manual "Check Now" button

See [DASHBOARD_GUIDE.md](DASHBOARD_GUIDE.md) for full documentation.

### Option B: Command Line Tools

**Basic scraping:**
```bash
python src/scraper.py
```

**Change detection with email alerts:**
```bash
# Set up email alerts first (see SETUP_GUIDE.md)
python src/change_detector.py
```

**Automated monitoring:**
```bash
# Check every hour
python src/scheduler.py

# Check every 30 minutes
python src/scheduler.py --interval 30
```

See [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed setup instructions.

## Features

### Web Dashboard
- ✅ **Real-time monitoring dashboard** - Beautiful web interface at http://localhost:5000
- ✅ **Live statistics** - Total opportunities, industries, recent changes
- ✅ **Interactive charts** - Industry breakdown visualization with Chart.js
- ✅ **Change history** - Timeline of all detected changes
- ✅ **Searchable table** - Filter opportunities by industry or description
- ✅ **Auto-refresh** - Automatic updates every 5 minutes
- ✅ **Manual triggers** - "Check Now" button for instant scraping

### Change Detection & Alerts
- ✅ **Smart change detection** - MD5 hash-based opportunity tracking
- ✅ **Email alerts** - Instant HTML/plain-text notifications when new opportunities appear
- ✅ **History tracking** - Complete audit trail of all changes (last 100)
- ✅ **Baseline comparison** - Identifies new and removed opportunities

### Data Collection
- ✅ **Web scraping** - Automated extraction from NYPD website
- ✅ **Multiple export formats** - CSV and JSON outputs
- ✅ **Timestamped data** - Track changes over time
- ✅ **Industry categorization** - Automatic grouping by procurement type

### Automation
- ✅ **Scheduled monitoring** - Configurable check intervals (default: hourly)
- ✅ **Graceful error handling** - Continues running even if scraping fails
- ✅ **Background operation** - Run as service or scheduled task

## Data Fields

| Field | Description |
|-------|-------------|
| `procurement_industry` | Category: Goods, Construction, Standard Services, Professional Services |
| `description` | Description of the procurement opportunity |
| `scraped_date` | When this data was collected |

## Usage Examples

### Basic Scraping

```python
from src.scraper import NYPDProcurementScraper

scraper = NYPDProcurementScraper()
data = scraper.scrape()
scraper.save_to_csv()
```

### Get Summary

```python
scraper = NYPDProcurementScraper()
scraper.scrape()
scraper.print_summary()
```

## Project Structure

```
nypd-procurement-tracker/
├── web/
│   ├── app.py                    # Flask web dashboard
│   ├── templates/
│   │   └── index.html            # Dashboard HTML
│   └── static/
│       ├── css/
│       │   └── style.css         # Dashboard styling
│       └── js/
│           └── dashboard.js      # Frontend logic
├── src/
│   ├── scraper.py                # Web scraper
│   ├── change_detector.py        # Change detection + email alerts
│   └── scheduler.py              # Automated monitoring
├── data/
│   ├── baseline.json             # Current opportunities (auto-created)
│   └── history.json              # Change history (auto-created)
├── output/                       # Scraped data exports (CSV, JSON)
├── requirements.txt              # Python dependencies
├── README.md                     # This file
├── SETUP_GUIDE.md               # Email alerts setup
└── DASHBOARD_GUIDE.md           # Web dashboard documentation
```

## Documentation

- **[README.md](README.md)** - This file (project overview)
- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Complete setup guide for change detection and email alerts
- **[DASHBOARD_GUIDE.md](DASHBOARD_GUIDE.md)** - Web dashboard guide and API documentation

## Future Enhancements

- [ ] Browser push notifications
- [ ] Export dashboard data to Excel/PDF
- [ ] Historical trend charts and analytics
- [ ] Advanced filtering (date range, multi-industry)
- [ ] Favorites/bookmarks for specific opportunities
- [ ] Mobile responsive improvements
- [ ] Dark mode
- [ ] Integration with vendor CRM systems
- [ ] Slack/Teams integration for alerts

## Requirements

- Python 3.8+
- Internet connection
- Required packages: requests, beautifulsoup4, pandas, lxml

## Contact

For questions about NYPD procurement opportunities, contact: mwbe@nypd.org

## License

MIT License - Free to use and modify
