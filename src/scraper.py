"""
NYPD MWBE Small Purchases Web Scraper
Scrapes procurement opportunities from NYC.gov NYPD page
"""
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import json
import os

class NYPDProcurementScraper:
    """Scraper for NYPD MWBE Small Purchase opportunities"""

    def __init__(self):
        self.url = "https://www.nyc.gov/site/nypd/about/about-nypd/mwbe-small-purchases.page"
        self.data = []

    def scrape(self):
        """Scrape the NYPD procurement page"""
        print(f"Scraping {self.url}...")

        try:
            # Fetch the page
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(self.url, headers=headers, timeout=30)
            response.raise_for_status()

            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')

            # Find the table
            table = soup.find('table')

            if not table:
                print("WARNING: No table found on page. Page structure may have changed.")
                return []

            # Extract headers
            headers_row = table.find('tr')
            headers = [th.get_text(strip=True) for th in headers_row.find_all(['th', 'td'])]

            print(f"Found table with headers: {headers}")

            # Extract data rows
            rows = table.find_all('tr')[1:]  # Skip header row

            for row in rows:
                cells = row.find_all('td')
                if len(cells) >= 2:
                    procurement_data = {
                        'procurement_industry': cells[0].get_text(strip=True),
                        'description': cells[1].get_text(strip=True),
                        'scraped_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
                    self.data.append(procurement_data)

            print(f"Successfully scraped {len(self.data)} procurement opportunities")
            return self.data

        except requests.RequestException as e:
            print(f"ERROR: Failed to fetch page: {e}")
            return []
        except Exception as e:
            print(f"ERROR: Unexpected error during scraping: {e}")
            return []

    def save_to_csv(self, filename=None):
        """Save scraped data to CSV"""
        if not self.data:
            print("No data to save")
            return None

        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'nypd_procurement_{timestamp}.csv'

        # Ensure output directory exists
        output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output')
        os.makedirs(output_dir, exist_ok=True)

        filepath = os.path.join(output_dir, filename)

        # Convert to DataFrame and save
        df = pd.DataFrame(self.data)
        df.to_csv(filepath, index=False)

        print(f"Data saved to: {filepath}")
        return filepath

    def save_to_json(self, filename=None):
        """Save scraped data to JSON"""
        if not self.data:
            print("No data to save")
            return None

        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'nypd_procurement_{timestamp}.json'

        output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output')
        os.makedirs(output_dir, exist_ok=True)

        filepath = os.path.join(output_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

        print(f"Data saved to: {filepath}")
        return filepath

    def get_summary(self):
        """Get summary statistics of scraped data"""
        if not self.data:
            return "No data available"

        df = pd.DataFrame(self.data)

        summary = {
            'total_opportunities': len(df),
            'by_industry': df['procurement_industry'].value_counts().to_dict(),
            'scrape_date': df['scraped_date'].iloc[0] if len(df) > 0 else None
        }

        return summary

    def print_summary(self):
        """Print summary to console"""
        summary = self.get_summary()

        if isinstance(summary, str):
            print(summary)
            return

        print("\n" + "="*60)
        print("NYPD PROCUREMENT OPPORTUNITIES SUMMARY")
        print("="*60)
        print(f"Total Opportunities: {summary['total_opportunities']}")
        print(f"Scrape Date: {summary['scrape_date']}")
        print("\nBy Industry:")
        for industry, count in sorted(summary['by_industry'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {industry}: {count}")
        print("="*60 + "\n")


def main():
    """Main execution function"""
    print("NYPD MWBE Small Purchases Scraper")
    print("-" * 60)

    # Create scraper
    scraper = NYPDProcurementScraper()

    # Scrape data
    data = scraper.scrape()

    if data:
        # Print summary
        scraper.print_summary()

        # Save to CSV
        scraper.save_to_csv()

        # Save to JSON
        scraper.save_to_json()

        print("\nScraping completed successfully!")
    else:
        print("\nScraping failed - no data collected")


if __name__ == "__main__":
    main()
