import os
from dotenv import load_dotenv

load_dotenv(override=True)

OUTPUT_PATH = os.getenv('OUTPUT_PATH')
EXCEL_FILE_NAME = os.getenv('EXCEL_FILE_NAME')
SHEET_NAME = os.getenv('SHEET_NAME')

EXCEL_FILE_PATH = os.path.join(OUTPUT_PATH, EXCEL_FILE_NAME)

GLPI_API_URL = os.getenv('GLPI_API_URL')
GLPI_USER_TOKEN = os.getenv('GLPI_USER_TOKEN')
GLPI_APP_TOKEN = os.getenv('GLPI_APP_TOKEN')
GLPI_VERIFY_SSL = bool(os.getenv('GLPI_VERIFY_SSL'))
GLPI_TIMEOUT = int(os.getenv('GLPI_TIMEOUT'))
GLPI_CONTENT_TYPE = os.getenv('GLPI_CONTENT_TYPE')

GLPI_HEADERS = {
    'Content-Type': GLPI_CONTENT_TYPE,
    'App-Token': GLPI_APP_TOKEN,
    'Authorization': f'user_token {GLPI_USER_TOKEN}',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate, br',
    'DNT': '1',
    'Connection': 'keep-alive',   
}