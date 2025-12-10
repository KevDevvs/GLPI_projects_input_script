'''modulo que procura tarefas pelo nome'''

import requests
import json
import time
from helper.read_config import GLPI_API_URL, GLPI_VERIFY_SSL, GLPI_TIMEOUT

module_name = 'search_tasks.py'


def search_tasks_fallback(glpi_session_headers, task_name, project_id):
    """
    Função fallback que busca todas as tarefas e filtra localmente.
    Usado quando a busca por projeto não funciona.
    """
    try:
        print(f'{module_name} - Log - Using fallback method: searching all tasks and filtering locally')
        
        # Busca todas as tarefas sem filtro
        search_params = {
            'range': '0-2000',
            'forcedisplay[0]': '1',   # Nome da tarefa
            'forcedisplay[1]': '2',   # Campo 2
            'forcedisplay[2]': '13',  # Campo 13 (projeto)
        }

        # Headers sem compressão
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
            all_tasks = data.get('data', [])
            
            print(f'{module_name} - Fallback - Found {len(all_tasks)} total tasks in system')
            
            if not all_tasks:
                print(f'{module_name} - Fallback - No tasks in search endpoint (search API may be broken)')
                return None
            
            # Procura a tarefa pelo nome exato na resposta do search
            matching_tasks = []
            for task in all_tasks:
                task_name_field = task.get("1", "").strip()
                
                if task_name_field == task_name.strip():
                    matching_tasks.append(task)
                    print(f'{module_name} - Fallback - Found task "{task_name_field}" by name in search results')
                    print(f'{module_name} - Fallback - Task structure: {json.dumps(task, ensure_ascii=False)}')
                    
                    # Tenta extrair ID confiável da estrutura do search
                    task_id = None
                    for key, value in task.items():
                        if key != "1" and key != "13" and value and str(value).isdigit():
                            task_id = str(value)
                            print(f'{module_name} - Fallback - Extracted ID from field {key}: {task_id}')
                            return task_id
            
            if matching_tasks:
                print(f'{module_name} - Fallback - Found {len(matching_tasks)} matching tasks in search but could not extract reliable ID')
            else:
                print(f'{module_name} - Fallback - No matching tasks found in search results')
            
            print(f'{module_name} - Fallback - Task not found in general search')
            return None
        else:
            print(f'{module_name} - Fallback - API request failed: {response.status_code}')
            return None

    except Exception as e:
        print(f'{module_name} - Fallback - Error: {e}')
        return None


def search_by_recent_ids(glpi_session_headers, task_name, project_id):
    """
    Busca tarefas verificando IDs em estratégia otimizada.
    Suporta projetos grandes (800+ tarefas) com busca inteligente.
    """
    try:
        print(f'{module_name} - RecentIDs - Searching task IDs for "{task_name}" (optimized for large projects)')
        
        search_headers = glpi_session_headers.copy()
        search_headers['Accept-Encoding'] = 'identity'
        
        found_tasks = []
        total_checked = 0
        
        # Estratégia 1: Busca nos IDs mais recentes primeiro (mais provável)
        recent_ranges = [
            (1500, 1200),  # IDs muito recentes
            (1200, 900),   # IDs recentes  
            (900, 600),    # IDs médios
            (600, 300),    # IDs mais antigos
            (300, 1),      # IDs muito antigos
        ]
        
        print(f'{module_name} - RecentIDs - Using optimized search strategy for large projects')
        
        for range_start, range_end in recent_ranges:
            print(f'{module_name} - RecentIDs - Checking range {range_start} to {range_end}...')
            
            # Para cada range, verifica alguns IDs para ver se há tarefas
            sample_ids = list(range(range_start, range_end, -20))[:10]  # Amostra de 10 IDs
            range_has_tasks = False
            
            for sample_id in sample_ids:
                try:
                    response = requests.get(
                        f'{GLPI_API_URL}/ProjectTask/{sample_id}',
                        headers=search_headers,
                        verify=GLPI_VERIFY_SSL,
                        timeout=GLPI_TIMEOUT
                    )
                    
                    if response.status_code == 200:
                        range_has_tasks = True
                        break
                        
                except Exception:
                    continue
            
            # Se encontrou tarefas neste range, busca completamente
            if range_has_tasks:
                print(f'{module_name} - RecentIDs - Found tasks in range {range_start}-{range_end}, searching thoroughly...')
                
                for task_id in range(range_start, range_end - 1, -1):
                    try:
                        total_checked += 1
                        
                        # Progress indicator a cada 100 IDs
                        if total_checked % 100 == 0:
                            print(f'{module_name} - RecentIDs - Progress: checked {total_checked} IDs, found {len(found_tasks)} project tasks')
                        
                        response = requests.get(
                            f'{GLPI_API_URL}/ProjectTask/{task_id}',
                            headers=search_headers,
                            verify=GLPI_VERIFY_SSL,
                            timeout=GLPI_TIMEOUT
                        )
                        
                        if response.status_code == 200:
                            task_data = response.json()
                            task_name_field = task_data.get('name', '').strip()
                            task_project_id = str(task_data.get('projects_id', ''))
                            
                            # Verifica se é do projeto correto
                            if task_project_id == str(project_id):
                                found_tasks.append(task_data)
                                
                                # Verifica se é a tarefa que procuramos
                                if task_name_field == task_name.strip():
                                    print(f'{module_name} - RecentIDs - ✅ MATCH FOUND!')
                                    print(f'{module_name} - RecentIDs - Task ID: {task_id}')
                                    print(f'{module_name} - RecentIDs - Task Name: "{task_name_field}"')
                                    print(f'{module_name} - RecentIDs - Project ID: {task_project_id}')
                                    print(f'{module_name} - RecentIDs - Total checked: {total_checked} IDs')
                                    
                                    return str(task_id)
                        
                        elif response.status_code == 404:
                            # ID não existe, continua
                            continue
                        elif response.status_code == 403:
                            # Sem permissão, continua
                            continue
                            
                    except Exception:
                        # Erro de rede/timeout, continua
                        continue
                
                # Se encontrou tarefas do projeto neste range mas não a específica,
                # e já tem algumas tarefas, pode parar (otimização)
                if found_tasks and len(found_tasks) >= 10:
                    print(f'{module_name} - RecentIDs - Found {len(found_tasks)} project tasks, stopping search here')
                    break
            else:
                print(f'{module_name} - RecentIDs - No tasks found in range {range_start}-{range_end}, skipping...')
        
        # Se não encontrou a tarefa específica, mostra as que encontrou do projeto
        if found_tasks:
            print(f'{module_name} - RecentIDs - Found {len(found_tasks)} tasks in project {project_id}, but not the specific task "{task_name}"')
            print(f'{module_name} - RecentIDs - Available tasks in project {project_id}:')
            for i, task in enumerate(found_tasks[:10], 1):
                print(f'{module_name} - RecentIDs - {i}. ID: {task.get("id")} | "{task.get("name")}"')
            if len(found_tasks) > 10:
                print(f'{module_name} - RecentIDs - ... and {len(found_tasks) - 10} more tasks')
        else:
            print(f'{module_name} - RecentIDs - No tasks found in project {project_id} after checking {total_checked} IDs')
        
        print(f'{module_name} - RecentIDs - Search completed. Total IDs checked: {total_checked}')
        return None
            
    except Exception as e:
        print(f'{module_name} - RecentIDs - Error: {e}')
        return None


def search_tasks_direct(glpi_session_headers, task_name, project_id):
    """
    Método híbrido: tenta listagem completa primeiro, depois busca por IDs recentes.
    """
    try:
        print(f'{module_name} - Direct - Trying full listing first')
        
        search_headers = glpi_session_headers.copy()
        search_headers['Accept-Encoding'] = 'identity'
        
        # Tenta listagem completa primeiro
        response = requests.get(
            f'{GLPI_API_URL}/ProjectTask',
            headers=search_headers,
            verify=GLPI_VERIFY_SSL,
            timeout=GLPI_TIMEOUT
        )
        
        if response.status_code == 200:
            all_tasks = response.json()
            print(f'{module_name} - Direct - Full listing returned {len(all_tasks)} tasks')
            
            # Se conseguiu listar muitas tarefas, usa o método tradicional
            if len(all_tasks) > 10:
                project_tasks = [task for task in all_tasks if str(task.get("projects_id", "")) == str(project_id)]
                
                for task in project_tasks:
                    task_name_field = task.get("name", "").strip()
                    if task_name_field == task_name.strip():
                        task_id = task.get("id", "")
                        print(f'{module_name} - Direct - Found via full listing: ID {task_id}')
                        return str(task_id)
        
        # Se listagem completa falhou ou retornou poucos resultados, usa busca por IDs recentes
        print(f'{module_name} - Direct - Full listing limited, trying recent ID search')
        return search_by_recent_ids(glpi_session_headers, task_name, project_id)
            
    except Exception as e:
        print(f'{module_name} - Direct - Error in full listing, trying recent ID search: {e}')
        return search_by_recent_ids(glpi_session_headers, task_name, project_id)


def search_tasks(glpi_session_headers, task_name, project_id, retry_count=0):
    """Busca tarefas com método direto como primário devido a problemas na API de busca"""
    try:
        print(f'{module_name} - Log - Searching for task: "{task_name}" in project: {project_id} (attempt {retry_count + 1})')
        
        # MÉTODO PRIMÁRIO: Endpoint direto (funciona sempre)
        print(f'{module_name} - Log - Trying direct endpoint method first (most reliable)')
        result = search_tasks_direct(glpi_session_headers, task_name, project_id)
        
        if result:
            print(f'{module_name} - Log - SUCCESS: Found task via direct method with ID: {result}')
            return result
        
        print(f'{module_name} - Log - Direct method did not find task, trying search endpoint as fallback')
        
        # Pequeno delay para permitir sincronização da API
        if retry_count > 0:
            delay = min(retry_count * 2, 5)  # Delay progressivo até 5 segundos
            print(f'{module_name} - Log - Waiting {delay} seconds before retry...')
            time.sleep(delay)

        # Primeira tentativa: busca com filtro por projeto (método original)
        search_params = {
            'range': '0-2000',  # Aumentado para 2000 tarefas
            'forcedisplay[0]': '1',   # Nome da tarefa
            'forcedisplay[1]': '2',   # ID da tarefa (pode ser diferente do esperado)
            'forcedisplay[2]': '13',  # ID do Projeto
            'forcedisplay[3]': '5',   # Possível campo de ID alternativo
            'criteria[0][field]': '13',  # Filtro por Projeto
            'criteria[0][searchtype]': 'equals',
            'criteria[0][value]': project_id,
            'sort': '1',              # Ordena por nome
            'order': 'ASC'           # Ordem ascendente
        }

        # Headers sem compressão para evitar erros JSON
        search_headers = glpi_session_headers.copy()
        search_headers['Accept-Encoding'] = 'identity'

        print(f'{module_name} - Debug - Request URL: {GLPI_API_URL}/search/ProjectTask')
        print(f'{module_name} - Debug - Search params: {json.dumps(search_params, indent=2)}')

        response = requests.get(
            f'{GLPI_API_URL}/search/ProjectTask',
            headers=search_headers,
            params=search_params,
            verify=GLPI_VERIFY_SSL,
            timeout=GLPI_TIMEOUT
        )

        print(f'{module_name} - Debug - Response status: {response.status_code}')
        print(f'{module_name} - Debug - Response headers: {dict(response.headers)}')

        if response.status_code in [200, 206]:
            try:
                data = response.json()
            except json.JSONDecodeError as e:
                print(f'{module_name} - Error - Invalid JSON response: {e}')
                print(f'{module_name} - Error - Raw response: {response.text[:500]}...')
                return None

            tasks = data.get('data', [])
            total_tasks = data.get('totalcount', 0)
            
            print(f'{module_name} - Log - Loaded {len(tasks)} of {total_tasks} tasks from project {project_id}')

            # Se não encontrou tarefas, tenta busca geral e filtra localmente
            if not tasks:
                print(f'{module_name} - Warning - No tasks found with project filter. Trying general search...')
                return search_tasks_fallback(glpi_session_headers, task_name, project_id)

            # Debug: mostra as primeiras tarefas encontradas
            if tasks:
                print(f'{module_name} - Debug - First few tasks:')
                for i, task in enumerate(tasks[:3]):
                    print(f'{module_name} - Debug - Task {i+1}: {json.dumps(task, ensure_ascii=False)}')

            # Busca exata (prioridade máxima)
            for task_index, task in enumerate(tasks):
                task_name_field = task.get("1")  # Nome da tarefa
                
                print(f'{module_name} - Debug - Comparing "{task_name_field}" with "{task_name}"')
                
                if task_name_field and task_name_field.strip() == task_name.strip():
                    # Múltiplas tentativas para extrair o ID correto da tarefa
                    possible_ids = []
                    
                    # Tenta várias fontes de ID
                    if task.get("id"):
                        possible_ids.append(('direct_id', task.get("id")))
                    if task.get("ID"):
                        possible_ids.append(('ID_uppercase', task.get("ID")))
                    if task.get("2"):
                        possible_ids.append(('field_2', task.get("2")))
                    if task.get("5"):
                        possible_ids.append(('field_5', task.get("5")))
                    
                    # Examina metadados da resposta para encontrar o ID real
                    # Muitas APIs GLPI usam uma estrutura específica
                    for key, value in task.items():
                        if str(key).isdigit() and key not in ['1', '13']:  # Exclui nome e projeto
                            possible_ids.append((f'field_{key}', value))
                    
                    print(f'{module_name} - Debug - Possible IDs found: {possible_ids}')
                    
                    # Escolhe o ID mais provável
                    task_id = None
                    if possible_ids:
                        # Prioriza 'id' direto, depois campo '2', depois outros
                        for source, value in possible_ids:
                            if source == 'direct_id' and value:
                                task_id = str(value)
                                break
                        
                        if not task_id:
                            for source, value in possible_ids:
                                if source == 'field_2' and value and str(value) != str(project_id):
                                    task_id = str(value)
                                    break
                        
                        if not task_id and possible_ids:
                            # Pega o primeiro ID válido disponível
                            for source, value in possible_ids:
                                if value and str(value) != str(project_id):
                                    task_id = str(value)
                                    break
                    
                    if task_id:
                        print(f'{module_name} - Log - Found exact match')
                        print(f'{module_name} - Log - Task: "{task_name_field}"')
                        print(f'{module_name} - Log - Project ID: {task.get("13")}')
                        print(f'{module_name} - Log - Task ID: {task_id}')
                        print(f'{module_name} - Log - Full task data: {json.dumps(task, ensure_ascii=False)}')
                        return task_id
                    else:
                        print(f'{module_name} - Warning - Found task "{task_name_field}" but could not extract valid ID')
                        print(f'{module_name} - Warning - Task structure: {json.dumps(task, ensure_ascii=False)}')
            
            # Se não encontrou correspondência exata, lista as tarefas disponíveis para debug
            print(f'{module_name} - Warning - Task "{task_name}" not found. Available tasks in project {project_id}:')
            for i, task in enumerate(tasks[:10]):  # Mostra apenas as primeiras 10
                available_name = task.get("1", "No name")
                print(f'{module_name} - Warning - {i+1}. "{available_name}"')
            
            if len(tasks) > 10:
                print(f'{module_name} - Warning - ... and {len(tasks) - 10} more tasks')
            
            # Se chegou aqui, não encontrou a tarefa
            # Nota: Há um problema conhecido com a API do GLPI onde tarefas criadas
            # recentemente podem não aparecer imediatamente nas buscas
            print(f'{module_name} - Warning - Task "{task_name}" not found in project {project_id}')
            print(f'{module_name} - Info - This may be due to API cache/sync issues. Task will be created.')
            
            return None
            
        else:
            print(f'{module_name} - Error - API request failed: {response.status_code}')
            print(f'{module_name} - Error - Response text: {response.text}')
            
            # Retry em caso de erro de servidor
            if response.status_code >= 500 and retry_count < 2:
                print(f'{module_name} - Warning - Server error, retrying... (attempt {retry_count + 1}/3)')
                return search_tasks(glpi_session_headers, task_name, project_id, retry_count + 1)
            
            return None

    except requests.RequestException as e:
        print(f'{module_name} - Error - Network error: {e}')
        
        # Retry em caso de erro de rede
        if retry_count < 2:
            print(f'{module_name} - Warning - Network error, retrying... (attempt {retry_count + 1}/3)')
            return search_tasks(glpi_session_headers, task_name, project_id, retry_count + 1)
        
        return None
    except Exception as e:
        print(f'{module_name} - Error - Unexpected error: {e}')
        import traceback
        print(f'{module_name} - Error - Traceback: {traceback.format_exc()}')
        return None