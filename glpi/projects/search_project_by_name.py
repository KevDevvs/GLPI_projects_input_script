

module_name = 'search_project_by_name.py'

def search_project_by_name(project_name):
    try:
        
        Status = 'Log'
        description = f'Searching for project with name: {project_name}'
        print(f'{module_name} - {Status} - {description}')
        # Simulate search logic
        project = {'name': project_name, 'id': 123}  # Dummy project data
        return project
    
    except Exception as e:
        print(f'Error searching for project: {e}')
        return None
