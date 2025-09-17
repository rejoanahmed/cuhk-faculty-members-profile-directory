"""
Department of Psychology scraper
"""

import time
from typing import Dict, List
from urllib.parse import urljoin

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
        
        url = "https://www.psy.cuhk.edu.hk/index.php/people/faculty"
        print(f"  Scraping faculty: {url}")
        
        soup = self.web_utils.get_page_content(url)
        if not soup:
            return []
        
        faculty_list = []
        
        # Find the page content
        page_content = soup.find('div', class_='page-content')
        if not page_content:
            print("    No page-content found")
            return []
        
        # Find all sppb-addon-persion divs (faculty cards)
        faculty_cards = page_content.find_all('div', class_='sppb-addon-persion')
        print(f"    Found {len(faculty_cards)} faculty members")
        
        for i, card in enumerate(faculty_cards):
            try:
                # Extract basic info from faculty card
                person_info = card.find('div', class_='sppb-person-information-wrap')
                if not person_info:
                    continue
                
                # Extract name
                name_elem = person_info.find('span', class_='sppb-person-name')
                name = ""
                if name_elem:
                    # Clean HTML tags from name
                    name_text = name_elem.get_text()
                    name = self.web_utils.clean_text(name_text)
                
                # Extract basic qualifications and position from introtext
                introtext_elem = person_info.find('div', class_='sppb-person-introtext')
                position = ""
                basic_quals = ""
                profile_url = ""
                
                if introtext_elem:
                    intro_text = introtext_elem.get_text()
                    lines = [line.strip() for line in intro_text.split('\n') if line.strip()]
                    
                    # First line is usually qualifications, then position
                    if lines:
                        if 'Ph.D.' in lines[0] or 'PsyD' in lines[0] or 'DClinPsy' in lines[0]:
                            basic_quals = lines[0]
                            if len(lines) > 1:
                                position = lines[1]
                        else:
                            position = lines[0]
                    
                    # Extract profile URL
                    details_link = introtext_elem.find('a')
                    if details_link:
                        href = details_link.get('href')
                        if href:
                            # Handle relative URLs
                            if href.startswith('/'):
                                profile_url = f"https://www.psy.cuhk.edu.hk{href}"
                            elif href.startswith('http'):
                                profile_url = href
                            else:
                                # Already formatted URL
                                profile_url = href
                
                # Get detailed info from individual profile page if URL exists
                profile_details = {}
                if profile_url and 'psy.cuhk.edu.hk' in profile_url:
                    profile_details = self.scrape_individual_profile(profile_url)
                
                # Combine data, prefer listing page name and listing qualifications, but profile contact details
                faculty_member = {
                    'name': name or profile_details.get('name', 'Unknown'),  # Prefer listing name
                    'position': profile_details.get('position') or position,
                    'email': profile_details.get('email', ''),
                    'phone': profile_details.get('phone', ''),
                    'fax': profile_details.get('fax', ''),
                    'office': profile_details.get('office', ''),
                    'website': profile_details.get('website', ''),
                    'qualifications': basic_quals or profile_details.get('qualifications', ''),  # Prefer listing qualifications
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
        """Scrape individual Psychology faculty profile page with detailed parsing"""
        soup = self.web_utils.get_page_content(profile_url)
        if not soup:
            return {}
        
        profile_data = {}
        
        # Find the main content row
        main_row = soup.find('div', class_='sppb-row')
        if not main_row:
            return {}
        
        # Extract name from header
        header_elem = main_row.find('h2', class_='sppb-addon-title')
        if header_elem:
            name_text = header_elem.get_text()
            profile_data['name'] = self.web_utils.clean_text(name_text)
        
        # Find the contact information columns
        text_blocks = main_row.find_all('div', class_='sppb-addon-text-block')
        
        # Look for the contact information text blocks
        contact_labels = []
        contact_values = []
        
        for text_block in text_blocks:
            content = text_block.find('div', class_='sppb-addon-content')
            if content:
                text = content.get_text().strip()
                if 'Qualifications:' in text:
                    # This is the labels column
                    lines = [line.strip().rstrip(':') for line in text.split('\n') if line.strip()]
                    contact_labels = lines
                elif any(keyword in text.lower() for keyword in ['ph.d.', 'professor', '@cuhk.edu.hk', 'rm ']):
                    # This is the values column
                    content_html = str(content)
                    # Split by <br> tags and clean
                    import re
                    lines = re.split(r'<br\s*/?>', content_html)
                    contact_values = [self.web_utils.clean_text(line) for line in lines if self.web_utils.clean_text(line)]
        
        # Map labels to values
        if contact_labels and contact_values:
            for i, label in enumerate(contact_labels):
                if i < len(contact_values):
                    value = contact_values[i]
                    label_lower = label.lower()
                    
                    if 'qualification' in label_lower:
                        profile_data['qualifications'] = value
                    elif 'appointment' in label_lower or 'position' in label_lower:
                        profile_data['position'] = value
                    elif 'office' in label_lower:
                        profile_data['office'] = value
                    elif 'email' in label_lower:
                        # Extract email from potential link
                        if '@' in value:
                            profile_data['email'] = value
                    elif 'tel' in label_lower or 'phone' in label_lower:
                        profile_data['phone'] = value
                    elif 'fax' in label_lower:
                        profile_data['fax'] = value
                    elif 'website' in label_lower:
                        if 'http' in value:
                            profile_data['website'] = value
        
        return profile_data
