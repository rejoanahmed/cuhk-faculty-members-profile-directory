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
        
        # Find all sppb-row divs - the contact info is usually in the second row
        all_rows = soup.find_all('div', class_='sppb-row')
        
        contact_row = None
        # Look for the row that contains both name and contact information
        for row in all_rows:
            # Check if this row has both a name header and contact details
            header = row.find('h2', class_='sppb-addon-title')
            all_contents = row.find_all('div', class_='sppb-addon-content')
            
            if header and all_contents:
                # Check all content divs in this row for email/phone info
                has_contact_info = False
                for content in all_contents:
                    content_html = str(content)
                    if '@cuhk.edu.hk' in content_html or 'mailto:' in content_html or '3943' in content_html:
                        has_contact_info = True
                        break
                
                if has_contact_info:
                    contact_row = row
                    # Extract name from this row's header
                    name_text = header.get_text()
                    profile_data['name'] = self.web_utils.clean_text(name_text)
                    break
        
        if not contact_row:
            return profile_data
        
        # Find the contact information in the contact row
        # Look for text blocks with actual data (not the labels)
        text_blocks = contact_row.find_all('div', class_='sppb-addon-text-block')
        
        # Find the values column (contains actual contact info)
        values_content = None
        for text_block in text_blocks:
            content = text_block.find('div', class_='sppb-addon-content')
            if content:
                content_html = str(content)
                # Look for the column with actual data (contains email, phone, etc.)
                if '@cuhk.edu.hk' in content_html or 'mailto:' in content_html:
                    values_content = content
                    break
        
        if values_content:
            # Parse the values content which is structured as <p> with <br> separated lines
            p_elem = values_content.find('p')
            if p_elem:
                # Convert to string and split by <br> tags
                import re
                content_html = str(p_elem)
                lines = re.split(r'<br\s*/?>', content_html)
                
                # Clean each line and extract information
                cleaned_lines = []
                for line in lines:
                    # Remove HTML tags but preserve links
                    cleaned_line = self.web_utils.clean_text(line)
                    if cleaned_line:
                        cleaned_lines.append(cleaned_line)
                
                # Process lines to extract specific information
                for i, line in enumerate(cleaned_lines):
                    line_lower = line.lower()
                    
                    # Extract qualifications (first line usually)
                    if i == 0 and any(degree in line for degree in ['Ph.D.', 'BSocSc', 'MA', 'MSc', 'PsyD', 'DClinPsy']):
                        profile_data['qualifications'] = line
                    
                    # Extract position (second line usually)
                    elif i == 1 and any(title in line for title in ['Professor', 'Lecturer', 'Assistant', 'Associate']):
                        profile_data['position'] = line
                    
                    # Extract office (contains 'Rm' or 'Room')
                    elif 'rm ' in line_lower or 'room ' in line_lower:
                        profile_data['office'] = line
                    
                    # Extract phone and fax (numeric patterns like "3943 9226")
                    elif re.search(r'\d{4}\s+\d{4}', line):
                        # Extract just the numeric part
                        phone_match = re.search(r'\d{4}\s+\d{4}', line)
                        if phone_match:
                            number = phone_match.group()
                            if 'phone' not in profile_data:
                                profile_data['phone'] = number
                            else:
                                # Second number is likely fax
                                profile_data['fax'] = number
                
                # Extract email from mailto links
                email_links = p_elem.find_all('a', href=lambda x: x and 'mailto:' in x)
                if email_links:
                    # Get the first valid email (sometimes there are empty ones)
                    for email_link in email_links:
                        email = email_link.get('href').replace('mailto:', '').strip()
                        if email and '@' in email:
                            profile_data['email'] = email
                            break
                
                # Extract website from http links  
                web_links = p_elem.find_all('a', href=lambda x: x and x.startswith('http'))
                if web_links:
                    profile_data['website'] = web_links[0].get('href')
        
        return profile_data
