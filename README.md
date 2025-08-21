🌐 Conference Scraper AI

A Python-based scraper that collects conference details (title, date, location, etc.) from a list of conference URLs.
The scraper reads an Excel file containing conference links and saves the extracted details into a new Excel file.

Project Structure

data_scrapper_cmt/
│
├── Data_Scraper_AI/
│ └── conference_scraper_AI.py Main script
│
├── data_input/
│ └── conference_list1.xlsx Input file (must contain a 'URL' column)
│
├── data_output/
│ └── conference_data.xlsx Output file (generated after running)
│
└── README.md

Requirements

Make sure you have Python 3.10+ installed.

Install dependencies by running:

**pip install pandas requests beautifulsoup4 openpyxl**

Packages Used

pandas → For handling Excel input/output

requests → For fetching web pages

beautifulsoup4 → For parsing HTML and extracting details

openpyxl → Required by pandas to read/write Excel files

Input File Format

The input file should be an Excel file located in data_input/

Example (conference_list1.xlsx):

URL
https://www.icml.cc

https://neurips.cc

https://www.kdd.org

Usage

Clone this repository:
git clone https://github.com/
<your-username>/conference-scraper-ai.git
cd conference-scraper-ai/Data_Scraper_AI

Place your Excel input file inside data_input/ folder.
Ensure the file contains a column named URL.

Run the script:
python conference_scraper_AI.py

Output will be saved automatically in:
data_output/conference_data.xlsx

Example Run

PS C:\Users\91915\Desktop\data_scrapper_cmt> python Data_Scraper_AI/conference_scraper_AI.py
🚀 Starting COMPLETE conference scraper...
📥 Reading input file: .../data_input/conference_list1.xlsx
🔗 [1] Scraping: https://www.icml.cc

✅ Extracted: {'Title': 'ICML 2025', 'Date': 'July 2025', 'Location': 'Vienna'}
✅ Data saved successfully at: .../data_output/conference_data.xlsx
🎉 Scraping completed!

Future Enhancements

Add support for parallel scraping (faster results)

Extract additional metadata (speakers, deadlines, CFP links, etc.)

Export results to CSV/JSON in addition to Excel

Author
Rajendra (AI & Data Science Enthusiast)
Contributions and feedback welcome!
