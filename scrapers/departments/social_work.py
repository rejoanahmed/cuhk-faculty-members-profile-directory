"""
Department of Social Work scraper
"""

from typing import Dict, List

from .base_scraper import BaseDepartmentScraper


class SocialWorkScraper(BaseDepartmentScraper):
    """Scraper for Department of Social Work"""

    def get_department_name(self) -> str:
        return "Department of Social Work"

    def get_base_url(self) -> str:
        return "http://www.cuhk.edu.hk/swk/"

    def scrape_faculty(self) -> List[Dict]:
        """Scrape Department of Social Work Faculty"""
        print(f"Scraping {self.department_name}...")
        
        url = "https://web.swk.cuhk.edu.hk/en-gb/people/full-time-teaching-staff"
        print(f"  Scraping faculty: {url}")
        
        soup = self.web_utils.get_page_content(url)
        if not soup:
            return []
        
        faculty_list = []
        
        # Find the content category container
        content_category = soup.find('div', class_='content-category')
        if not content_category:
            print("    No content-category found")
            return []
        
        # Find all listing cards
        listing_cards = content_category.find_all('div', class_='listing-card')
        print(f"    Found {len(listing_cards)} faculty members")
        
        for i, card in enumerate(listing_cards):
            try:
                # Extract card info
                card_info = card.find('div', class_='card-info')
                if not card_info:
                    continue
                
                # Extract name
                name_elem = card_info.find('span', class_='name')
                name = ""
                if name_elem:
                    name = self.web_utils.clean_text(name_elem.get_text())
                
                # Extract position (usually in <p> tag)
                position_elem = card_info.find('p')
                position = ""
                if position_elem:
                    position = self.web_utils.clean_text(position_elem.get_text())
                
                # Extract qualifications (education)
                education_elem = card_info.find('span', class_='education')
                qualifications = ""
                if education_elem:
                    qualifications = self.web_utils.clean_text(education_elem.get_text())
                
                # Extract phone number
                tel_elem = card_info.find('span', class_='tel')
                phone = ""
                if tel_elem:
                    phone = self.web_utils.clean_text(tel_elem.get_text())
                
                # Extract email from joomla-hidden-mail or direct email links
                email = ""
                
                # First try direct email links
                email_links = card_info.find_all('a', href=lambda x: x and 'mailto:' in x)
                if email_links:
                    for email_link in email_links:
                        email_href = email_link.get('href', '').replace('mailto:', '').strip()
                        if email_href and '@' in email_href:
                            email = email_href
                            break
                
                # If no direct email found, try joomla-hidden-mail
                if not email:
                    joomla_mails = card_info.find_all('joomla-hidden-mail')
                    for joomla_mail in joomla_mails:
                        text_attr = joomla_mail.get('text', '')
                        if text_attr:
                            try:
                                import base64
                                decoded_email = base64.b64decode(text_attr).decode('utf-8')
                                if '@' in decoded_email:
                                    email = decoded_email
                                    break
                            except Exception:
                                continue
                
                # Extract profile URL for reference
                profile_url = ""
                card_more = card.find('a', class_='card-more')
                if card_more:
                    href = card_more.get('href', '')
                    if href:
                        if href.startswith('/'):
                            profile_url = f"https://web.swk.cuhk.edu.hk{href}"
                        else:
                            profile_url = href
                
                if name:  # Only add if we have a name
                    faculty_member = {
                        'name': name,
                        'position': position,
                        'email': email,
                        'phone': phone,
                        'office': '',  # Not available in the card layout
                        'website': '',  # Not available in the card layout
                        'qualifications': qualifications,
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
