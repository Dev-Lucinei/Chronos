import sys
sys.path.insert(0, 'src')
from agent_tools.methodology import decompose_into_tasks

print('📝 DECOMPOSIÇÃO EM TAREFAS CONSOLIDADAS...')
print('='*50)

try:
    # Ler o design técnico
    with open('consolidacao_design.md', 'r', encoding='utf-8') as f:
        design_document = f.read()
    
    print('🔧 Decompondo design em tarefas executáveis...')
    tasks_document = decompose_into_tasks(design_document)
    
    print('✅ Tarefas consolidadas geradas!')
    print('📄 Tamanho:', len(tasks_document), 'caracteres')
    
    # Salvar tarefas
    with open('GUIA_CONSOLIDADO_TAREFAS_FINAIS.md', 'w', encoding='utf-8') as f:
        f.write(tasks_document)
    
    print('💾 Guia consolidado salvo em: GUIA_CONSOLIDADO_TAREFAS_FINAIS.md')
    
except Exception as e:
    print('❌ Erro:', str(e))
    import traceback
    traceback.print_exc()