import traceback
from excel_app.get_infos_excel import get_infos_excel

module_name = 'main.py'
description = ''
status = ''

def main():
    global module_name, status, description

    try:
        status = 'Start_Process'
        description = "The process has started."
        print(f'{module_name} - {status} - {description}')


        excel_infos = get_infos_excel()
        if excel_infos is None:
            raise ValueError("No information retrieved from Excel.")




    except Exception as error:
        status = 'Error'
        description = f'An error occurred in Orchestrator Module: [{traceback.format_exc()}] | {error}.'
        print(f'{module_name} - {status} - {description}')


    finally:
        status = "Finish_Process"
        description = 'The process has finished'
        print(f'{module_name} - {status} - {description}')


if __name__ == '__main__':
    main()
