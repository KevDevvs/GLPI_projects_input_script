from helper.read_config import GLPI_HEADERS, GLPI_API_URL, GLPI_VERIFY_SSL, GLPI_TIMEOUT
import requests


module_name = 'glpi_init_session.py'

def glpi_init_session():
    try:
        Status = "Log"
        Description = "Initializing GLPI session."
        print(f'{module_name} - {Status} - {Description}')

        response = requests.get(
            f'{GLPI_API_URL}/initSession',
            headers=GLPI_HEADERS,
            verify=GLPI_VERIFY_SSL,
            timeout=GLPI_TIMEOUT
            )
        
        if response.status_code == 200:
            data = response.json()
            session_token = data.get('session_token')
            if session_token:
                Status = "Log"
                Description = "GLPI session initialized successfully."
                print(f'{module_name} - {Status} - {Description}')

                headers = GLPI_HEADERS.copy()
                headers['Session-Token'] = session_token

                return headers
            else:
                raise ValueError("Session token not found in GLPI response.")
            
        else:
            raise ConnectionError(f"Failed to initialize GLPI session. Status Code: {response.status_code}, Response: {response.text}")
    
    except Exception as error:
        Status = "Error"
        Description = f"An error occurred while initializing GLPI session: {error}"
        print(f'{module_name} - {Status} - {Description}')
        return None