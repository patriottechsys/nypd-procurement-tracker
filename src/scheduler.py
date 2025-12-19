"""
Automated Scheduler for NYPD Procurement Monitoring
Runs change detection at specified intervals
"""
import schedule
import time
from datetime import datetime
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from change_detector import ChangeDetector, EmailAlerter
from scraper import NYPDProcurementScraper


class ProcurementMonitor:
    """Automated monitoring system"""

    def __init__(self, check_interval_minutes=60):
        self.check_interval = check_interval_minutes
        self.scraper = NYPDProcurementScraper()
        self.detector = ChangeDetector()
        self.alerter = EmailAlerter()
        self.run_count = 0

    def check_for_changes(self):
        """Run a single check"""
        self.run_count += 1
        print("\n" + "=" * 70)
        print(f"CHECK #{self.run_count} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70)

        try:
            # Scrape current data
            print("Scraping NYPD procurement page...")
            current_data = self.scraper.scrape()

            if not current_data:
                print("❌ Failed to scrape data")
                return

            # Detect changes
            print("Analyzing changes...")
            changes = self.detector.detect_changes(current_data)

            # Print summary
            print(f"\nResults:")
            print(f"  Total Opportunities: {changes['total_current']}")
            print(f"  New: {changes['new_count']}")
            print(f"  Removed: {changes['removed_count']}")

            # Send alert if new opportunities
            if changes['new_count'] > 0:
                print(f"\n🚨 {changes['new_count']} NEW OPPORTUNITIES DETECTED!")
                print("Details:")
                for opp in changes['new_opportunities']:
                    print(f"  - {opp['procurement_industry']}: {opp['description']}")

                # Try to send email
                import os
                alert_email = os.getenv('ALERT_EMAIL')
                if alert_email:
                    print(f"\nSending alert to {alert_email}...")
                    self.alerter.send_alert(changes, alert_email)
                else:
                    print("\n⚠️  Email alerts not configured")
            else:
                print("\n✅ No new opportunities (monitoring continues)")

            # Save report
            report = self.detector.format_change_report(changes)
            output_dir = Path(__file__).parent.parent / 'output'
            output_dir.mkdir(exist_ok=True)
            report_file = output_dir / f"check_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report)

            print(f"Report saved: {report_file.name}")

        except Exception as e:
            print(f"❌ Error during check: {e}")
            import traceback
            traceback.print_exc()

        print(f"\nNext check in {self.check_interval} minutes...")

    def start(self):
        """Start the monitoring system"""
        print("=" * 70)
        print("NYPD PROCUREMENT AUTOMATED MONITOR")
        print("=" * 70)
        print(f"Check Interval: Every {self.check_interval} minutes")
        print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("Press Ctrl+C to stop")
        print("=" * 70)

        # Run initial check
        self.check_for_changes()

        # Schedule regular checks
        schedule.every(self.check_interval).minutes.do(self.check_for_changes)

        # Run scheduler loop
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\nMonitoring stopped by user")
            print(f"Total checks performed: {self.run_count}")


def main():
    """Main execution"""
    import argparse

    parser = argparse.ArgumentParser(description='NYPD Procurement Automated Monitor')
    parser.add_argument('--interval', type=int, default=60,
                        help='Check interval in minutes (default: 60)')
    parser.add_argument('--once', action='store_true',
                        help='Run once and exit (no continuous monitoring)')

    args = parser.parse_args()

    monitor = ProcurementMonitor(check_interval_minutes=args.interval)

    if args.once:
        # Run once
        monitor.check_for_changes()
    else:
        # Run continuously
        monitor.start()


if __name__ == "__main__":
    main()
