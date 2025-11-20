#!/usr/bin/env python3
"""
Teste da ferramenta de auto correção para resolver importação circular.
"""

import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent_tools.methodology.self_correction_tool import auto_correct

def test_circular_import_correction():
    """Testa a correção de importação circular usando a ferramenta."""
    
    print("🧪 Testando ferramenta de auto correção com caso real")
    print("📋 Problema: Importação circular no sistema de otimização")
    print()
    
    # Definir o problema real
    error_info = """ImportError: cannot import name 'DataVolumeManager' from partially initialized module 'agent_tools.optimization.data_volume_manager' (most likely due to a circular import)

Cadeia circular detectada:
data_volume_manager.py -> core/view.py -> agent_presenter.py -> data_volume_manager.py"""
    
    # Código problemático real
    original_code = """from agent_tools.optimization.data_volume_manager import DataVolumeManager
from agent_tools.optimization.models import OptimizationConfig, VolumeCategory
from agent_tools.core.view import ConsoleView

class OptimizedSemanticAnalyzer:
    def __init__(self):
        self.config = OptimizationConfig()
        view = ConsoleView()
        self.volume_manager = DataVolumeManager(view)"""
    
    # Contexto detalhado do problema
    context = {
        'problem_description': 'Tentativa de usar sistema de otimização resulta em importação circular',
        'circular_dependency_chain': [
            'data_volume_manager.py',
            'core/view.py', 
            'agent_presenter.py',
            'data_volume_manager.py'
        ],
        'goal': 'Usar funcionalidades de otimização sem importação circular',
        'needed_functionality': [
            'OptimizationConfig para configurações',
            'VolumeCategory para categorização de arquivos',
            'Estratégias de processamento por volume'
        ],
        'available_modules': [
            'agent_tools.optimization.models',
            'agent_tools.optimization.processing_strategies',
            'agent_tools.documentation.document_consolidation_system'
        ],
        'suggested_approaches': [
            'Importar apenas modelos sem dependências circulares',
            'Usar factory pattern para criar instâncias',
            'Implementar estratégias localmente baseadas nos modelos'
        ]
    }
    
    print("🔧 Executando auto correção...")
    
    try:
        # Executar correção
        correction_plan = auto_correct(error_info, original_code, context)
        
        print("✅ Auto correção executada!")
        print()
        
        # Exibir resultados
        print("📊 Resultados da Correção:")
        print(f"   • Confiança geral: {correction_plan.overall_confidence:.2%}")
        print(f"   • Número de sugestões: {len(correction_plan.suggestions)}")
        print()
        
        print("📝 Resumo da Correção:")
        print(correction_plan.summary)
        print()
        
        if correction_plan.suggestions:
            print("💡 Sugestões Detalhadas:")
            for i, suggestion in enumerate(correction_plan.suggestions, 1):
                print(f"\n   {i}. Tipo: {suggestion.correction_type.value}")
                print(f"      Descrição: {suggestion.description}")
                print(f"      Confiança: {suggestion.confidence:.2%}")
                
                if suggestion.corrected_code and suggestion.corrected_code != suggestion.original_code:
                    print(f"      Código sugerido:")
                    # Mostrar apenas as primeiras linhas do código corrigido
                    lines = suggestion.corrected_code.split('\n')[:5]
                    for line in lines:
                        print(f"        {line}")
                    if len(suggestion.corrected_code.split('\n')) > 5:
                        print("        ...")
        
        print("\n🔧 Código Corrigido Final:")
        print("-" * 50)
        print(correction_plan.corrected_code)
        print("-" * 50)
        
        # Testar se o código corrigido resolve o problema
        print("\n🧪 Testando código corrigido...")
        
        if correction_plan.corrected_code != original_code:
            print("✅ Código foi modificado pela ferramenta")
            
            # Salvar código corrigido para teste
            with open('corrected_semantic_analysis.py', 'w', encoding='utf-8') as f:
                f.write(f'''#!/usr/bin/env python3
"""
Código corrigido pela ferramenta de auto correção.
"""

import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

{correction_plan.corrected_code}

if __name__ == "__main__":
    analyzer = OptimizedSemanticAnalyzer()
    print("✅ Código corrigido executado com sucesso!")
''')
            
            print("💾 Código corrigido salvo em: corrected_semantic_analysis.py")
            
        else:
            print("⚠️  Código não foi modificado - ferramenta não encontrou correção")
        
        # Avaliar eficácia da ferramenta
        print(f"\n📈 Avaliação da Ferramenta:")
        print(f"   • Detectou o problema: {'✅' if correction_plan.suggestions else '❌'}")
        print(f"   • Forneceu correção: {'✅' if correction_plan.corrected_code != original_code else '❌'}")
        print(f"   • Confiança adequada: {'✅' if correction_plan.overall_confidence > 0.5 else '❌'}")
        
        return correction_plan
        
    except Exception as e:
        print(f"❌ Erro ao executar auto correção: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    """Função principal do teste."""
    print("🚀 Iniciando teste da ferramenta de auto correção")
    print("=" * 60)
    
    correction_plan = test_circular_import_correction()
    
    if correction_plan:
        print("\n🎯 Conclusão do Teste:")
        if correction_plan.overall_confidence > 0.5:
            print("✅ Ferramenta funcionou adequadamente")
        elif correction_plan.suggestions:
            print("⚠️  Ferramenta forneceu sugestões mas com baixa confiança")
        else:
            print("❌ Ferramenta não conseguiu resolver o problema")
    else:
        print("\n❌ Teste falhou - ferramenta não pôde ser executada")
    
    print("\n" + "=" * 60)
    print("🏁 Teste da ferramenta de auto correção concluído")

if __name__ == "__main__":
    main()