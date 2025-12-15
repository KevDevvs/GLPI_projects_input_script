'''cria as tasks estrategicas direto no projeto'''

import requests

from helper.read_config import GLPI_API_URL, GLPI_TIMEOUT, GLPI_VERIFY_SSL

module_name = 'create_strategy_task.py'


def create_strategy_task(glpi_session_headers, task_infos):
    try:
        print(f'{module_name} - Log - Creating strategy task: "{task_infos["strategy_objective"]}"')

        payload = {
            "input": [{
                'name': task_infos['strategy_objective'],
                'projects_id': task_infos['project_id'],
                'projecttasktypes_id': 2,  # Tipo Estratégica
                'priority': task_infos.get('priority', 3),  # Default priority if not provided
                'projectstates_id': 1,  # Estado ativo
                'auto_percent_done': 1,  # Ativa o percentual automático
            }]
        }

        response = requests.post(
            f'{GLPI_API_URL}/ProjectTask',
            headers=glpi_session_headers,
            json=payload,
            verify=GLPI_VERIFY_SSL,
            timeout=GLPI_TIMEOUT
        )

        if response.status_code == 201:
            data = response.json()
            strategy_task_id = data[0].get('id')

            if strategy_task_id:
                print(f'{module_name} - Log - Strategy task created successfully with ID: {strategy_task_id}')
                return strategy_task_id
            
            else:
                print(f'{module_name} - Error - Could not extract strategy task ID from response')
                return None
        else:
            print(f'{module_name} - Error - Failed to create strategy task. Status: {response.status_code}')
            print(f'{module_name} - Error - Response: {response.text}')
            return None

    except requests.RequestException as e:
        print(f'{module_name} - Error - Network error: {e}')
        return None
    except Exception as e:
        print(f'{module_name} - Error - Unexpected error: {e}')
        return None