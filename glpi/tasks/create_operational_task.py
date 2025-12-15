'''criação de tarefa operacional no GLPI, vinculada a tarefa tática'''

import requests
import traceback
from helper.read_config import GLPI_API_URL, GLPI_TIMEOUT, GLPI_VERIFY_SSL

module_name = 'create_operational_task.py'


def create_operational_task(glpi_session_headers, task_infos, tatic_task_id):
    try:
        payload = {
            "input": [{
                'name': task_infos['operation_task'],
                'projects_id': task_infos['project_id'],
                'projecttasks_id': tatic_task_id,
                'projectstates_id': 1,  # Estado new
                'projecttasktypes_id': 4,  # Tipo Operacional
                'plan_start_date': task_infos.get('start_plan', None),
                'plan_end_date': task_infos.get('end_plan', None),
                'real_start_date': task_infos.get('real_start', None),
                'real_end_date': task_infos.get('real_end', None),
            }]
        }

        response = requests.post(
            f"{GLPI_API_URL}/ProjectTask",
            headers=glpi_session_headers,
            json=payload,
            verify=GLPI_VERIFY_SSL,
            timeout=GLPI_TIMEOUT
        )

        if response.status_code == 201:
            data = response.json()
            operational_task_id = data[0].get('id')

            print(f'{module_name} - Log - Operational task created with ID: {operational_task_id}')
            return operational_task_id
        else:
            print(f'{module_name} - Error - Failed to create operational task. Status Code: {response.status_code}, Response: {response.text}')
            return None

    except Exception as e:
        print(f'{module_name} - Exception - An error occurred while creating operational task: {str(e)}')
        traceback.print_exc()
        return None