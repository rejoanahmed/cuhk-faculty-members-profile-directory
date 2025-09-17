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
            import re
            
            # Try different HTML structures
            parsed_data = self._parse_contact_content(values_content)
            profile_data.update(parsed_data)

        return profile_data
    
    def _parse_contact_content(self, values_content) -> Dict:
        """Parse contact information from different HTML structures"""
        import re
        parsed_data = {}
        
        # Structure 1: <p> with <br> tags (most common)
        p_elem = values_content.find('p')
        if p_elem:
            parsed_data.update(self._parse_p_structure(p_elem))
        
        # Structure 2: <header> with <div> tags
        header_elem = values_content.find('header')
        if header_elem:
            parsed_data.update(self._parse_header_structure(header_elem))
        
        # Structure 3: <table> with <tr><td> rows
        table_elem = values_content.find('table')
        if table_elem:
            parsed_data.update(self._parse_table_structure(table_elem))
        
        # Extract email and website from any links in the content
        self._extract_links_from_content(values_content, parsed_data)
        
        return parsed_data
    
    def _parse_p_structure(self, p_elem) -> Dict:
        """Parse <p> with <br> structure like Angela, Julian"""
        import re
        data = {}
        
        content_html = str(p_elem)
        lines = re.split(r'<br\s*/?>', content_html)
        
        cleaned_lines = []
        for line in lines:
            cleaned_line = self.web_utils.clean_text(line)
            if cleaned_line:
                cleaned_lines.append(cleaned_line)
        
        for i, line in enumerate(cleaned_lines):
            line_lower = line.lower()
            
            if i == 0 and any(degree in line for degree in ['Ph.D.', 'BSocSc', 'MA', 'MSc', 'PsyD', 'DClinPsy']):
                data['qualifications'] = line
            elif i == 1 and any(title in line for title in ['Professor', 'Lecturer', 'Assistant', 'Associate']):
                data['position'] = line
            elif 'rm ' in line_lower or 'room ' in line_lower:
                data['office'] = line
            elif re.search(r'\d{4}\s+\d{4}', line):
                phone_match = re.search(r'\d{4}\s+\d{4}', line)
                if phone_match:
                    number = phone_match.group()
                    if 'phone' not in data:
                        data['phone'] = number
                    else:
                        data['fax'] = number
        
        return data
    
    def _parse_header_structure(self, header_elem) -> Dict:
        """Parse <header> with <div> structure like Fanny"""
        import re
        data = {}
        
        divs = header_elem.find_all('div')
        for i, div in enumerate(divs):
            text = self.web_utils.clean_text(div.get_text())
            if not text or text == ' ':
                continue
                
            text_lower = text.lower()
            
            if i == 0 and any(degree in text for degree in ['Ph.D.', 'BSocSc', 'MA', 'MSc', 'PsyD', 'DClinPsy']):
                data['qualifications'] = text
            elif any(title in text for title in ['Professor', 'Lecturer', 'Assistant', 'Associate']):
                data['position'] = text
            elif 'rm ' in text_lower or 'room ' in text_lower:
                data['office'] = text
            elif re.search(r'\d{4}\s+\d{4}', text):
                phone_match = re.search(r'\d{4}\s+\d{4}', text)
                if phone_match:
                    number = phone_match.group()
                    if 'phone' not in data:
                        data['phone'] = number
                    else:
                        data['fax'] = number
        
        return data
    
    def _parse_table_structure(self, table_elem) -> Dict:
        """Parse <table> with <tr><td> structure like Chui-De"""
        import re
        data = {}
        
        rows = table_elem.find_all('tr')
        for i, row in enumerate(rows):
            td = row.find('td')
            if td:
                text = self.web_utils.clean_text(td.get_text())
                if not text:
                    continue
                    
                text_lower = text.lower()
                
                if i == 0 and any(degree in text for degree in ['Ph.D.', 'BSocSc', 'MA', 'MSc', 'PsyD', 'DClinPsy']):
                    data['qualifications'] = text
                elif any(title in text for title in ['Professor', 'Lecturer', 'Assistant', 'Associate']):
                    data['position'] = text
                elif 'rm ' in text_lower or 'room ' in text_lower:
                    data['office'] = text
                elif '@cuhk.edu.hk' in text and 'email' not in data:
                    data['email'] = text
                elif re.search(r'\d{4}\s+\d{4}', text):
                    phone_match = re.search(r'\d{4}\s+\d{4}', text)
                    if phone_match:
                        number = phone_match.group()
                        if 'phone' not in data:
                            data['phone'] = number
                        else:
                            data['fax'] = number
        
        return data
    
    def _extract_links_from_content(self, content, data: Dict):
        """Extract email and website links from any structure"""
        # Extract email from mailto links
        email_links = content.find_all('a', href=lambda x: x and 'mailto:' in x)
        if email_links and 'email' not in data:
            for email_link in email_links:
                email = email_link.get('href').replace('mailto:', '').strip()
                if email and '@' in email:
                    data['email'] = email
                    break
        
        # Extract website from http links
        web_links = content.find_all('a', href=lambda x: x and x.startswith('http'))
        if web_links and 'website' not in data:
            data['website'] = web_links[0].get('href')
