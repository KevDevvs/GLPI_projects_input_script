'''modulo para criar tarefa tática vinculada a tarefa estratégica'''

import requests
from helper.read_config import GLPI_API_URL, GLPI_TIMEOUT, GLPI_VERIFY_SSL

module_name = 'create_tatic_task.py'


def create_tatic_task(glpi_session_headers, task_infos, strategy_objective_id):
    try:
        print(f'{module_name} - Log - Creating tatic task with name: "{task_infos["tatic_task_name"]}"')

        comment = f'Por que:\n{task_infos["tatic_task_why"]}\n\nComo:\n{task_infos["tatic_task_how"]}\n\nOnde:\n{task_infos["tatic_task_where"]}'

        payload = {
            "input": [{
                'name': task_infos['tatic_task_name'],
                'projects_id': task_infos['project_id'],
                'projecttasks_id': strategy_objective_id,
                'entities_id': 0,  # Entidade raiz
                'projectstates_id': 1,  # Estado new
                'comment': comment,
                'projecttasktypes_id': 3,  # Tipo Tatica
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
            tatic_task_id = data[0].get('id')

            if tatic_task_id:
                print(f'{module_name} - Log - Tatic task created successfully with ID: {tatic_task_id}')
                return tatic_task_id
            
            else:
                print(f'{module_name} - Error - Could not extract tatic task ID from response')
                return None
        else:
            print(f'{module_name} - Error - Failed to create tatic task. Status: {response.status_code}')
            print(f'{module_name} - Error - Response: {response.text}')
            return None

    except requests.RequestException as e:
        print(f'{module_name} - Error - Network error: {e}')
        return None
    except Exception as e:
        print(f'{module_name} - Error - Unexpected error: {e}')
        return None