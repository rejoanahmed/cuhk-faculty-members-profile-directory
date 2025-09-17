# CUHK Faculty Directory Scraper

A Python web scraper to collect academic staff information from CUHK Faculty of Social Science departments.

## Features

- Scrapes multiple CUHK department websites
- Extracts faculty names, positions, and email addresses
- Outputs to both CSV and Markdown formats
- Handles both static and JavaScript-rendered pages
- Respectful scraping with delays
- Fake user agents to avoid blocking

## Installation

### Quick Start (Recommended)
```bash
# Initialize the project and install dependencies
uv sync

# Run the scraper
uv run python cuhk_scraper.py
```

### Alternative Methods
```bash
# Method 1: Using uv pip interface
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -r requirements.txt

# Method 2: Install as editable package
uv pip install -e .
```

## Usage

### Basic Usage
```bash
# With uv (recommended)
uv run python cuhk_scraper.py

# Or if you installed as package
cuhk-scraper

# Traditional way (if you activated venv)
python cuhk_scraper.py
```

### Custom Usage
```python
from cuhk_scraper import CUHKScraper

# Basic scraping
scraper = CUHKScraper()
staff_data = scraper.scrape_all_departments()

# For JavaScript-heavy sites
scraper = CUHKScraper(use_selenium=True)
staff_data = scraper.scrape_all_departments()

# Save results
scraper.save_to_csv(staff_data, "my_faculty_list.csv")
scraper.save_to_markdown(staff_data, "my_faculty_list.md")
```

## Departments Covered

Based on the official [CUHK Faculty of Social Science](https://www.cuhk.edu.hk/english/faculties/social-science.html):

- School of Architecture
- Department of Economics
- Department of Geography and Resource Management
- School of Governance and Policy Science
- School of Journalism and Communication
- Department of Psychology
- Department of Social Work
- Department of Sociology

## Output Format

### CSV Output
- Name, Position, Email, Department, Source URL

### Markdown Output
- Organized by department
- Table format with summary statistics

## Configuration

The scraper can be configured for different scenarios:

1. **Static sites**: Use `CUHKScraper(use_selenium=False)` (default)
2. **JavaScript sites**: Use `CUHKScraper(use_selenium=True)`
3. **Custom delays**: Modify `time.sleep()` values in the code

## Ethical Considerations

- Respects robots.txt
- Includes delays between requests
- Uses random user agents
- Only scrapes publicly available information
- For academic/research purposes only

## Troubleshooting

1. **Chrome driver issues**: Make sure Chrome is installed
2. **Blocked requests**: Try enabling Selenium mode
3. **Empty results**: Department websites may have changed structure
4. **Permission errors**: Run with appropriate file permissions

## Extending the Scraper

To add new departments:

1. Add a new method like `scrape_newdept_dept()`
2. Follow the pattern of existing department scrapers
3. Add it to the `scrapers` list in `scrape_all_departments()`

## Legal Notice

This tool is for educational and research purposes. Ensure compliance with:
- Website terms of service
- Data protection regulations
- Institutional policies
- Ethical web scraping practices
