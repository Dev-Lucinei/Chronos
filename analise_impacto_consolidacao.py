import sys
sys.path.insert(0, 'src')
from agent_tools.methodology import analyze_impact

print('🔍 EXECUTANDO ANÁLISE DE IMPACTO CONSOLIDADA...')
print('='*60)

try:
    # Ler a especificação gerada
    with open('consolidacao_final_spec.md', 'r', encoding='utf-8') as f:
        requirements_content = f.read()
    
    # Contexto do projeto atual
    codebase_context = '''
    Projeto Agent Tools Toolkit - Estado Atual:
    
    SISTEMA COMPLETO E FUNCIONAL:
    - 14 ferramentas implementadas (6 básicas + 8 metodológicas)
    - Sistema de chat interativo com linguagem natural
    - Sistema de otimização parcialmente implementado
    - BatchProcessor funcional com processamento paralelo
    - Cache Manager híbrido implementado
    - Resource Monitor funcional
    - Documentação abrangente (15+ documentos)
    - Testes validados e funcionais
    - Arquitetura modular com MVP pattern
    
    TAREFAS PENDENTES CRÍTICAS:
    - SummaryProcessor avançado (3.3)
    - DataVolumeManager completo (4.1, 4.2)
    - Integração com AgentPresenter (5.1, 5.2)
    - Sistema de configuração (6.1, 6.2)
    - Sistema de recuperação (7.1, 7.2)
    - Documentação final (8.1, 8.2)
    - Sistema de análise de projeto completo
    
    PRIORIDADE: Finalizar projeto com foco em funcionalidades críticas
    '''
    
    print('📊 Analisando impacto da consolidação...')
    result = analyze_impact(
        requirements_content=requirements_content,
        codebase_context=codebase_context
    )
    
    print('✅ Análise de impacto concluída!')
    print()
    print('📋 RESULTADO DA ANÁLISE:')
    print('-'*40)
    print('🎯 Nível de Risco:', result.get('risk_level', 'N/A'))
    print('📦 Componentes Diretamente Impactados:', len(result.get('direct_impact', [])))
    print('🔗 Componentes Indiretamente Impactados:', len(result.get('indirect_impact', [])))
    
    # Salvar resultado
    import json
    with open('consolidacao_impact.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print()
    print('💾 Análise salva em: consolidacao_impact.json')
    
except Exception as e:
    print('❌ Erro:', str(e))
    import traceback
    traceback.print_exc()