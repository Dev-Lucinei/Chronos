"""
task_decomposition_tool.py: Ferramenta para Decomposição de Tarefas.

Esta ferramenta decompõe um documento de design em tarefas executáveis e sequenciais.
"""

import logging
from typing import List, Dict, Any
from textwrap import dedent

from ..api.gemini_api import call_gemini

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def decompose_into_tasks(design_document: str) -> str:
    """
    Decompõe um documento de design estruturado em um plano de implementação com tarefas sequenciais.

    Args:
        design_document (str): Documento de design em formato Markdown (gerado por propose_design).

    Returns:
        str: Um documento Markdown (`tasks.md`) com a lista de tarefas, suas dependências e estimativas.
    """
    logging.info("Iniciando a decomposição do design em tarefas.")
    
    if not design_document or not design_document.strip():
        raise ValueError("O documento de design não pode ser vazio.")

    prompt = dedent(f"""
        Você é um Gerente de Projeto Técnico especializado em decomposição de tarefas de desenvolvimento.
        
        Analise o documento de design fornecido e crie um plano de implementação detalhado.
        
        **Estrutura do Plano de Implementação:**
        
        # Plano de Implementação
        
        ## Visão Geral
        [Resumo do que será implementado]
        
        ## Estratégia de Implementação
        [Abordagem geral e ordem de implementação]
        
        ## Tarefas de Implementação
        
        ### Fase 1: Preparação e Estrutura Base
        - [ ] 1.1 Configurar estrutura do projeto
          - Criar diretórios necessários
          - Configurar arquivos de configuração
          - _Estimativa: 2-4 horas_
          - _Dependências: Nenhuma_
        
        - [ ] 1.2 Implementar modelos de dados
          - Definir classes/estruturas principais
          - Implementar validações básicas
          - _Estimativa: 4-6 horas_
          - _Dependências: 1.1_
        
        ### Fase 2: Componentes Principais
        [Continue com mais fases...]
        
        ## Critérios de Aceitação
        [Como validar se cada tarefa foi concluída]
        
        ## Riscos e Mitigações
        [Possíveis problemas e como resolvê-los]
        
        **INSTRUÇÕES IMPORTANTES:**
        - Cada tarefa deve ser específica e acionável
        - Incluir estimativas realistas de tempo
        - Especificar dependências entre tarefas
        - Organizar em fases lógicas
        - Priorizar funcionalidades core primeiro
        - Incluir tarefas de teste quando apropriado
        - Usar formato de checkbox para tarefas (- [ ])
        - Adicionar detalhes técnicos relevantes
        
        **Documento de Design:**
        ---
        {design_document}
        ---
    """)

    try:
        tasks_document = call_gemini(prompt)
        logging.info("Plano de implementação gerado com sucesso.")
        return tasks_document
    except Exception as e:
        logging.error(f"Erro ao gerar plano de implementação: {e}")
        raise RuntimeError(f"Erro ao decompor design em tarefas: {e}") from e

def extract_task_metadata(tasks_document: str) -> List[Dict[str, Any]]:
    """
    Extrai metadados das tarefas do documento de implementação.
    
    Args:
        tasks_document: Documento de tarefas em Markdown.
        
    Returns:
        Lista de dicionários com metadados das tarefas.
    """
    logging.info("Extraindo metadados das tarefas.")
    
    tasks = []
    lines = tasks_document.split('\n')
    current_task = None
    
    for line in lines:
        line = line.strip()
        
        # Detectar tarefas (linhas que começam com - [ ])
        if line.startswith('- [ ]'):
            if current_task:
                tasks.append(current_task)
            
            # Extrair título da tarefa
            task_title = line[5:].strip()  # Remove "- [ ] "
            current_task = {
                'title': task_title,
                'completed': False,
                'description': '',
                'estimation': '',
                'dependencies': [],
                'phase': ''
            }
        
        # Detectar tarefas concluídas
        elif line.startswith('- [x]') or line.startswith('- [X]'):
            if current_task:
                tasks.append(current_task)
            
            task_title = line[5:].strip()
            current_task = {
                'title': task_title,
                'completed': True,
                'description': '',
                'estimation': '',
                'dependencies': [],
                'phase': ''
            }
        
        # Extrair estimativas
        elif '_Estimativa:' in line and current_task:
            estimation = line.split('_Estimativa:')[1].split('_')[0].strip()
            current_task['estimation'] = estimation
        
        # Extrair dependências
        elif '_Dependências:' in line and current_task:
            deps_text = line.split('_Dependências:')[1].split('_')[0].strip()
            if deps_text.lower() != 'nenhuma':
                current_task['dependencies'] = [dep.strip() for dep in deps_text.split(',')]
        
        # Extrair fases
        elif line.startswith('### Fase') and 'Fase' in line:
            phase_name = line.replace('###', '').strip()
            if current_task:
                current_task['phase'] = phase_name
        
        # Adicionar descrições (linhas que começam com espaços)
        elif line.startswith('  -') or line.startswith('    ') and current_task:
            current_task['description'] += line.strip() + ' '
    
    # Adicionar última tarefa
    if current_task:
        tasks.append(current_task)
    
    logging.info(f"Extraídos metadados de {len(tasks)} tarefas.")
    return tasks

def validate_task_dependencies(tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Valida se as dependências entre tarefas são consistentes.
    
    Args:
        tasks: Lista de tarefas com metadados.
        
    Returns:
        Dicionário com resultado da validação.
    """
    logging.info("Validando dependências entre tarefas.")
    
    task_ids = {task['title'].split()[0] for task in tasks if task['title']}
    validation_result = {
        'valid': True,
        'errors': [],
        'warnings': []
    }
    
    for task in tasks:
        for dep in task['dependencies']:
            if dep not in task_ids:
                validation_result['valid'] = False
                validation_result['errors'].append(
                    f"Tarefa '{task['title']}' depende de '{dep}' que não existe"
                )
    
    # Verificar dependências circulares (implementação básica)
    for task in tasks:
        task_id = task['title'].split()[0] if task['title'] else ''
        if task_id in task['dependencies']:
            validation_result['valid'] = False
            validation_result['errors'].append(
                f"Dependência circular detectada na tarefa '{task['title']}'"
            )
    
    if validation_result['valid']:
        logging.info("Validação de dependências concluída com sucesso.")
    else:
        logging.warning(f"Validação encontrou {len(validation_result['errors'])} erros.")
    
    return validation_result

def generate_task_summary(tasks: List[Dict[str, Any]]) -> str:
    """
    Gera um resumo das tarefas para visualização rápida.
    
    Args:
        tasks: Lista de tarefas com metadados.
        
    Returns:
        String com resumo formatado.
    """
    if not tasks:
        return "Nenhuma tarefa encontrada."
    
    total_tasks = len(tasks)
    completed_tasks = sum(1 for task in tasks if task['completed'])
    phases = list(set(task['phase'] for task in tasks if task['phase']))
    
    summary = f"""
# Resumo das Tarefas

**Total de Tarefas**: {total_tasks}
**Concluídas**: {completed_tasks}
**Pendentes**: {total_tasks - completed_tasks}
**Progresso**: {(completed_tasks / total_tasks * 100):.1f}%

**Fases Identificadas**: {len(phases)}
{chr(10).join(f"- {phase}" for phase in phases)}

**Próximas Tarefas**:
"""
    
    # Adicionar próximas 3 tarefas não concluídas
    next_tasks = [task for task in tasks if not task['completed']][:3]
    for i, task in enumerate(next_tasks, 1):
        summary += f"\n{i}. {task['title']}"
        if task['estimation']:
            summary += f" ({task['estimation']})"
    
    return summary