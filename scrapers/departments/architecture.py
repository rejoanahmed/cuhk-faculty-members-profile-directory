"""
School of Architecture scraper
"""

import re
import time
from typing import Dict, List
from urllib.parse import urljoin

from .base_scraper import BaseDepartmentScraper


class ArchitectureScraper(BaseDepartmentScraper):
    """Scraper for School of Architecture"""

    def get_department_name(self) -> str:
        return "School of Architecture"

    def get_base_url(self) -> str:
        return "https://www.arch.cuhk.edu.hk"

    def scrape_faculty(self) -> List[Dict]:
        """Scrape School of Architecture Faculty"""
        print(f"Scraping {self.department_name}...")

        url = "https://www.arch.cuhk.edu.hk/en/people/faculty-members"
        print(f"  Scraping faculty: {url}")

        # Faculty page requires Selenium due to JavaScript loading
        if not self.web_utils.use_selenium:
            print("    Faculty page requires JavaScript - switching to Selenium")
            self.web_utils.setup_selenium()
            use_temp_selenium = True
        else:
            use_temp_selenium = False

        try:
            # Get page with Selenium
            soup = self.web_utils.get_page_content(url, use_selenium=True)
            if not soup:
                return []

            faculty_list = []

            # Look for faculty grid
            grid_container = soup.find('div', class_='block-grid')
            if not grid_container:
                print("    No faculty grid found")
                return []

            # Find individual faculty cards within articles
            faculty_articles = grid_container.find_all('article')
            print(f"    Found {len(faculty_articles)} faculty articles")

            for i, article in enumerate(faculty_articles):
                try:
                    # Extract profile link
                    link_elem = article.find('a', href=True)
                    if not link_elem:
                        continue

                    profile_url = urljoin(url, link_elem.get('href'))

                    # Extract basic info from card
                    title_container = article.find('div', class_='preview-title-container')
                    name = ""
                    position = ""

                    if title_container:
                        # Find name (usually in a div with text-2xl font-semibold)
                        name_elem = title_container.find('div', class_=lambda x: x and 'text-2xl' in x and 'font-semibold' in x)
                        if name_elem:
                            name = self.web_utils.clean_text(name_elem.get_text())

                        # Find position (usually the next div after name)
                        position_divs = title_container.find_all('div', class_=lambda x: x and 'border-b' in x)
                        for div in position_divs:
                            text = div.get_text().strip()
                            if text and text != name and any(word in text.lower() for word in ['professor', 'lecturer', 'director', 'consultant']):
                                position = self.web_utils.clean_text(text)
                                break

                    # Get detailed info from individual profile page
                    profile_details = self.scrape_individual_profile(profile_url)

                    # Combine data, prefer individual profile data if available
                    faculty_member = {
                        'name': profile_details.get('name') or name,
                        'position': profile_details.get('position') or position,
                        'email': profile_details.get('email', ''),
                        'phone': profile_details.get('phone', ''),
                        'office': profile_details.get('office', ''),
                        'qualifications': profile_details.get('qualifications', ''),
                        'department': self.department_name,
                        'source_url': profile_url,
                        'type': 'faculty'
                    }

                    faculty_list.append(faculty_member)
                    print(f"    Found: {faculty_member['name']} - {faculty_member['position']}")

                    # Be respectful with delays but not too slow for 58 faculty
                    if i % 10 == 0:  # Pause every 10 profiles
                        time.sleep(1)

                except Exception as e:
                    print(f"    Error processing faculty article {i}: {e}")
                    continue

            return faculty_list

        finally:
            # Clean up temporary Selenium if we created it
            if use_temp_selenium and hasattr(self.web_utils, 'driver'):
                self.web_utils.driver.quit()
                delattr(self.web_utils, 'driver')

    def scrape_individual_profile(self, profile_url: str) -> Dict:
        """Scrape individual Architecture faculty profile page with detailed parsing"""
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

        # Look for the detailed info section in split-view-right
        split_view_right = soup.find('div', class_='split-view-right')
        if split_view_right:
            # Find the text block with contact information
            text_blocks = split_view_right.find_all('div', class_='markdown')

            for text_block in text_blocks:
                content = text_block.get_text().strip()
                lines = [line.strip() for line in content.split('\n') if line.strip()]

                for i, line in enumerate(lines):
                    # Extract position (usually first line)
                    if i == 0 and any(word in line.lower() for word in ['professor', 'lecturer', 'director', 'consultant']):
                        profile_data['position'] = line

                    # Extract qualifications (lines with degree info)
                    elif any(qual in line for qual in ['Ph.D', 'MSc', 'BArch', 'MA', 'BA', 'BSc']):
                        if 'qualifications' not in profile_data:
                            profile_data['qualifications'] = line
                        else:
                            profile_data['qualifications'] += ', ' + line

                    # Extract office/room info
                    elif 'Rm.' in line or 'Room' in line or 'Building' in line:
                        profile_data['office'] = line

                    # Extract phone number
                    elif re.search(r'\d{4}\s+\d{4}|\d{8}', line):
                        profile_data['phone'] = line

                    # Extract email
                    elif '@' in line:
                        email = self.web_utils.extract_email(line)
                        if email:
                            profile_data['email'] = email

        # Fallback: extract email from mailto links if not found
        if 'email' not in profile_data:
            email_links = soup.find_all('a', href=lambda x: x and 'mailto:' in x)
            if email_links:
                email = email_links[0].get('href').replace('mailto:', '').strip()
                profile_data['email'] = email

        return profile_data
