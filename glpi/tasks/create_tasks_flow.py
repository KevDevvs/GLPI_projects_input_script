''''vai ter que seguir as regras abaixo:
se a tarefa estrategica nao tiver sido criada ainda, criar a tarefa estrategica diretamente no projeto
se a tarefa tatica nao tiver sido criada ainda, criar a tarefa tática vinculada a tarefa estrategica
e por fim criar a tarefa operacional vinculada a tarefa tática'''

from glpi.tasks.create_operational_task import create_operational_task
from glpi.tasks.create_strategy_task import create_strategy_task
from glpi.tasks.create_tatic_task import create_tatic_task
from glpi.tasks.search_tasks import search_tasks
import traceback

module_name = 'create_tasks_flow.py'


def create_tasks_flow(glpi_session_headers, task_infos, strategy_task_validation, tatic_task_validation):
    try:
        strategy_objective_id = None
        tatic_task_id = None

        # Create strategy objective task if not validated
        if not strategy_task_validation:

            # search_strategy_task_id = search_tasks(glpi_session_headers, 
            #                                        task_infos['strategy_objective'], task_infos['project_id'])
            # if search_strategy_task_id is not None:
            #     strategy_objective_id = search_strategy_task_id
            #     task_infos['strategy_objective_id'] = strategy_objective_id
                
            #     print(f'{module_name} - Log - Strategy objective task already exists with ID: {strategy_objective_id}')
            # else:

            strategy_objective_id = create_strategy_task(glpi_session_headers, task_infos)
            if strategy_objective_id is None:
                raise Exception('Failed to create strategy objective task')
            task_infos['strategy_objective_id'] = strategy_objective_id

        else:
            strategy_objective_id = task_infos['strategy_objective_id']

        # Create tatic task if not validated
        if not tatic_task_validation:
                
            # search_tatic_task_id = search_tasks(glpi_session_headers, 
            #                                    task_infos['tatic_task_name'], task_infos['project_id'])
            # if search_tatic_task_id is not None:
            #     tatic_task_id = search_tatic_task_id
            #     task_infos['tatic_task_id'] = tatic_task_id
                
            #     print(f'{module_name} - Log - Tatic task already exists with ID: {tatic_task_id}')
            # else:

            tatic_task_id = create_tatic_task(glpi_session_headers, task_infos, strategy_objective_id)
            if tatic_task_id is None:
                raise Exception('Failed to create tatic task')
            task_infos['tatic_task_id'] = tatic_task_id
        else:
            tatic_task_id = task_infos['tatic_task_id']

        if strategy_objective_id is None or tatic_task_id is None:
            print(f'{module_name} - Error - One or more task IDs are None')

        # Create operational task
        create_operational_task(glpi_session_headers, task_infos, tatic_task_id)      

        return strategy_objective_id, tatic_task_id
    except Exception as e:
        print(f'{module_name} - Error - Unexpected error: {e} \n{traceback.format_exc()}')
        return strategy_objective_id, tatic_task_id