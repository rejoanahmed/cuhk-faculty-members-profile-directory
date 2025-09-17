"""
CUHK Faculty Scraper - Main Entry Point
This file provides backward compatibility and imports the new modular scraper
"""

# For backward compatibility
def main():
    """Main entry point"""
    from scrapers.main_scraper import main as scraper_main
    scraper_main()

if __name__ == "__main__":
    main()