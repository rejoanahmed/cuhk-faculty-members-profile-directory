"""
School of Governance and Policy Science scraper
"""

import time
from typing import Dict, List

from .base_scraper import BaseDepartmentScraper


class GovernanceScraper(BaseDepartmentScraper):
    """Scraper for School of Governance and Policy Science"""

    def get_department_name(self) -> str:
        return "School of Governance and Policy Science"

    def get_base_url(self) -> str:
        return "https://sgps.cuhk.edu.hk/"

    def scrape_faculty(self) -> List[Dict]:
        """Scrape School of Governance and Policy Science Faculty"""
        print(f"Scraping {self.department_name}...")
        
        url = "https://sgps.cuhk.edu.hk/people/academic-staff/"
        print(f"  Scraping faculty: {url}")
        
        soup = self.web_utils.get_page_content(url)
        if not soup:
            return []
        
        faculty_list = []
        
        # Find the people entries container
        people_entries = soup.find('div', class_='people-entries')
        if not people_entries:
            print("    No people-entries found")
            return []
        
        # Find all people entry divs
        people_divs = people_entries.find_all('div', class_='people-entry')
        print(f"    Found {len(people_divs)} faculty members")
        
        for i, people_div in enumerate(people_divs):
            try:
                # Find the people text section
                people_text = people_div.find('div', class_='people-text')
                if not people_text:
                    continue
                
                # Extract name
                name_elem = people_text.find('div', class_='people-name')
                name = ""
                if name_elem:
                    name_link = name_elem.find('a')
                    if name_link:
                        name = self.web_utils.clean_text(name_link.get_text())
                
                # Extract position
                position_elem = people_text.find('div', class_='people-position')
                position = ""
                if position_elem:
                    position = self.web_utils.clean_text(position_elem.get_text())
                
                # Extract email - based on the HTML structure provided
                email_elem = people_text.find('div', class_='people-email')
                email = ""
                if email_elem:
                    # Look for the second span (the one with email text, not icon)
                    spans = email_elem.find_all('span')
                    if len(spans) >= 2:
                        email = self.web_utils.clean_text(spans[1].get_text())
                
                # Extract phone - based on the HTML structure provided  
                phone_elem = people_text.find('div', class_='people-phone')
                phone = ""
                if phone_elem:
                    # Look for the second span (the one with phone text, not icon)
                    spans = phone_elem.find_all('span')
                    if len(spans) >= 2:
                        phone_text = self.web_utils.clean_text(spans[1].get_text())
                        # Only set phone if it contains actual phone number
                        if phone_text and len(phone_text) > 3:
                            phone = phone_text
                
                # Extract profile URL for reference
                profile_url = ""
                profile_link = people_div.find('a', class_='people-link')
                if profile_link:
                    profile_url = profile_link.get('href', '')
                
                if name:  # Only add if we have a name
                    faculty_member = {
                        'name': name,
                        'position': position,
                        'email': email,
                        'phone': phone,
                        'office': '',
                        'department': self.department_name,
                        'source_url': profile_url,
                        'type': 'faculty'
                    }
                    
                    faculty_list.append(faculty_member)
                    print(f"    Found: {faculty_member['name']} - {faculty_member['position']}")
                
            except Exception as e:
                print(f"    Error processing faculty member {i}: {e}")
                continue
        
        return faculty_list
