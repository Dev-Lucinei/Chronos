#!/usr/bin/env python3
"""
Exemplo prático de uso das ferramentas metodológicas.
Execute este arquivo para ver as ferramentas em ação!
"""

import sys
import os

# Adicionar o diretório src ao path
sys.path.insert(0, 'src')

def exemplo_basico():
    """Exemplo básico de uso das ferramentas."""
    
    print("🚀 EXEMPLO BÁSICO DAS FERRAMENTAS METODOLÓGICAS")
    print("=" * 60)
    
    # 1. SANDBOX EXECUTOR - Execução Segura
    print("\n1. 🔒 SANDBOX EXECUTOR - Execução Segura")
    print("-" * 40)
    
    from agent_tools.methodology import execute_safely
    
    codigo_teste = """
def calcular_fibonacci(n):
    '''Calcula o n-ésimo número de Fibonacci.'''
    if n <= 1:
        return n
    return calcular_fibonacci(n-1) + calcular_fibonacci(n-2)

# Testar com alguns valores
for i in range(8):
    resultado = calcular_fibonacci(i)
    print(f"Fibonacci({i}) = {resultado}")
"""
    
    resultado = execute_safely(codigo_teste)
    print(f"✅ Execução bem-sucedida: {resultado.success}")
    print(f"⏱️  Tempo de execução: {resultado.execution_time:.3f}s")
    print(f"📤 Saída:")
    print(resultado.output)
    
    # 2. VALIDATION TOOL - Validação de Código
    print("\n2. ✅ VALIDATION TOOL - Validação de Código")
    print("-" * 40)
    
    from agent_tools.methodology import validate_implementation
    
    tarefa = "Implementar função que calcula Fibonacci"
    
    validacao = validate_implementation(
        task_description=tarefa,
        implementation_code=codigo_teste
    )
    
    print(f"✅ Validação passou: {validacao.passed}")
    print(f"📊 Score geral: {validacao.overall_score:.2f}")
    print(f"📋 Critérios atendidos: {sum(1 for r in validacao.individual_results if r.passed)}/{len(validacao.individual_results)}")
    
    print("\n📝 Detalhes da validação:")
    for resultado in validacao.individual_results:
        status = "✅" if resultado.passed else "❌"
        print(f"  {status} {resultado.criteria_name}: {resultado.score:.2f}")
        print(f"     {resultado.message}")
    
    # 3. SELF CORRECTION TOOL - Auto-Correção
    print("\n3. 🔧 SELF CORRECTION TOOL - Auto-Correção")
    print("-" * 40)
    
    from agent_tools.methodology import auto_correct
    
    # Código com bug proposital
    codigo_com_bug = """
def dividir(a, b):
    return a / b  # Bug: não trata divisão por zero

resultado = dividir(10, 0)
print(f"Resultado: {resultado}")
"""
    
    erro_simulado = "ZeroDivisionError: division by zero"
    
    plano_correcao = auto_correct(
        error_info=erro_simulado,
        original_code=codigo_com_bug,
        context={'task_description': 'Implementar função de divisão segura'}
    )
    
    print(f"🎯 Confiança da correção: {plano_correcao.overall_confidence:.2f}")
    print(f"💡 Número de sugestões: {len(plano_correcao.suggestions)}")
    
    if plano_correcao.suggestions:
        print("\n🔧 Sugestões de correção:")
        for i, sugestao in enumerate(plano_correcao.suggestions, 1):
            print(f"  {i}. {sugestao.description}")
            print(f"     Confiança: {sugestao.confidence:.2f}")
            print(f"     Explicação: {sugestao.explanation}")
    
    print(f"\n📝 Código corrigido:")
    print(plano_correcao.corrected_code)

def exemplo_fluxo_completo():
    """Exemplo de fluxo metodológico completo."""
    
    print("\n" + "=" * 60)
    print("🔄 FLUXO METODOLÓGICO COMPLETO")
    print("=" * 60)
    
    from agent_tools.methodology import run_development_cycle
    
    solicitacao = """
    Criar uma calculadora simples que:
    - Faça soma, subtração, multiplicação e divisão
    - Trate erro de divisão por zero
    - Tenha validação de entrada
    """
    
    print("📋 Solicitação do usuário:")
    print(solicitacao)
    
    print("\n🚀 Executando ciclo completo de desenvolvimento...")
    print("   Fases: Planejamento → Implementação → Validação → Correção")
    
    try:
        resultado = run_development_cycle(
            initial_request=solicitacao,
            flow_name='full-development-cycle'
        )
        
        print("\n✅ Ciclo executado com sucesso!")
        
        # Mostrar resultados
        print(f"\n📋 Planejamento: {len(resultado['planning'])} caracteres gerados")
        print(f"💻 Implementação: {len(resultado['implementation'])} caracteres de código")
        print(f"✅ Validação passou: {resultado['validation'].passed}")
        print(f"📊 Score de validação: {resultado['validation'].overall_score:.2f}")
        
        if resultado['correction']:
            print(f"🔧 Correções aplicadas: {len(resultado['correction'].suggestions)}")
        else:
            print("🎉 Nenhuma correção necessária!")
        
        print(f"\n💻 Código final gerado:")
        print("-" * 40)
        print(resultado['final_code'])
        
    except Exception as e:
        print(f"❌ Erro no ciclo: {e}")
        print("💡 Isso pode acontecer se a API estiver com limite de cota")

def exemplo_ferramentas_individuais():
    """Exemplo de uso de ferramentas individuais."""
    
    print("\n" + "=" * 60)
    print("🛠️  FERRAMENTAS INDIVIDUAIS")
    print("=" * 60)
    
    # SPEC TOOL
    print("\n1. 📋 SPEC TOOL - Gerar Requisitos")
    print("-" * 40)
    
    from agent_tools.methodology import generate_spec
    
    try:
        solicitacao = "Criar um sistema de login com autenticação"
        spec_resultado = generate_spec(solicitacao)
        
        print("✅ Requisitos gerados com sucesso!")
        print(f"📄 Tamanho: {len(spec_resultado['requirements_content'])} caracteres")
        print(f"📝 Prévia:")
        print(spec_resultado['requirements_content'][:300] + "...")
        
    except Exception as e:
        print(f"❌ Erro ao gerar spec: {e}")
    
    # DESIGN TOOL
    print("\n2. 🎨 DESIGN TOOL - Gerar Design")
    print("-" * 40)
    
    from agent_tools.methodology import propose_design
    
    try:
        requisitos_exemplo = """
        # Requisitos: Sistema de Tarefas
        - Criar tarefas com título e descrição
        - Marcar tarefas como concluídas
        - Listar tarefas por status
        """
        
        design = propose_design(requisitos_exemplo)
        print("✅ Design gerado com sucesso!")
        print(f"📄 Tamanho: {len(design)} caracteres")
        print(f"📝 Prévia:")
        print(design[:300] + "...")
        
    except Exception as e:
        print(f"❌ Erro ao gerar design: {e}")
    
    # TASK DECOMPOSITION
    print("\n3. 📋 TASK DECOMPOSITION - Decompor Tarefas")
    print("-" * 40)
    
    from agent_tools.methodology import decompose_into_tasks
    
    try:
        design_exemplo = """
        # Design Técnico: Sistema de Tarefas
        ## Arquitetura
        Sistema web com backend Python e frontend React
        ## Componentes
        - API REST para tarefas
        - Banco de dados SQLite
        - Interface web responsiva
        """
        
        tarefas = decompose_into_tasks(design_exemplo)
        print("✅ Tarefas decompostas com sucesso!")
        print(f"📄 Tamanho: {len(tarefas)} caracteres")
        print(f"📝 Prévia:")
        print(tarefas[:400] + "...")
        
    except Exception as e:
        print(f"❌ Erro ao decompor tarefas: {e}")

def main():
    """Função principal que executa todos os exemplos."""
    
    print("🧪 DEMONSTRAÇÃO DAS FERRAMENTAS METODOLÓGICAS")
    print("=" * 60)
    print("Este exemplo demonstra o uso prático de todas as ferramentas implementadas.")
    print()
    
    # Executar exemplos
    exemplo_basico()
    exemplo_fluxo_completo()
    exemplo_ferramentas_individuais()
    
    print("\n" + "=" * 60)
    print("🎉 DEMONSTRAÇÃO CONCLUÍDA!")
    print("=" * 60)
    print()
    print("📚 Para mais informações, consulte:")
    print("   - docs/methodology/usage_guide.md")
    print("   - docs/methodology/advanced_tools.md")
    print()
    print("💡 Dicas:")
    print("   - Use run_development_cycle() para fluxos completos")
    print("   - Use execute_safely() para testar código")
    print("   - Use validate_implementation() para verificar qualidade")
    print("   - Use auto_correct() para corrigir erros")

if __name__ == "__main__":
    main()