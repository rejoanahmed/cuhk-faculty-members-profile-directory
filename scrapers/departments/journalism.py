"""
School of Journalism and Communication scraper
"""

from typing import Dict, List

from .base_scraper import BaseDepartmentScraper


class JournalismScraper(BaseDepartmentScraper):
    """Scraper for School of Journalism and Communication"""

    def get_department_name(self) -> str:
        return "School of Journalism and Communication"

    def get_base_url(self) -> str:
        return "http://www.com.cuhk.edu.hk/"

    def scrape_faculty(self) -> List[Dict]:
        """Scrape School of Journalism Faculty"""
        print(f"Scraping {self.department_name}...")

        # TODO: Implement Journalism school scraping
        print("  ⚠️  Journalism scraper not yet implemented")
        return []
