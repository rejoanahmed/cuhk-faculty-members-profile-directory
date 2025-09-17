"""
Main CUHK Faculty Scraper
Coordinates scraping across all departments
"""

import time
from typing import Dict, List

from .departments.architecture import ArchitectureScraper
from .departments.economics import EconomicsScraper
from .departments.geography import GeographyScraper
from .departments.governance import GovernanceScraper
from .departments.journalism import JournalismScraper
from .departments.psychology import PsychologyScraper
from .departments.social_work import SocialWorkScraper
from .utils.data_utils import DataUtils


class CUHKScraper:
    """Main scraper that coordinates all department scrapers"""

    def __init__(self, use_selenium: bool = False):
        self.use_selenium = use_selenium
        self.data_utils = DataUtils()

        # Initialize department scrapers
        self.department_scrapers = {
            'architecture': ArchitectureScraper(use_selenium=use_selenium),
            'economics': EconomicsScraper(use_selenium=use_selenium),
            'geography': GeographyScraper(use_selenium=use_selenium),
            'governance': GovernanceScraper(use_selenium=use_selenium),
            'journalism': JournalismScraper(use_selenium=use_selenium),
            'psychology': PsychologyScraper(use_selenium=use_selenium),
            'social_work': SocialWorkScraper(use_selenium=use_selenium),
            # Add other departments as they're implemented
            # etc.
        }

    def scrape_all_departments(self) -> List[Dict]:
        """Scrape all departments and return combined data"""
        print("🎯 Starting CUHK Social Science Faculty scraping...")
        print(f"📋 Departments to scrape: {len(self.department_scrapers)}")

        all_faculty_data = []

        for dept_name, scraper in self.department_scrapers.items():
            try:
                print(f"\n🏛️  Processing {scraper.department_name}...")
                faculty_data = scraper.scrape_faculty()

                if faculty_data:
                    all_faculty_data.extend(faculty_data)
                    print(f"✅ {scraper.department_name}: {len(faculty_data)} faculty members")
                else:
                    print(f"⚠️  {scraper.department_name}: No data found")

                # Add delay between departments to be respectful
                time.sleep(2)

            except Exception as e:
                print(f"❌ Error scraping {dept_name}: {e}")
                continue

        print(f"\n🎉 Scraping completed!")
        print(f"📊 Total faculty members found: {len(all_faculty_data)}")

        # Print statistics
        self.data_utils.print_stats(all_faculty_data)

        return all_faculty_data

    def scrape_department(self, department: str) -> List[Dict]:
        """Scrape a specific department"""
        if department not in self.department_scrapers:
            print(f"❌ Department '{department}' not found")
            print(f"Available departments: {list(self.department_scrapers.keys())}")
            return []

        scraper = self.department_scrapers[department]
        print(f"🏛️  Scraping {scraper.department_name}...")

        try:
            faculty_data = scraper.scrape_faculty()
            print(f"✅ Found {len(faculty_data)} faculty members")
            return faculty_data
        except Exception as e:
            print(f"❌ Error scraping {department}: {e}")
            return []

    def save_to_csv(self, data: List[Dict], filename: str = "cuhk_faculty.csv") -> None:
        """Save data to CSV file"""
        self.data_utils.save_to_csv(data, filename)

    def save_to_markdown(self, data: List[Dict], filename: str = "cuhk_faculty_scraped.md") -> None:
        """Save data to Markdown file"""
        self.data_utils.save_to_markdown(data, filename)

    def close(self):
        """Close all scraper resources"""
        for scraper in self.department_scrapers.values():
            scraper.close()


def main():
    """Main entry point"""
    scraper = CUHKScraper(use_selenium=False)

    try:
        # Scrape all departments
        faculty_data = scraper.scrape_all_departments()

        if faculty_data:
            # Save results
            scraper.save_to_csv(faculty_data)
            scraper.save_to_markdown(faculty_data)
            print(f"\n💾 Results saved to cuhk_faculty.csv and cuhk_faculty_scraped.md")
        else:
            print("❌ No data collected")

    finally:
        scraper.close()


if __name__ == "__main__":
    main()
