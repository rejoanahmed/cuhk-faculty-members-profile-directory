"""
Department of Psychology scraper
"""

from typing import Dict, List

from .base_scraper import BaseDepartmentScraper


class PsychologyScraper(BaseDepartmentScraper):
    """Scraper for Department of Psychology"""

    def get_department_name(self) -> str:
        return "Department of Psychology"

    def get_base_url(self) -> str:
        return "http://www.psy.cuhk.edu.hk/"

    def scrape_faculty(self) -> List[Dict]:
        """Scrape Department of Psychology Faculty"""
        print(f"Scraping {self.department_name}...")

        # TODO: Implement Psychology department scraping
        print("  ⚠️  Psychology scraper not yet implemented")
        return []
