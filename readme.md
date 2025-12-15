# GLPI Projects Input Script

## Descrição

Este projeto automatiza a criação de projetos e tarefas no sistema GLPI através da leitura de dados de planilhas Excel. O script processa informações hierárquicas de projetos, criando automaticamente a estrutura completa de tarefas estratégicas, táticas e operacionais.

## Funcionalidades

- **Leitura de dados Excel**: Extrai informações de projetos e tarefas de planilhas Excel
- **Criação automática de projetos**: Cria projetos no GLPI se não existirem
- **Estrutura hierárquica de tarefas**:
  - Tarefas estratégicas (vinculadas ao projeto)
  - Tarefas táticas (vinculadas às tarefas estratégicas)  
  - Tarefas operacionais (vinculadas às tarefas táticas)
- **Validação de duplicatas**: Evita criação de tarefas/projetos duplicados
- **Gerenciamento de sessão GLPI**: Inicia e encerra sessões automaticamente

## Estrutura do Projeto

```
project/
├── bot.py                          # Script principal
├── requirements.txt               # Dependências Python
├── excel_app/                    # Módulo de leitura Excel
│   ├── get_infos_excel.py        # Extração de dados da planilha
├── glpi/                         # Módulos GLPI
│   ├── projects/                 # Gerenciamento de projetos
│   │   ├── create_project.py     # Criação de projetos
│   │   └── search_project_by_name.py # Busca de projetos
│   ├── session/                  # Gerenciamento de sessão
│   │   ├── glpi_init_session.py  # Inicialização de sessão
│   │   └── glpi_kill_session.py  # Encerramento de sessão
│   └── tasks/                    # Gerenciamento de tarefas
│       ├── create_operational_task.py  # Criação de tarefas operacionais
│       ├── create_strategy_task.py     # Criação de tarefas estratégicas
│       ├── create_tatic_task.py        # Criação de tarefas táticas
│       ├── create_tasks_flow.py        # Fluxo de criação de tarefas
│       └── search_tasks.py             # Busca de tarefas (⚠️ NÃO IMPLEMENTADO)
└── helper/                       # Utilitários
    └── read_config.py           # Leitura de configurações
```

## Pré-requisitos

- Python 3.x
- Acesso ao sistema GLPI com API habilitada
- Arquivo Excel com estrutura de dados específica
- Arquivo `.env` com configurações

## Instalação

1. Clone o repositório:
```bash
git clone https://github.com/KevDevvs/GLPI_projects_input_script.git
cd project
```

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Configure o arquivo `.env` com as seguintes variáveis:
```env
OUTPUT_PATH=caminho/para/planilha
EXCEL_FILE_NAME=nome_da_planilha.xlsx
SHEET_NAME=nome_da_aba
GLPI_API_URL=https://seu-glpi.com/apirest.php
GLPI_USER_TOKEN=seu_token_usuario
GLPI_APP_TOKEN=seu_token_aplicacao
GLPI_VERIFY_SSL=True
GLPI_TIMEOUT=30
GLPI_CONTENT_TYPE=application/json
```

## Uso

Execute o script principal:
```bash
python bot.py
```

O script irá:
1. Ler os dados da planilha Excel configurada
2. Conectar-se ao GLPI
3. Processar cada linha da planilha
4. Criar projetos e tarefas conforme necessário
5. Encerrar a sessão GLPI

## Estrutura da Planilha Excel

A planilha deve conter as seguintes colunas (a partir da linha 2):
- Nome do Projeto
- Objetivo Estratégico
- Nome da Tarefa Tática
- Tarefa Operacional
- Responsável da Tarefa
- Macro Área
- Sub Área
- Administrador da Tarefa
- Início Planejado
- Fim Planejado
- Início Real
- Fim Real
- Custo
- Por que (Tática)
- Como (Tática)  
- Onde (Tática)

## ⚠️ Observações Importantes

- **Módulo `search_tasks.py` não está implementado**: Atualmente, a funcionalidade de busca de tarefas existentes está comentada no código. Isso significa que o sistema sempre criará novas tarefas, mesmo que já existam tarefas com o mesmo nome.
- O script processa as linhas sequencialmente, otimizando a criação ao reutilizar projetos e tarefas de linhas anteriores quando possuem o mesmo nome.
- Certifique-se de que as credenciais GLPI estejam corretas e que a API esteja habilitada.

## Dependências

- `requests`: Para comunicação com a API GLPI
- `python-dotenv`: Para gerenciamento de variáveis de ambiente
- `openpyxl`: Para leitura de arquivos Excel

## Contribuição

Este projeto está em desenvolvimento ativo. Contribuições são bem-vindas, especialmente para:
- Implementação completa do módulo `search_tasks.py`
- Melhorias na validação de dados
- Tratamento de erros mais robusto
- Testes automatizados