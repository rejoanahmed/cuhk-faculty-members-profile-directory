"""
Department of Economics scraper
"""

import time
from typing import Dict, List
from urllib.parse import urljoin
from bs4 import BeautifulSoup

from .base_scraper import BaseDepartmentScraper


class EconomicsScraper(BaseDepartmentScraper):
    """Scraper for Department of Economics"""

    def get_department_name(self) -> str:
        return "Department of Economics"

    def get_base_url(self) -> str:
        return "http://www.econ.cuhk.edu.hk/"

    def scrape_faculty(self) -> List[Dict]:
        """Scrape Department of Economics Faculty"""
        print(f"Scraping {self.department_name}...")
        
        url = "https://www.econ.cuhk.edu.hk/en/about/people/faculty/regular-faculty-members/"
        print(f"  Scraping faculty: {url}")
        
        # Economics page uses infinite scrolling - need Selenium
        if not self.web_utils.use_selenium:
            print("    Economics page uses infinite scrolling - switching to Selenium")
            self.web_utils.setup_selenium()
            use_temp_selenium = True
        else:
            use_temp_selenium = False
        
        try:
            # Get page with Selenium and handle infinite scrolling
            self.web_utils.driver.get(url)
            time.sleep(3)  # Wait for initial load
            
            # Scroll down multiple times to load all faculty
            last_count = 0
            scroll_attempts = 0
            max_scrolls = 10
            
            while scroll_attempts < max_scrolls:
                # Scroll to bottom
                self.web_utils.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)  # Wait for content to load
                
                # Check if new content loaded
                current_html = self.web_utils.driver.page_source
                soup = BeautifulSoup(current_html, 'lxml')
                
                faculty_section = soup.find('section', class_='section faculty__list scroll-list')
                if faculty_section:
                    current_count = len(faculty_section.find_all('a', class_='faculty__item'))
                    print(f"    After scroll {scroll_attempts + 1}: {current_count} faculty items")
                    
                    if current_count == last_count:
                        # No new content loaded, we're done
                        break
                    last_count = current_count
                
                scroll_attempts += 1
            
            # Final parse with all content loaded
            html = self.web_utils.driver.page_source
            soup = BeautifulSoup(html, 'lxml')
            
        except Exception as e:
            print(f"    Error with Selenium scrolling: {e}")
            # Fallback to regular request
            soup = self.web_utils.get_page_content(url, use_selenium=False)
            use_temp_selenium = False
        
        try:
            if not soup:
                return []

            faculty_list = []

            # Find the faculty list section
            faculty_section = soup.find('section', class_='section faculty__list scroll-list')
            if not faculty_section:
                print("    No faculty section found")
                return []

            # Find all faculty items
            faculty_items = faculty_section.find_all('a', class_='faculty__item')
            print(f"    Found {len(faculty_items)} faculty items")

            for i, item in enumerate(faculty_items):
                try:
                    # Extract profile URL
                    profile_url = item.get('href')
                    if not profile_url:
                        continue

                    # Extract basic info from listing page
                    faculty_content = item.find('div', class_='faculty__content')
                    if not faculty_content:
                        continue

                    # Extract name
                    name_elem = faculty_content.find('div', class_='faculty__name')
                    name = self.web_utils.clean_text(name_elem.get_text()) if name_elem else ""

                    # Extract position
                    title_elem = faculty_content.find('div', class_='faculty__title')
                    position = self.web_utils.clean_text(title_elem.get_text()) if title_elem else ""

                    # Extract phone and email from listing
                    phone = ""
                    email = ""
                    info_section = faculty_content.find('div', class_='info')
                    if info_section:
                        info_rows = info_section.find_all('div', class_='info__row')
                        for row in info_rows:
                            icon = row.find('img', class_='info__icon')
                            text_elem = row.find(['span', 'div'], class_='info__text')

                            if icon and text_elem:
                                icon_src = icon.get('src', '')
                                text = text_elem.get_text().strip()

                                if 'phone.svg' in icon_src:
                                    phone = text
                                elif 'email.svg' in icon_src:
                                    email = text

                    # Get detailed info from individual profile page
                    profile_details = self.scrape_individual_profile(profile_url)

                    # Combine data, prefer profile page data if available
                    faculty_member = {
                        'name': profile_details.get('name') or name,
                        'position': profile_details.get('position') or position,
                        'email': profile_details.get('email') or email,
                        'phone': profile_details.get('phone') or phone,
                        'office': profile_details.get('office', ''),
                        'website': profile_details.get('website', ''),
                        'education': profile_details.get('education', ''),
                        'research_interests': profile_details.get('research_interests', ''),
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
                    print(f"    Error processing faculty item {i}: {e}")
                    continue
            
            return faculty_list
            
        finally:
            # Clean up temporary Selenium if we created it
            if use_temp_selenium and hasattr(self.web_utils, 'driver'):
                self.web_utils.driver.quit()
                delattr(self.web_utils, 'driver')

    def scrape_individual_profile(self, profile_url: str) -> Dict:
        """Scrape individual Economics faculty profile page with detailed parsing"""
        soup = self.web_utils.get_page_content(profile_url)
        if not soup:
            return {}

        profile_data = {}

        # Find the profile top section
        profile_top = soup.find('div', class_='profile__top')
        if not profile_top:
            return {}

        # Extract name and position from profile content
        profile_content = profile_top.find('div', class_='profile__content')
        if profile_content:
            # Extract name
            name_elem = profile_content.find('div', class_='profile__name')
            if name_elem:
                profile_data['name'] = self.web_utils.clean_text(name_elem.get_text())

            # Extract position
            title_elem = profile_content.find('div', class_='profile__title')
            if title_elem:
                profile_data['position'] = self.web_utils.clean_text(title_elem.get_text())

            # Extract contact information
            info_section = profile_content.find('div', class_='info')
            if info_section:
                info_rows = info_section.find_all('div', class_='info__row')
                for row in info_rows:
                    icon = row.find('img', class_='info__icon')
                    text_elem = row.find(['span', 'a'], class_='info__text')

                    if icon and text_elem:
                        icon_src = icon.get('src', '')
                        text = text_elem.get_text().strip()

                        if 'phone.svg' in icon_src:
                            profile_data['phone'] = text
                        elif 'email.svg' in icon_src:
                            profile_data['email'] = text
                        elif 'globe.svg' in icon_src:
                            profile_data['website'] = text
                        elif 'marker.svg' in icon_src:
                            profile_data['office'] = text

        # Extract education information
        education_section = soup.find('div', class_='profile__section')
        if education_section:
            section_title = education_section.find('div', class_='profile__section__title')
            if section_title and 'Education' in section_title.get_text():
                education_list = education_section.find('ul', class_='list')
                if education_list:
                    education_items = [li.get_text().strip() for li in education_list.find_all('li')]
                    profile_data['education'] = '; '.join(education_items)

        # Extract research interests
        sections = soup.find_all('div', class_='profile__section')
        for section in sections:
            section_title = section.find('div', class_='profile__section__title')
            if section_title and 'Research Interest' in section_title.get_text():
                research_list = section.find('ul', class_='list')
                if research_list:
                    research_items = [li.get_text().strip() for li in research_list.find_all('li')]
                    profile_data['research_interests'] = '; '.join(research_items)
                break

        return profile_data
