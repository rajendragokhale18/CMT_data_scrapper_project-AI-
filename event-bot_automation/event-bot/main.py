from process_files import process_files_in_folder

# User details (can be customized)
user_details = {
    'name': 'John Doe',
    'email': 'johndoe@example.com'
}

# Event registration selectors (for different event websites)
selectors_db = {
    'name_selector': '#name_input',
    'email_selector': '#email_input',
    'submit_selector': '#submit_button'
}

# Folder containing the event files
folder_path = 'path_to_your_event_files_folder'

# Example prompt from user
prompt = "AI events in India"

# Start processing the files and registering for filtered events
process_files_in_folder(folder_path, user_details, selectors_db, prompt)
