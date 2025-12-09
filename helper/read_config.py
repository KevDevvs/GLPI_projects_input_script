import os
from dotenv import load_dotenv

load_dotenv(override=True)

OUTPUT_PATH = os.getenv('OUTPUT_PATH')
EXCEL_FILE_NAME = os.getenv('EXCEL_FILE_NAME')
SHEET_NAME = os.getenv('SHEET_NAME')

EXCEL_FILE_PATH = os.path.join(OUTPUT_PATH, EXCEL_FILE_NAME)