"""
Data processing and output utility functions
"""

import csv
import os
from typing import Dict, List
import pandas as pd


class DataUtils:
    """Utility class for data processing and output operations"""

    @staticmethod
    def save_to_csv(data: List[Dict], filename: str, department_name: str = None) -> None:
        """Save scraped data to CSV file"""
        if not data:
            print("No data to save")
            return

        # Create department-specific directory if specified
        if department_name:
            dept_dir = f"output/departments/{department_name.lower().replace(' ', '_').replace('-', '_')}"
            os.makedirs(dept_dir, exist_ok=True)
            filename = os.path.join(dept_dir, os.path.basename(filename))

        # Get all unique keys from all dictionaries
        all_keys = set()
        for item in data:
            all_keys.update(item.keys())

        # Define the order of columns
        column_order = ['name', 'position', 'email', 'phone', 'office', 'website', 'education', 'research_interests', 'qualifications', 'department', 'type', 'source_url']
        ordered_keys = [key for key in column_order if key in all_keys]
        remaining_keys = [key for key in all_keys if key not in ordered_keys]
        fieldnames = ordered_keys + sorted(remaining_keys)

        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)

        print(f"Data saved to {filename}")

    @staticmethod
    def save_to_markdown(data: List[Dict], filename: str, department_name: str = None) -> None:
        """Save scraped data to Markdown file"""
        if not data:
            print("No data to save")
            return

        # Create department-specific directory if specified
        if department_name:
            dept_dir = f"output/departments/{department_name.lower().replace(' ', '_').replace('-', '_')}"
            os.makedirs(dept_dir, exist_ok=True)
            filename = os.path.join(dept_dir, os.path.basename(filename))

        # Convert to DataFrame for easier markdown generation
        df = pd.DataFrame(data)

        # Reorder columns if they exist
        column_order = ['name', 'position', 'email', 'phone', 'office', 'website', 'education', 'research_interests', 'qualifications', 'department', 'type']
        existing_columns = [col for col in column_order if col in df.columns]
        other_columns = [col for col in df.columns if col not in existing_columns and col != 'source_url']
        final_columns = existing_columns + other_columns

        # Select and reorder columns
        df_display = df[final_columns]

        # Fill NaN values with empty strings
        df_display = df_display.fillna('')

        # Generate markdown
        if department_name:
            markdown_content = f"# {department_name} Faculty Directory\n\n"
        else:
            markdown_content = f"# CUHK Social Science Faculty Directory\n\n"

        markdown_content += f"Total entries: {len(data)}\n\n"

        # Group by department
        departments = df_display['department'].unique() if 'department' in df_display.columns else ['Unknown']

        for dept in sorted(departments):
            if 'department' in df_display.columns:
                dept_data = df_display[df_display['department'] == dept]
            else:
                dept_data = df_display

            if not department_name:  # Only show department headers for combined reports
                markdown_content += f"## {dept}\n\n"

            markdown_content += f"**{len(dept_data)} members**\n\n"

            # Create table
            markdown_content += dept_data.to_markdown(index=False)
            markdown_content += "\n\n"

            if not department_name:
                markdown_content += "---\n\n"

        # Add timestamp for markdown files
        from datetime import datetime
        timestamp = datetime.now().strftime("%B %d, %Y")
        markdown_content += f"\n\n*Last Updated: {timestamp}*\n"
        markdown_content += "*Compiled for academic and research purposes*\n"

        with open(filename, 'w', encoding='utf-8') as f:
            f.write(markdown_content)

        print(f"Markdown report saved to {filename}")

    @staticmethod
    def merge_faculty_data(data_lists: List[List[Dict]]) -> List[Dict]:
        """Merge multiple lists of faculty data"""
        merged = []
        for data_list in data_lists:
            merged.extend(data_list)
        return merged

    @staticmethod
    def validate_faculty_data(data: List[Dict]) -> Dict[str, int]:
        """Validate and report on faculty data quality"""
        if not data:
            return {"total": 0, "with_email": 0, "with_phone": 0, "with_office": 0}

        stats = {
            "total": len(data),
            "with_email": sum(1 for item in data if item.get('email')),
            "with_phone": sum(1 for item in data if item.get('phone')),
            "with_office": sum(1 for item in data if item.get('office')),
            "with_qualifications": sum(1 for item in data if item.get('qualifications'))
        }

        return stats

    @staticmethod
    def print_stats(data: List[Dict]) -> None:
        """Print data statistics"""
        stats = DataUtils.validate_faculty_data(data)

        print(f"\n📊 Data Statistics:")
        print(f"   Total entries: {stats['total']}")
        print(f"   With email: {stats['with_email']} ({stats['with_email']/stats['total']*100:.1f}%)")
        print(f"   With phone: {stats['with_phone']} ({stats['with_phone']/stats['total']*100:.1f}%)")
        print(f"   With office: {stats['with_office']} ({stats['with_office']/stats['total']*100:.1f}%)")
        print(f"   With qualifications: {stats['with_qualifications']} ({stats['with_qualifications']/stats['total']*100:.1f}%)")
