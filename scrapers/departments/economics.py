"""
Department of Economics scraper
"""

from typing import Dict, List

from .base_scraper import BaseDepartmentScraper


class EconomicsScraper(BaseDepartmentScraper):
    """Scraper for Department of Economics"""

    def get_department_name(self) -> str:
        return "Department of Economics"

    def get_base_url(self) -> str:
        return "http://www.econ.cuhk.edu.hk/"

    def scrape_faculty(self) -> List[Dict]:
        """Scrape Department of Economics Faculty"""
        print(f"Scraping {self.department_name}...")

        # TODO: Implement Economics department scraping
        print("  ⚠️  Economics scraper not yet implemented")
        return []
