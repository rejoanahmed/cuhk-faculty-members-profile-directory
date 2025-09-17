"""
Web scraping utility functions
"""

import re
import time
from typing import Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service


class WebUtils:
    """Utility class for web scraping operations"""

    def __init__(self, use_selenium: bool = False):
        self.use_selenium = use_selenium
        self.session = requests.Session()
        self.ua = UserAgent()
        self.session.headers.update({
            'User-Agent': self.ua.random
        })

        if use_selenium:
            self.setup_selenium()

    def setup_selenium(self):
        """Setup Selenium WebDriver with Chrome"""
        try:
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument(f'--user-agent={self.ua.random}')

            service = Service()
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.use_selenium = True
            print("Selenium WebDriver initialized successfully")

        except Exception as e:
            print(f"Failed to setup Selenium: {e}")
            self.use_selenium = False

    def get_page_content(self, url: str, use_selenium: bool = None) -> Optional[BeautifulSoup]:
        """Get page content using requests or Selenium"""
        if use_selenium or (use_selenium is None and self.use_selenium):
            return self._get_page_selenium(url)
        else:
            return self._get_page_requests(url)

    def _get_page_requests(self, url: str) -> Optional[BeautifulSoup]:
        """Get page content using requests"""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'lxml')
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None

    def _get_page_selenium(self, url: str) -> Optional[BeautifulSoup]:
        """Get page content using Selenium"""
        try:
            if not hasattr(self, 'driver'):
                self.setup_selenium()

            self.driver.get(url)
            time.sleep(2)  # Wait for page to load

            html = self.driver.page_source
            return BeautifulSoup(html, 'lxml')
        except Exception as e:
            print(f"Error fetching {url} with Selenium: {e}")
            return None

    def extract_email(self, text: str) -> Optional[str]:
        """Extract email address from text"""
        if not text:
            return None

        # Common email patterns
        email_patterns = [
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            r'\b[A-Za-z0-9._%+-]+\s*@\s*[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        ]

        for pattern in email_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0].replace(' ', '')

        return None

    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        return ' '.join(text.strip().split())

    def close(self):
        """Close resources"""
        if hasattr(self, 'driver'):
            self.driver.quit()
        self.session.close()
