import traceback
from excel_app.get_infos_excel import get_infos_excel
from glpi.projects.create_project import create_project
from glpi.session.glpi_kill_session import glpi_kill_session
from glpi.session.glpi_init_session import glpi_init_session
from glpi.tasks.create_tasks_flow import create_tasks_flow

module_name = 'main.py'
description = ''
status = ''

def main():
    global module_name, status, description

    try:
        status = 'Start_Process'
        description = "The process has started."
        print(f'\n{module_name} - {status} - {description}')


        excel_infos = get_infos_excel()
        if excel_infos is None:
            exit()
        
        glpi_session_headers = glpi_init_session()
        if glpi_session_headers is None:
            exit()
        
        last_project=""
        project_id=""
        last_strategy_objective=""
        strategy_objective_id=""
        last_tatic_task_name=""
        tatic_task_id=""
        for task in excel_infos:
           
            # create or get project
            if task['project_name']==last_project:
                status = 'Log'
                description = f'Project already processed in previous row: {task["project_name"]}'
                print(f'{module_name} - {status} - {description}')
                
                task['project_id'] = project_id
            else:
                project_id = create_project(glpi_session_headers, task['project_name'])
                if project_id is None:
                    exit()

                task['project_id'] = project_id
                last_project=task['project_name']

            # validade strategy objective and tatic task
            strategy_task_validation=False
            tatic_task_validation=False
            if task['strategy_objective']==last_strategy_objective:
                status = 'Log'
                description = f'Strategy objective already processed in previous row: {task["strategy_objective"]}'
                print(f'{module_name} - {status} - {description}')
                
                task['strategy_objective_id'] = strategy_objective_id
                strategy_task_validation=True
            if task['tatic_task_name']==last_tatic_task_name:
                status = 'Log'
                description = f'Tatic task already processed in previous row: {task["tatic_task_name"]}'
                print(f'{module_name} - {status} - {description}')
                
                task['tatic_task_id'] = tatic_task_id
                tatic_task_validation=True
   

            strategy_objective_id, tatic_task_id = create_tasks_flow(glpi_session_headers, 
                                                                task, 
                                                                strategy_task_validation, 
                                                                tatic_task_validation)
            if strategy_objective_id is None or tatic_task_id is None:
                exit()

            task['strategy_objective_id'] = strategy_objective_id
            last_strategy_objective=task['strategy_objective']
            tatic_task_id = tatic_task_id
            last_tatic_task_name = task['tatic_task_name']




    except Exception as error:
        status = 'Error'
        description = f'An error occurred in Orchestrator Module: [{traceback.format_exc()}] | {error}.'
        print(f'{module_name} - {status} - {description}')

    finally:

        if 'glpi_session_headers' in locals() and glpi_session_headers is not None:
            glpi_kill_session(glpi_session_headers)

        status = "Finish_Process"
        description = 'The process has finished'
        print(f'{module_name} - {status} - {description}')


if __name__ == '__main__':
    main()
