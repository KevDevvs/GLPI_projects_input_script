import requests
from helper.read_config import GLPI_API_URL, GLPI_VERIFY_SSL, GLPI_TIMEOUT

module_name = 'search_project_by_name.py'


def search_project_by_name(glpi_session_headers, project_name):
    try:
        print(f'{module_name} - Log - Searching for project: "{project_name}"')

        # Lista projetos e filtra localmente (mais confiável que busca direta da API)
        search_params = {
            'range': '0-200',  # Aumentado para 200 projetos
            'forcedisplay[0]': '2',  # ID
            'forcedisplay[1]': '1'   # Name
        }

        # Headers sem compressão para evitar erros JSON
        search_headers = glpi_session_headers.copy()
        search_headers['Accept-Encoding'] = 'identity'

        response = requests.get(
            f'{GLPI_API_URL}/search/Project',
            headers=search_headers,
            params=search_params,
            verify=GLPI_VERIFY_SSL,
            timeout=GLPI_TIMEOUT
        )

        if response.status_code in [200, 206]:
            data = response.json()
            projects = data.get('data', [])
            total_projects = data.get('totalcount', 0)
            
            print(f'{module_name} - Log - Loaded {len(projects)} of {total_projects} projects')
            
            # Busca exata (prioridade máxima)
            for project in projects:
                project_name_field = project.get("1")
                if project_name_field == project_name:
                    project_id = project.get("2")

                    print(f'{module_name} - Log - Found exact match: ID={project_id}')
                    return project_id
            

            print(f'{module_name} - Log - Project not found: "{project_name}"')
            return None
            
        else:
            print(f'{module_name} - Error - API request failed: {response.status_code}')
            return None

    except requests.RequestException as e:
        print(f'{module_name} - Error - Network error: {e}')
        return None
    except Exception as e:
        print(f'{module_name} - Error - Unexpected error: {e}')
        return None
    