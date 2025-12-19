"""
Change Detection System for NYPD Procurement Opportunities
Detects new opportunities and sends alerts
"""
import os
import json
import hashlib
from datetime import datetime
from pathlib import Path
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from scraper import NYPDProcurementScraper


class ChangeDetector:
    """Detects changes in NYPD procurement opportunities"""

    def __init__(self, data_dir=None):
        if data_dir is None:
            self.data_dir = Path(__file__).parent.parent / 'data'
        else:
            self.data_dir = Path(data_dir)

        self.data_dir.mkdir(exist_ok=True)
        self.baseline_file = self.data_dir / 'baseline.json'
        self.history_file = self.data_dir / 'history.json'

    def create_opportunity_hash(self, opp):
        """Create unique hash for an opportunity"""
        key = f"{opp['procurement_industry']}|{opp['description']}"
        return hashlib.md5(key.encode()).hexdigest()

    def load_baseline(self):
        """Load the baseline (last known state)"""
        if self.baseline_file.exists():
            with open(self.baseline_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    def save_baseline(self, data):
        """Save new baseline"""
        with open(self.baseline_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load_history(self):
        """Load change history"""
        if self.history_file.exists():
            with open(self.history_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    def save_history(self, history):
        """Save change history"""
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)

    def detect_changes(self, current_data):
        """Detect new and removed opportunities"""
        baseline = self.load_baseline()

        # Create hash sets
        baseline_hashes = {self.create_opportunity_hash(opp): opp for opp in baseline}
        current_hashes = {self.create_opportunity_hash(opp): opp for opp in current_data}

        # Find new opportunities
        new_hashes = set(current_hashes.keys()) - set(baseline_hashes.keys())
        new_opportunities = [current_hashes[h] for h in new_hashes]

        # Find removed opportunities
        removed_hashes = set(baseline_hashes.keys()) - set(current_hashes.keys())
        removed_opportunities = [baseline_hashes[h] for h in removed_hashes]

        changes = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'new_opportunities': new_opportunities,
            'removed_opportunities': removed_opportunities,
            'new_count': len(new_opportunities),
            'removed_count': len(removed_opportunities),
            'total_current': len(current_data),
            'total_baseline': len(baseline)
        }

        # Update history
        if new_opportunities or removed_opportunities:
            history = self.load_history()
            history.append(changes)
            # Keep last 100 changes
            if len(history) > 100:
                history = history[-100:]
            self.save_history(history)

        # Save new baseline
        self.save_baseline(current_data)

        return changes

    def format_change_report(self, changes):
        """Format changes into readable report"""
        report = []
        report.append("=" * 70)
        report.append("NYPD PROCUREMENT CHANGES DETECTED")
        report.append("=" * 70)
        report.append(f"Timestamp: {changes['timestamp']}")
        report.append(f"Total Opportunities: {changes['total_current']}")
        report.append("")

        if changes['new_count'] > 0:
            report.append(f"[NEW] OPPORTUNITIES: {changes['new_count']}")
            report.append("-" * 70)
            for opp in changes['new_opportunities']:
                report.append(f"  Industry: {opp['procurement_industry']}")
                report.append(f"  Description: {opp['description']}")
                report.append("")
        else:
            report.append("[OK] No new opportunities detected")
            report.append("")

        if changes['removed_count'] > 0:
            report.append(f"[REMOVED] OPPORTUNITIES: {changes['removed_count']}")
            report.append("-" * 70)
            for opp in changes['removed_opportunities']:
                report.append(f"  Industry: {opp['procurement_industry']}")
                report.append(f"  Description: {opp['description']}")
                report.append("")

        report.append("=" * 70)
        report.append("Contact: mwbe@nypd.org")
        report.append("Max Award: $1,500,000")
        report.append("=" * 70)

        return "\n".join(report)


class EmailAlerter:
    """Send email alerts for new opportunities"""

    def __init__(self, smtp_server=None, smtp_port=None, username=None, password=None):
        self.smtp_server = smtp_server or os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = smtp_port or int(os.getenv('SMTP_PORT', '587'))
        self.username = username or os.getenv('EMAIL_USERNAME')
        self.password = password or os.getenv('EMAIL_PASSWORD')

    def send_alert(self, changes, to_email, from_email=None):
        """Send email alert about changes"""
        if from_email is None:
            from_email = self.username

        if not self.username or not self.password:
            print("WARNING: Email credentials not configured. Skipping email.")
            print("Set EMAIL_USERNAME and EMAIL_PASSWORD environment variables.")
            return False

        # Only send if there are new opportunities
        if changes['new_count'] == 0:
            print("No new opportunities - skipping email")
            return False

        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🚨 {changes['new_count']} NEW NYPD Procurement Opportunities!"
            msg['From'] = from_email
            msg['To'] = to_email

            # Create text and HTML versions
            text_content = self.create_text_email(changes)
            html_content = self.create_html_email(changes)

            part1 = MIMEText(text_content, 'plain')
            part2 = MIMEText(html_content, 'html')

            msg.attach(part1)
            msg.attach(part2)

            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)

            print(f"✅ Alert email sent to {to_email}")
            return True

        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return False

    def create_text_email(self, changes):
        """Create plain text email"""
        lines = []
        lines.append(f"🚨 {changes['new_count']} NEW NYPD Procurement Opportunities Detected!")
        lines.append("")
        lines.append(f"Detected at: {changes['timestamp']}")
        lines.append("")

        for i, opp in enumerate(changes['new_opportunities'], 1):
            lines.append(f"{i}. {opp['procurement_industry']}: {opp['description']}")

        lines.append("")
        lines.append("⚡ ACTION REQUIRED: Contact mwbe@nypd.org IMMEDIATELY")
        lines.append("")
        lines.append("Details:")
        lines.append("- Max Award: $1,500,000")
        lines.append("- Requirements: City-certified M/WBE")
        lines.append("- URL: https://www.nyc.gov/site/nypd/about/about-nypd/mwbe-small-purchases.page")

        return "\n".join(lines)

    def create_html_email(self, changes):
        """Create HTML email"""
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; }}
                .header {{ background-color: #003366; color: white; padding: 20px; text-align: center; }}
                .alert {{ background-color: #ff6b6b; color: white; padding: 15px; margin: 20px 0; border-radius: 5px; }}
                .opportunity {{ background-color: #f8f9fa; padding: 15px; margin: 10px 0; border-left: 4px solid #0066cc; }}
                .industry {{ font-weight: bold; color: #003366; }}
                .description {{ margin-top: 5px; }}
                .action {{ background-color: #28a745; color: white; padding: 15px; margin: 20px 0; text-align: center; border-radius: 5px; }}
                .footer {{ background-color: #f8f9fa; padding: 15px; margin-top: 20px; text-align: center; font-size: 12px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🚨 NEW NYPD Procurement Opportunities!</h1>
            </div>

            <div class="alert">
                <strong>{changes['new_count']} NEW Opportunities Detected</strong><br>
                Timestamp: {changes['timestamp']}
            </div>

            <h2>New Opportunities:</h2>
        """

        for i, opp in enumerate(changes['new_opportunities'], 1):
            html += f"""
            <div class="opportunity">
                <div class="industry">{i}. {opp['procurement_industry']}</div>
                <div class="description">{opp['description']}</div>
            </div>
            """

        html += """
            <div class="action">
                <h3>⚡ ACTION REQUIRED</h3>
                <p>Contact <strong>mwbe@nypd.org</strong> IMMEDIATELY to express interest!</p>
            </div>

            <div class="footer">
                <p><strong>Details:</strong></p>
                <p>Max Award: $1,500,000 | Requirements: City-certified M/WBE</p>
                <p><a href="https://www.nyc.gov/site/nypd/about/about-nypd/mwbe-small-purchases.page">View Full List</a></p>
            </div>
        </body>
        </html>
        """

        return html


def main():
    """Main execution - check for changes and send alerts"""
    print("NYPD Procurement Change Detector")
    print("-" * 70)

    # Scrape current data
    scraper = NYPDProcurementScraper()
    current_data = scraper.scrape()

    if not current_data:
        print("Failed to scrape data")
        return

    # Detect changes
    detector = ChangeDetector()
    changes = detector.detect_changes(current_data)

    # Print report
    report = detector.format_change_report(changes)
    print("\n" + report)

    # Send email if configured
    to_email = os.getenv('ALERT_EMAIL')
    if to_email and (changes['new_count'] > 0 or changes['removed_count'] > 0):
        alerter = EmailAlerter()
        alerter.send_alert(changes, to_email)
    elif not to_email:
        print("\n[INFO] To enable email alerts, set ALERT_EMAIL environment variable")

    # Save report
    output_dir = Path(__file__).parent.parent / 'output'
    output_dir.mkdir(exist_ok=True)
    report_file = output_dir / f"change_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"\nReport saved to: {report_file}")


if __name__ == "__main__":
    main()
