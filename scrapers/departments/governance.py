"""
School of Governance and Policy Science scraper
"""

from typing import Dict, List

from .base_scraper import BaseDepartmentScraper


class GovernanceScraper(BaseDepartmentScraper):
    """Scraper for School of Governance and Policy Science"""

    def get_department_name(self) -> str:
        return "School of Governance and Policy Science"

    def get_base_url(self) -> str:
        return "https://sgps.cuhk.edu.hk/"

    def scrape_faculty(self) -> List[Dict]:
        """Scrape School of Governance Faculty"""
        print(f"Scraping {self.department_name}...")

        # TODO: Implement Governance school scraping
        print("  ⚠️  Governance scraper not yet implemented")
        return []
