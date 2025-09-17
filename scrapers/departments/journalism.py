"""
School of Journalism and Communication scraper
"""

import time
from typing import Dict, List
from urllib.parse import urljoin

from .base_scraper import BaseDepartmentScraper


class JournalismScraper(BaseDepartmentScraper):
    """Scraper for School of Journalism and Communication"""

    def get_department_name(self) -> str:
        return "School of Journalism and Communication"

    def get_base_url(self) -> str:
        return "http://www.com.cuhk.edu.hk/"

    def scrape_faculty(self) -> List[Dict]:
        """Scrape School of Journalism and Communication Faculty"""
        print(f"Scraping {self.department_name}...")
        
        url = "https://www.com.cuhk.edu.hk/people-page/teaching-staff/"
        print(f"  Scraping faculty: {url}")
        
        soup = self.web_utils.get_page_content(url)
        if not soup:
            return []
        
        faculty_list = []
        
        # Find the layout container
        cu_layout = soup.find('div', class_='cu-layout')
        if not cu_layout:
            print("    No cu-layout found")
            return []
        
        # Find all cu-item divs
        cu_items = cu_layout.find_all('div', class_='cu-item')
        print(f"    Found {len(cu_items)} faculty members")
        
        for i, cu_item in enumerate(cu_items):
            try:
                # Extract profile URL
                profile_link = cu_item.find('a')
                if not profile_link:
                    continue
                
                profile_url = profile_link.get('href')
                if not profile_url:
                    continue
                
                # Extract basic info from listing page
                cu_staff_title = cu_item.find('div', class_='cu-staff-title')
                if not cu_staff_title:
                    continue
                
                # Extract name
                name_elem = cu_staff_title.find('h5')
                name = ""
                if name_elem:
                    name_link = name_elem.find('a')
                    if name_link:
                        name = self.web_utils.clean_text(name_link.get_text())
                
                # Extract position
                term_elem = cu_staff_title.find('div', class_='cu-term')
                position = ""
                if term_elem:
                    position = self.web_utils.clean_text(term_elem.get_text())
                
                # Get detailed info from individual profile page
                profile_details = self.scrape_individual_profile(profile_url)
                
                # Combine data, prefer profile page data if available
                faculty_member = {
                    'name': profile_details.get('name') or name,
                    'position': profile_details.get('position') or position,
                    'email': profile_details.get('email', ''),
                    'phone': profile_details.get('phone', ''),
                    'fax': profile_details.get('fax', ''),
                    'website': profile_details.get('website', ''),
                    'qualifications': profile_details.get('qualifications', ''),
                    'department': self.department_name,
                    'source_url': profile_url,
                    'type': 'faculty'
                }
                
                faculty_list.append(faculty_member)
                print(f"    Found: {faculty_member['name']} - {faculty_member['position']}")
                
                # Be respectful with delays
                if i % 10 == 0:
                    time.sleep(1)
                
            except Exception as e:
                print(f"    Error processing faculty member {i}: {e}")
                continue
        
        return faculty_list
    
    def scrape_individual_profile(self, profile_url: str) -> Dict:
        """Scrape individual Journalism faculty profile page with detailed parsing"""
        soup = self.web_utils.get_page_content(profile_url)
        if not soup:
            return {}
        
        profile_data = {}
        
        # Find the people information div
        people_info = soup.find('div', class_='people-information')
        if not people_info:
            return {}
        
        # Extract info section
        info_section = people_info.find('div', class_='info')
        if not info_section:
            return {}
        
        # Extract name
        title_elem = info_section.find('h3', class_='title')
        if title_elem:
            profile_data['name'] = self.web_utils.clean_text(title_elem.get_text())
        
        # Extract position
        subtitle_elem = info_section.find('h5', class_='sub-title')
        if subtitle_elem:
            profile_data['position'] = self.web_utils.clean_text(subtitle_elem.get_text())
        
        # Extract qualifications from plan paragraphs
        plan_elems = info_section.find_all('p', class_='plan')
        qualifications = []
        for plan_elem in plan_elems:
            qual_text = self.web_utils.clean_text(plan_elem.get_text())
            if qual_text and any(degree in qual_text for degree in ['B.A.', 'B.S.', 'M.A.', 'M.S.', 'Ph.D.', 'PhD']):
                qualifications.append(qual_text)
        
        if qualifications:
            profile_data['qualifications'] = '; '.join(qualifications)
        
        # Extract contact information
        contact_section = info_section.find('div', class_='contact')
        if contact_section:
            # Extract phone
            phone_elem = contact_section.find('a', class_='phone')
            if phone_elem:
                phone_text = phone_elem.get_text().strip()
                profile_data['phone'] = phone_text
            
            # Extract fax
            fax_elem = contact_section.find('a', class_='fax')
            if fax_elem:
                fax_text = fax_elem.get_text().strip()
                profile_data['fax'] = fax_text
            
            # Extract email and website
            mail_elems = contact_section.find_all('a', class_='mail')
            for mail_elem in mail_elems:
                href = mail_elem.get('href', '')
                text = mail_elem.get_text().strip()
                
                if href.startswith('mailto:'):
                    profile_data['email'] = href.replace('mailto:', '')
                elif href.startswith('http'):
                    profile_data['website'] = text
        
        return profile_data
