'''modulo que procura tarefas pelo nome'''

import requests
from helper.read_config import GLPI_API_URL, GLPI_VERIFY_SSL, GLPI_TIMEOUT

module_name = 'search_tasks.py'


def search_tasks(glpi_session_headers, task_name, project_id):
    try:
        print(f'{module_name} - Log - Searching for task: "{task_name}"')

        # Lista tarefas e filtra localmente (mais confiável que busca direta da API)
        search_params = {
            'range': '0-2000',  # Aumentado para 2000 tarefas
            'forcedisplay[0]': '1',  # Nome da tarefa
            'forcedisplay[1]': '2',   # id da tarefa
            'forcedisplay[2]': '13',   # id do Projeto
            'criteria[0][field]': '13',  # Filtro por Projeto
            'criteria[0][searchtype]': 'equals',
            'criteria[0][value]': project_id
        }

        # Headers sem compressão para evitar erros JSON
        search_headers = glpi_session_headers.copy()
        search_headers['Accept-Encoding'] = 'identity'

        response = requests.get(
            f'{GLPI_API_URL}/search/ProjectTask',
            headers=search_headers,
            params=search_params,
            verify=GLPI_VERIFY_SSL,
            timeout=GLPI_TIMEOUT
        )

        if response.status_code in [200, 206]:
            data = response.json()
            tasks = data.get('data', [])
            total_tasks = data.get('totalcount', 0)
            
            print(f'{module_name} - Log - Loaded {len(tasks)} of {total_tasks} tasks')
            
            # Busca exata (prioridade máxima)
            for task in tasks:
                task_name_field = task.get("1")  # Nome da tarefa
                if task_name_field == task_name:
                    # O ID real da tarefa está na estrutura interna
                    # Vamos tentar diferentes campos onde o ID pode estar
                    task_id = (task.get("id") or 
                              task.get("ID") or 
                              task.get("2") or
                              str(tasks.index(task) + 1))  # Fallback: índice
                    
                    print(f'{module_name} - Log - Found exact match')
                    print(f'{module_name} - Log - Task: {task_name_field}')
                    print(f'{module_name} - Log - Project: {task.get("2")}')
                    print(f'{module_name} - Log - Task ID: {task_id}')

                    return task_id
            

            print(f'{module_name} - Log - Task not found: "{task_name}"')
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