"""
NYPD Procurement Tracker - Web Dashboard
Real-time monitoring dashboard for procurement opportunities
"""
from flask import Flask, render_template, jsonify
from flask_cors import CORS
import sys
from pathlib import Path
from datetime import datetime
import json

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from scraper import NYPDProcurementScraper
from change_detector import ChangeDetector

app = Flask(__name__)
CORS(app)

# Initialize components
scraper = NYPDProcurementScraper()
detector = ChangeDetector()


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')


@app.route('/api/opportunities')
def get_opportunities():
    """Get all current opportunities"""
    try:
        # Load baseline (current state)
        baseline = detector.load_baseline()

        if not baseline:
            # No baseline yet, scrape now
            baseline = scraper.scrape()
            if baseline:
                detector.save_baseline(baseline)

        # Count by industry
        industry_counts = {}
        for opp in baseline:
            industry = opp.get('procurement_industry', 'Unknown')
            industry_counts[industry] = industry_counts.get(industry, 0) + 1

        return jsonify({
            'success': True,
            'total': len(baseline),
            'opportunities': baseline,
            'industry_breakdown': industry_counts,
            'last_updated': baseline[0].get('scraped_date') if baseline else None
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/history')
def get_history():
    """Get change history"""
    try:
        history = detector.load_history()

        # Calculate summary stats
        total_new = sum(h.get('new_count', 0) for h in history)
        total_removed = sum(h.get('removed_count', 0) for h in history)

        return jsonify({
            'success': True,
            'history': history[-50:],  # Last 50 changes
            'total_changes': len(history),
            'total_new': total_new,
            'total_removed': total_removed
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/check-now')
def check_now():
    """Manually trigger a check for new opportunities"""
    try:
        # Scrape current data
        current_data = scraper.scrape()

        if not current_data:
            return jsonify({
                'success': False,
                'error': 'Failed to scrape data'
            }), 500

        # Detect changes
        changes = detector.detect_changes(current_data)

        return jsonify({
            'success': True,
            'changes': changes,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stats')
def get_stats():
    """Get dashboard statistics"""
    try:
        baseline = detector.load_baseline()
        history = detector.load_history()

        # Calculate stats
        stats = {
            'total_opportunities': len(baseline),
            'total_checks': len(history),
            'industries': len(set(opp.get('procurement_industry', 'Unknown') for opp in baseline)),
            'last_updated': baseline[0].get('scraped_date') if baseline else 'Never',
            'last_change': history[-1].get('timestamp') if history else 'None',
            'recent_new': sum(h.get('new_count', 0) for h in history[-10:]),
            'recent_removed': sum(h.get('removed_count', 0) for h in history[-10:])
        }

        # Industry breakdown
        industry_data = {}
        for opp in baseline:
            industry = opp.get('procurement_industry', 'Unknown')
            industry_data[industry] = industry_data.get(industry, 0) + 1

        stats['industry_breakdown'] = industry_data

        return jsonify({
            'success': True,
            'stats': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    print("=" * 70)
    print("NYPD Procurement Tracker - Web Dashboard")
    print("=" * 70)
    print("Starting server...")
    print("Dashboard will be available at: http://localhost:9788")
    print("Press Ctrl+C to stop")
    print("=" * 70)

    app.run(debug=True, host='0.0.0.0', port=9788)
