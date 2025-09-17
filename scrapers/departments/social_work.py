"""
Department of Social Work scraper
"""

from typing import Dict, List

from .base_scraper import BaseDepartmentScraper


class SocialWorkScraper(BaseDepartmentScraper):
    """Scraper for Department of Social Work"""

    def get_department_name(self) -> str:
        return "Department of Social Work"

    def get_base_url(self) -> str:
        return "http://www.cuhk.edu.hk/swk/"

    def scrape_faculty(self) -> List[Dict]:
        """Scrape Department of Social Work Faculty"""
        print(f"Scraping {self.department_name}...")

        # TODO: Implement Social Work department scraping
        print("  ⚠️  Social Work scraper not yet implemented")
        return []
