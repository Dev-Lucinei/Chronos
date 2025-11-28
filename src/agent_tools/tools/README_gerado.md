# tools

## 🎯 Visão Geral

O projeto `tools` é uma biblioteca interna, leve e modular, desenvolvida para reduzir o *boilerplate* de tarefas comuns em projetos Python, como configuração de logging, manipulação segura de arquivos e execução de utilitários via linha de comando (CLI).

Seu principal propósito é fornecer um conjunto consistente de helpers que promovem a reutilização de código e garantem padrões uniformes de tratamento de erros e formatação de saída em todas as aplicações que o utilizam. É o seu canivete suíço para tarefas essenciais do dia a dia.

## 🏗️ Arquitetura

A arquitetura do `tools` é baseada em três princípios fundamentais:

1.  **Modularidade:** Cada funcionalidade reside em um módulo separado (ex: `file_utils`, `log_handler`). Isso permite que os desenvolvedores importem apenas o que é necessário, minimizando o *footprint*.
2.  **Dependências Mínimas:** O projeto prioriza o uso da biblioteca padrão do Python (`os`, `json`, `logging`). Onde dependências externas são estritamente necessárias, elas são claramente isoladas.
3.  **Funções Estáticas e *Stateless*:** A maioria das funções são projetadas para serem puras e sem estado, facilitando testes e garantindo que o comportamento seja previsível em qualquer contexto de execução.

A biblioteca é estruturada como um pacote Python simples, permitindo importação direta de qualquer um dos submódulos.

## 📦 Componentes Principais

### 1. `log_handler` 📝
Este módulo padroniza a configuração de logging. Ele inicializa um logger com cores (via `colorlog` – se disponível) e formatação de timestamp consistente, permitindo que logs de nível diferente (DEBUG, INFO, WARNING) sejam facilmente distinguíveis.

| Função Principal | Descrição |
| :--- | :--- |
| `setup_logger(level)` | Inicializa o logger raiz com o formato padrão. |
| `get_logger(name)` | Retorna uma instância do logger configurado para um módulo específico. |

### 2. `file_utils` 📂
Oferece funções seguras para manipulação de arquivos comuns, especialmente JSON e YAML, gerenciando caminhos absolutos e tratando exceções de I/O de forma limpa.

| Função Principal | Descrição |
| :--- | :--- |
| `read_json(path)` | Lê um arquivo JSON e retorna seu conteúdo, tratando `FileNotFoundError` e `JSONDecodeError`. |
| `ensure_directory(path)` | Garante que o diretório especificado exista, criando-o se necessário. |

### 3. `cli_runner` ⚙️
Um módulo utilitário para envolver funções simples e executá-las de forma limpa via CLI, usando o módulo `argparse` ou `click` (opcionalmente) de forma simplificada. Ideal para scripts de manutenção.

| Função Principal | Descrição |
| :--- | :--- |
| `run_script(main_func)` | Wrapper que lida com exceções de teclado (`Ctrl+C`) e inicializa o logging antes de executar a função `main`. |

## 🚀 Como Começar

Para utilizar as ferramentas, você pode clonar o repositório ou, se o pacote estiver publicado internamente, instalá-lo via `pip`.

### Pré-requisitos

*   Python 3.8+

### Instalação

Se o projeto `tools` estiver configurado como um pacote PyPI (ou repositório interno):

```bash
# Instalação do pacote 'tools'
pip install python-tools

# Se você precisar de funcionalidades avançadas (ex: logging colorido)
pip install python-tools[extended]
```

### Configuração Inicial (Exemplo)

Após a instalação, você pode começar a usar as funcionalidades imediatamente:

```python
# Seu arquivo main.py
from tools.log_handler import get_logger

# 1. Obtendo o logger (com nome do módulo)
logger = get_logger(__name__)

logger.info("Ferramentas carregadas com sucesso!")
```

## 📋 Uso

A seguir, exemplos práticos de como integrar os componentes `tools` em seu projeto.

### Exemplo 1: Configuração de Logging Unificada

O `log_handler` garante que todos os logs tenham o mesmo formato, facilitando a análise.

```python
import time
from tools.log_handler import setup_logger, get_logger

# Configura o logger raiz (idealmente no ponto de entrada do seu aplicativo)
setup_logger(level="INFO")

# Obtém o logger para o módulo atual
logger = get_logger("my_service.processor")

def process_data(data_id):
    logger.debug(f"Processando ID {data_id}...")
    try:
        if data_id % 2 == 0:
            logger.warning(f"ID {data_id} encontrou uma condição de aviso.")
        else:
            logger.info(f"ID {data_id} processado com sucesso.")
    except Exception as e:
        logger.error(f"Erro crítico ao processar {data_id}: {e}")

process_data(101)
process_data(102)
```

**Saída Esperada (com cores):**
```
[2024-01-15 10:30:00 INFO] my_service.processor: ID 101 processado com sucesso.
[2024-01-15 10:30:00 WARNING] my_service.processor: ID 102 encontrou uma condição de aviso.
```

### Exemplo 2: Leitura Segura de Configuração

Use `file_utils` para ler um arquivo de configuração sem precisar escrever blocos `try/except` longos.

```python
from tools.file_utils import read_json
from tools.log_handler import get_logger

logger = get_logger(__name__)

try:
    # Tenta ler settings.json. Se o arquivo não existir ou for inválido,
    # uma exceção limpa será propagada, ou um dicionário vazio pode ser retornado (dependendo da implementação exata).
    config = read_json("config/settings.json")
    logger.info("Configurações lidas com sucesso.")
    print(f"Porta configurada: {config.get('port', 8080)}")

except FileNotFoundError:
    logger.error("Arquivo de configuração não encontrado. Usando padrões.")
except Exception as e:
    logger.critical(f"Falha ao carregar a configuração: {e}")
```

### Exemplo 3: Execução de Script Simples

O `cli_runner` padroniza a execução de scripts de utilidade, tratando a saída e exceções comuns.

```python
# script_util.py
from tools.cli_runner import run_script
from tools.log_handler import get_logger

logger = get_logger(__name__)

def main():
    """Função principal a ser executada via CLI."""
    logger.info("Iniciando tarefa de limpeza de logs...")
    # Lógica do script...
    logger.info("Tarefa concluída.")

if __name__ == "__main__":
    run_script(main)
```

## 🔧 Configuração

A maioria das configurações é controlada por argumentos passados diretamente às funções de inicialização.

### Configuração de Logging

O comportamento do logger pode ser ajustado ao chamar `setup_logger`.

| Parâmetro | Tipo | Padrão | Descrição |
| :--- | :--- | :--- | :--- |
| `level` | `str` | `"INFO"` | Define o nível mínimo de log (DEBUG, INFO, WARNING, ERROR, CRITICAL). |
| `file_path` | `str` | `None` | Se fornecido, logs também serão gravados no caminho especificado. |
| `use_colors` | `bool` | `True` | Habilita a saída colorida no terminal (requer dependência `colorlog`). |

#### Exemplo de Personalização

Para inicializar o logger no modo DEBUG e desativar as cores:

```python
from tools.log_handler import setup_logger

setup_logger(level="DEBUG", use_colors=False)
```

### Variáveis de Ambiente

Embora o `tools` minimize dependências externas, é uma prática recomendada controlar o nível de logging globalmente via variáveis de ambiente, que podem ser lidas no seu ponto de entrada.

| Variável | Uso |
| :--- | :--- |
| `APP_LOG_LEVEL` | Pode ser lida para definir o `level` no `setup_logger`. |
| `CONFIG_DIR` | Usada em conjunto com `file_utils` para definir caminhos base para arquivos de configuração. |
