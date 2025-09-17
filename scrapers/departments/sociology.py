"""
Department of Sociology scraper
"""

from typing import Dict, List

from .base_scraper import BaseDepartmentScraper


class SociologyScraper(BaseDepartmentScraper):
    """Scraper for Department of Sociology"""

    def get_department_name(self) -> str:
        return "Department of Sociology"

    def get_base_url(self) -> str:
        return "https://www.soc.cuhk.edu.hk"

    def scrape_faculty(self) -> List[Dict]:
        """Scrape Department of Sociology Faculty"""
        print(f"Scraping {self.department_name}...")

        # TODO: Implement Sociology department scraping
        print("  ⚠️  Sociology scraper not yet implemented")
        return []
