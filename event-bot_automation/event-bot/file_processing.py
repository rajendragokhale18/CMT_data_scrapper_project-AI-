import os
import pandas as pd
import logging

def analyze_excel_columns(file_path):
    try:
        # Read the Excel file into a pandas DataFrame
        df = pd.read_excel(file_path)

        # Define the expected column names (adjust according to your needs)
        column_types = {
            'event_name': ['name', 'event'],
            'location': ['location', 'place', 'venue'],
            'url': ['url', 'link'],
            'date': ['date', 'time', 'event_date']
        }

        # Identify columns dynamically based on keywords
        column_mapping = {}
        for col in df.columns:
            for key, keywords in column_types.items():
                if any(keyword.lower() in col.lower() for keyword in keywords):
                    column_mapping[key] = col
                    break

        return column_mapping
    except Exception as e:
        logging.error(f"Error analyzing Excel columns in {file_path}: {e}")
        return None

def filter_events(user_prompt, event_data):
    # You can use AI or regex here. For simplicity, regex can be used initially.
    location_filter = re.compile(user_prompt, re.IGNORECASE)
    
    # Filter events that match the user input
    filtered_events = [event for event in event_data if location_filter.search(event['location'])]
    
    return filtered_events
