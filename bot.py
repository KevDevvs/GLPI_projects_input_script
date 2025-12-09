import traceback

module_name = 'main.py'
description = ''
status = ''

def main():
    global module_name, status, description

    try:
        status = 'Start_Process'
        description = "The process has started."
        print(description)







    except Exception as error:
        status = 'Error'
        description = f'An error occurred in Orchestrator Module: [{traceback.format_exc()}] | {error}.'
        print(description)

    finally:
        status = "Finish_Process"
        description = 'The process has finished'
        print(description)


if __name__ == '__main__':
    main()
