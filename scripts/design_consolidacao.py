import sys
sys.path.insert(0, 'src')
from agent_tools.methodology import propose_design
import json

print('🎨 GERANDO DESIGN TÉCNICO CONSOLIDADO...')
print('='*50)

try:
    # Ler especificação e análise de impacto
    with open('consolidacao_final_spec.md', 'r', encoding='utf-8') as f:
        requirements_content = f.read()
    
    with open('consolidacao_impact.json', 'r', encoding='utf-8') as f:
        impact_analysis = json.load(f)
    
    print('📐 Criando design consolidado baseado nos requisitos e análise...')
    design_document = propose_design(
        requirements_content=requirements_content,
        impact_analysis=impact_analysis
    )
    
    print('✅ Design técnico consolidado gerado!')
    print('📄 Tamanho:', len(design_document), 'caracteres')
    
    # Salvar design
    with open('consolidacao_design.md', 'w', encoding='utf-8') as f:
        f.write(design_document)
    
    print('💾 Design salvo em: consolidacao_design.md')
    
except Exception as e:
    print('❌ Erro:', str(e))
    import traceback
    traceback.print_exc()