import os
import pandas as pd
import logging
from file_processing import analyze_excel_columns, filter_events
from event_registration import register_for_event

def process_files_in_folder(folder_path, user_details, selectors_db, prompt):
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.endswith('.xlsx') or file.endswith('.xls'):  # Check for Excel files
                file_path = os.path.join(root, file)
                print(f"Processing file: {file_path}")
                
                # Analyze Excel file and extract event data
                column_mapping = analyze_excel_columns(file_path)
                if not column_mapping:
                    continue
                
                # Load the data from Excel
                df = pd.read_excel(file_path)
                
                # Assuming the columns are mapped correctly in the column_mapping
                event_data = []
                for index, row in df.iterrows():
                    event = {
                        'name': row[column_mapping.get('event_name', 'event_name')],
                        'location': row[column_mapping.get('location', 'location')],
                        'url': row[column_mapping.get('url', 'url')],
                        'date': row[column_mapping.get('date', 'date')]
                    }
                    event_data.append(event)
                
                # Filter events based on user prompt
                filtered_events = filter_events(prompt, event_data)
                
                # Register for each filtered event
                for event in filtered_events:
                    register_for_event(event['url'], user_details, selectors_db)
