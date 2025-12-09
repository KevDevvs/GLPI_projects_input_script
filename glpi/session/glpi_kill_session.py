import requests

from helper.read_config import GLPI_API_URL, GLPI_TIMEOUT, GLPI_VERIFY_SSL

module_name = 'glpi_kill_session.py'

def glpi_kill_session(glpi_session):
    try:
        Status = "Log"
        Description = "Killing GLPI session."
        print(f'{module_name} - {Status} - {Description}')

        response = requests.get(
            f'{GLPI_API_URL}/killSession',
            headers=glpi_session,
            verify=GLPI_VERIFY_SSL,
            timeout=GLPI_TIMEOUT
            )
        
        if response.status_code == 200:
            Status = "Log"
            Description = "GLPI session killed successfully."
            print(f'{module_name} - {Status} - {Description}')
        
        else:
            raise ConnectionError(f"Failed to kill GLPI session. Status Code: {response.status_code}, Response: {response.text}")
        
    except Exception as error:
        Status = "Error"
        Description = f"An error occurred while killing GLPI session: {error}"
        print(f'{module_name} - {Status} - {Description}')