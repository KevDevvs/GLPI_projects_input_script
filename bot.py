import traceback
from excel_app.get_infos_excel import get_infos_excel
from glpi.projects.create_project import create_project
from glpi.session.glpi_kill_session import glpi_kill_session
from glpi.session.glpi_init_session import glpi_init_session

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
        
        glpi_session = glpi_init_session()
        if glpi_session is None:
            exit()
        
        # for task in excel_infos:
        #     project_id = create_project(glpi_session, excel_infos[task]['project_name'])
        #     if project_id is None:
        #         raise ValueError(f"Failed to create project for task: {task}")



    except Exception as error:
        status = 'Error'
        description = f'An error occurred in Orchestrator Module: [{traceback.format_exc()}] | {error}.'
        print(f'{module_name} - {status} - {description}')

    finally:

        if 'glpi_session' in locals() and glpi_session is not None:
            glpi_kill_session(glpi_session)

        status = "Finish_Process"
        description = 'The process has finished'
        print(f'{module_name} - {status} - {description}')


if __name__ == '__main__':
    main()
