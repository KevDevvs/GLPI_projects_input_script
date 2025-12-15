import requests
from glpi.projects.search_project_by_name import search_project_by_name
from helper.read_config import GLPI_API_URL, GLPI_TIMEOUT, GLPI_VERIFY_SSL, GLPI_

module_name = 'create_project.py'


def create_project(glpi_session_headers, project_name):

    try:
        # Busca projeto existente
        project_id = search_project_by_name(glpi_session_headers, project_name)        
        if project_id is not None:
            print(f'{module_name} - Log - Project already exists with ID: {project_id}')
            return project_id
        
        # Cria novo projeto se não existir
        print(f'{module_name} - Log - Creating project with name: "{project_name}"')

        payload = {
            "input": [{
                'name': project_name,
                'entities_id': 0,  # Entidade raiz
                'is_recursive': 0,
                'projectstates_id': 1,  # Estado ativo
                'comment': f'Project created automatically via API',
                'priority': 3,  # Default priority
                'auto_percent_done': 1,  # Ativa o percentual automático
                'project_id': GLPI_PROJECT_GERAL_ID
            }]
        }

        response = requests.post(
            f'{GLPI_API_URL}/Project',
            headers=glpi_session_headers,
            json=payload,
            verify=GLPI_VERIFY_SSL,
            timeout=GLPI_TIMEOUT
        )

        if response.status_code == 201:
            data = response.json()
            project_id = data[0].get('id')

            if project_id:
                print(f'{module_name} - Log - Project created successfully with ID: {project_id}')
                return project_id
            
            else:
                print(f'{module_name} - Error - Could not extract project ID from response')
                return None
        else:
            print(f'{module_name} - Error - Failed to create project. Status: {response.status_code}')
            print(f'{module_name} - Error - Response: {response.text}')
            return None

    except requests.RequestException as e:
        print(f'{module_name} - Error - Network error: {e}')
        return None
    except Exception as e:
        print(f'{module_name} - Error - Unexpected error: {e}')
        return None