"""
Department of Geography and Resource Management scraper
"""

import time
from typing import Dict, List
from urllib.parse import urljoin

from .base_scraper import BaseDepartmentScraper


class GeographyScraper(BaseDepartmentScraper):
    """Scraper for Department of Geography and Resource Management"""

    def get_department_name(self) -> str:
        return "Department of Geography and Resource Management"

    def get_base_url(self) -> str:
        return "http://www.grm.cuhk.edu.hk/"

    def scrape_faculty(self) -> List[Dict]:
        """Scrape Department of Geography and Resource Management Faculty"""
        print(f"Scraping {self.department_name}...")
        
        url = "https://www.grm.cuhk.edu.hk/en/about/people/faculty/"
        print(f"  Scraping faculty: {url}")
        
        soup = self.web_utils.get_page_content(url)
        if not soup:
            return []
        
        faculty_list = []
        
        # Find the member rows container
        member_rows = soup.find('div', class_='member-rows')
        if not member_rows:
            print("    No member-rows found")
            return []
        
        # Find all member row divs
        member_divs = member_rows.find_all('div', class_='member-row')
        print(f"    Found {len(member_divs)} faculty members")
        
        for i, member_div in enumerate(member_divs):
            try:
                # Extract profile URL
                profile_link = member_div.find('a', class_='member-photo')
                if not profile_link:
                    continue
                
                profile_url = profile_link.get('href')
                if not profile_url:
                    continue
                
                # Extract basic info from listing page
                member_detail = member_div.find('div', class_='member-detail')
                if not member_detail:
                    continue
                
                # Extract name
                name_elem = member_detail.find('h2')
                if name_elem:
                    name_link = name_elem.find('a')
                    name = self.web_utils.clean_text(name_link.get_text()) if name_link else self.web_utils.clean_text(name_elem.get_text())
                else:
                    name = ""
                
                # Extract phone and email from listing
                phone = ""
                email = ""
                
                # Find phone (usually the first <a> without href or with cursor:unset)
                phone_elem = member_detail.find('a', style=lambda x: x and 'cursor:unset' in x)
                if phone_elem:
                    phone = self.web_utils.clean_text(phone_elem.get_text())
                
                # Find email (usually the last <a> with mailto)
                email_elem = member_detail.find('a', href=lambda x: x and 'mailto:' in x)
                if email_elem:
                    email = email_elem.get('href').replace('mailto:', '').strip()
                
                # Get detailed info from individual profile page
                profile_details = self.scrape_individual_profile(profile_url)
                
                # Combine data, prefer profile page data if available
                faculty_member = {
                    'name': profile_details.get('name') or name,
                    'position': profile_details.get('position', ''),
                    'email': profile_details.get('email') or email,
                    'phone': profile_details.get('phone') or phone,
                    'office': profile_details.get('office', ''),
                    'qualifications': profile_details.get('qualifications', ''),
                    'cv_url': profile_details.get('cv_url', ''),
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
        """Scrape individual Geography faculty profile page with detailed parsing"""
        soup = self.web_utils.get_page_content(profile_url)
        if not soup:
            return {}
        
        profile_data = {}
        
        # Find the profile content div
        pb_content = soup.find('div', class_='pb-content')
        if not pb_content:
            return {}
        
        # Extract name
        name_elem = pb_content.find('h3', class_='pb-name')
        if name_elem:
            profile_data['name'] = self.web_utils.clean_text(name_elem.get_text())
        
        # Extract position and qualifications from pb-title
        pb_title = pb_content.find('div', class_='pb-title')
        if pb_title:
            # Extract position (usually in h4 tags)
            position_elems = pb_title.find_all('h4')
            positions = []
            for pos_elem in position_elems:
                if 'pb-phone' not in pos_elem.get('class', []):
                    pos_text = self.web_utils.clean_text(pos_elem.get_text())
                    if pos_text and '(' not in pos_text:  # Skip phone numbers
                        positions.append(pos_text)
            
            if positions:
                profile_data['position'] = '; '.join(positions)
            
            # Extract qualifications (usually in <p> tags)
            qual_elems = pb_title.find_all('p')
            qualifications = []
            for qual_elem in qual_elems:
                qual_text = self.web_utils.clean_text(qual_elem.get_text())
                if qual_text and any(degree in qual_text for degree in ['BSc', 'MSc', 'PhD', 'MA', 'BA', 'MPhil']):
                    qualifications.append(qual_text)
            
            if qualifications:
                profile_data['qualifications'] = '; '.join(qualifications)
            
            # Extract phone
            phone_elem = pb_title.find('h4', class_='pb-phone')
            if phone_elem:
                profile_data['phone'] = self.web_utils.clean_text(phone_elem.get_text())
            
            # Extract email
            email_elem = pb_title.find('a', class_='pb-email')
            if email_elem:
                email = email_elem.get('href', '').replace('mailto:', '').strip()
                if email:
                    profile_data['email'] = email
            
            # Extract CV URL
            cv_elem = pb_title.find('a', class_='pb-cv')
            if cv_elem:
                cv_url = cv_elem.get('href', '')
                if cv_url:
                    profile_data['cv_url'] = urljoin(profile_url, cv_url)
        
        return profile_data
