from helper.read_config import EXCEL_FILE_PATH, SHEET_NAME
from openpyxl import load_workbook

module_name = 'Get_Infos_Excel.py'

def get_infos_excel():
    try:
        workbook = load_workbook(EXCEL_FILE_PATH, data_only=True)
        sheet = workbook[SHEET_NAME]

        infos = []
        project_name = ''
        strategy_objective = ''
        tatic_task_name = ''
        tatic_task_how = ''
        tatic_task_where = ''
        tatic_task_why = ''

        for row in sheet.iter_rows(min_row=2, values_only=True):
            project_name_temp, strategy_objective_temp, tatic_task_name_temp, operation_task, task_owner, macro_area, sub_area, task_administrator, start_plan, end_plan, real_start, real_end, cost, tatic_task_why_temp, tatic_task_how_temp, tatic_task_where_temp = row

            if project_name_temp is not None:
                project_name = project_name_temp
            
            if strategy_objective_temp is not None:
                strategy_objective = strategy_objective_temp

            if tatic_task_name_temp is not None:
                tatic_task_name = tatic_task_name_temp
                if tatic_task_why_temp is not None:
                    tatic_task_why = tatic_task_why_temp
                if tatic_task_how_temp is not None:
                    tatic_task_how = tatic_task_how_temp
                if tatic_task_where_temp is not None:
                    tatic_task_where = tatic_task_where_temp

            if operation_task is not None:

                info = {
                    'Project Name': project_name,
                    'Strategy Objective': strategy_objective,
                    'Tatic Task Name': tatic_task_name,
                    'Operation Task': operation_task,
                    'Task Owner': task_owner,
                    'Macro Area': macro_area,
                    'Sub Area': sub_area,
                    'Task Administrator': task_administrator,
                    'Start Plan': str(start_plan),
                    'End Plan': str(end_plan),
                    'Real Start': str(real_start),
                    'Real End': str(real_end),
                    'Cost': cost,
                    'Tatic Task Why': tatic_task_why,
                    'Tatic Task How': tatic_task_how,
                    'Tatic Task Where': tatic_task_where
                }

                infos.append(info)

                print(f'Info added: {info}')

        status = 'Log'
        description = 'Excel information retrieved successfully.'
        print(f'{module_name} - {status} - {description}')

        return infos

    except Exception as error:
        status = 'Error'
        description = f'An error occurred in {module_name}: {error}.'
        print(f'{module_name} - {status} - {description}')
