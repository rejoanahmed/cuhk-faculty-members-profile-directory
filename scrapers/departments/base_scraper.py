"""
Base scraper class for all department scrapers
"""

from abc import ABC, abstractmethod
from typing import Dict, List
from urllib.parse import urljoin

from ..utils.web_utils import WebUtils


class BaseDepartmentScraper(ABC):
    """Abstract base class for department scrapers"""

    def __init__(self, use_selenium: bool = False):
        self.web_utils = WebUtils(use_selenium=use_selenium)
        self.department_name = self.get_department_name()
        self.base_url = self.get_base_url()

    @abstractmethod
    def get_department_name(self) -> str:
        """Return the department name"""
        pass

    @abstractmethod
    def get_base_url(self) -> str:
        """Return the department base URL"""
        pass

    @abstractmethod
    def scrape_faculty(self) -> List[Dict]:
        """Scrape faculty data for this department"""
        pass

    def scrape_individual_profile(self, profile_url: str) -> Dict:
        """
        Scrape individual faculty profile page
        Can be overridden by subclasses for department-specific parsing
        """
        soup = self.web_utils.get_page_content(profile_url)
        if not soup:
            return {}

        profile_data = {}

        # Extract name from page title
        title = soup.find('title')
        if title:
            title_text = title.get_text().strip()
            name = title_text.split('|')[0].strip()
            if name and name not in ['Staff', 'Faculty']:
                profile_data['name'] = name

        # Extract email from mailto links
        email_links = soup.find_all('a', href=lambda x: x and 'mailto:' in x)
        if email_links:
            email = email_links[0].get('href').replace('mailto:', '').strip()
            profile_data['email'] = email

        # Try to extract email from text content
        if 'email' not in profile_data:
            page_text = soup.get_text()
            email = self.web_utils.extract_email(page_text)
            if email:
                profile_data['email'] = email

        return profile_data

    def save_department_data(self, data: List[Dict]) -> None:
        """Save department data to its own directory"""
        if not data:
            print("No data to save")
            return
        
        from ..utils.data_utils import DataUtils
        
        # Clean department name for directory
        dept_name = self.department_name.lower().replace(' ', '_').replace('-', '_')
        
        # Save to department-specific files
        DataUtils.save_to_csv(data, f"{dept_name}_faculty.csv", self.department_name)
        DataUtils.save_to_markdown(data, f"{dept_name}_faculty.md", self.department_name)
        
        # Print statistics
        DataUtils.print_stats(data)
    
    def test_scraper(self) -> List[Dict]:
        """Test this department scraper in isolation"""
        print(f"🧪 Testing {self.department_name} scraper in isolation...")
        
        try:
            data = self.scrape_faculty()
            
            if data:
                print(f"✅ Successfully scraped {len(data)} faculty members")
                self.save_department_data(data)
                print(f"📁 Results saved in output/departments/{self.department_name.lower().replace(' ', '_').replace('-', '_')}/")
            else:
                print(f"⚠️  No data found for {self.department_name}")
            
            return data
            
        except Exception as e:
            print(f"❌ Error testing {self.department_name}: {e}")
            return []
        
        finally:
            self.close()
    
    def close(self):
        """Close web utils resources"""
        self.web_utils.close()
