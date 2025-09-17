"""
Department-specific scrapers
"""

from .architecture import ArchitectureScraper
from .economics import EconomicsScraper
from .geography import GeographyScraper
from .governance import GovernanceScraper
from .journalism import JournalismScraper
from .psychology import PsychologyScraper
from .social_work import SocialWorkScraper
# from .sociology import SociologyScraper

__all__ = ['ArchitectureScraper', 'EconomicsScraper', 'GeographyScraper', 'GovernanceScraper', 'JournalismScraper', 'PsychologyScraper', 'SocialWorkScraper']
