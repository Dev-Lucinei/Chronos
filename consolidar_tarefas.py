import sys
sys.path.insert(0, 'src')
from agent_tools.methodology import generate_spec

# Especificação para consolidar todas as tarefas
user_request = '''
Consolidar todas as tarefas pendentes do projeto Agent Tools Toolkit em um guia unificado de finalização:

TAREFAS DE OTIMIZAÇÃO PENDENTES:
- 3.3 Criar SummaryProcessor avançado
- 4.1 Desenvolver análise inteligente de volume de dados  
- 4.2 Criar seleção automática de estratégia de otimização
- 5.1 Refatorar _prepare_tool_parameters no AgentPresenter
- 5.2 Adicionar feedback visual de progresso
- 6.1 Desenvolver carregamento dinâmico de configurações
- 6.2 Criar OptimizationLogger para métricas avançadas
- 7.1 Desenvolver estratégias de recuperação automática
- 7.2 Implementar sistema de checkpoints
- 8.1 Atualizar documentação do projeto
- 8.2 Implementar comandos de diagnóstico

TAREFAS DE ANÁLISE DO PROJETO:
- 1.1 Configurar estrutura do projeto e dependências
- 1.2 Implementar modelos de dados
- 2.1 Implementar coletor de métricas
- 2.2 Criar testes unitários para coletor
- 2.3 Implementar executor de testes de integração
- 2.4 Criar testes unitários para executor
- 3.1 Implementar lógica do orquestrador
- 3.2 Criar template do relatório
- 3.3 Implementar renderização do template
- 3.4 Criar teste de integração completo
- 4.1 Criar workflow de GitHub Actions
- 4.2 Escrever documentação do usuário

OBJETIVO: Criar um plano de finalização que priorize as tarefas mais críticas e permita completar o projeto de forma eficiente.
'''

print('🧠 GERANDO ESPECIFICAÇÃO CONSOLIDADA...')
print('='*60)

try:
    result = generate_spec(user_request)
    print('✅ Especificação consolidada gerada!')
    print('📄 Tamanho:', len(result['requirements_content']), 'caracteres')
    
    # Salvar especificação
    with open('consolidacao_final_spec.md', 'w', encoding='utf-8') as f:
        f.write(result['requirements_content'])
    
    print('💾 Especificação salva em: consolidacao_final_spec.md')
    
except Exception as e:
    print('❌ Erro:', str(e))