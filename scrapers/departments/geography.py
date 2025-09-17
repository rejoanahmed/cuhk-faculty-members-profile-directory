"""
Department of Geography and Resource Management scraper
"""

from typing import Dict, List

from .base_scraper import BaseDepartmentScraper


class GeographyScraper(BaseDepartmentScraper):
    """Scraper for Department of Geography and Resource Management"""

    def get_department_name(self) -> str:
        return "Department of Geography and Resource Management"

    def get_base_url(self) -> str:
        return "http://www.grm.cuhk.edu.hk/"

    def scrape_faculty(self) -> List[Dict]:
        """Scrape Department of Geography Faculty"""
        print(f"Scraping {self.department_name}...")

        # TODO: Implement Geography department scraping
        print("  ⚠️  Geography scraper not yet implemented")
        return []
