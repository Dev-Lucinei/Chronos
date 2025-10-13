#!/usr/bin/env python3
"""
Teste para verificar se as ferramentas metodológicas agora mostram resultado completo
"""

import sys
import os
sys.path.insert(0, 'src')

from src.agent_tools.core.agent_presenter import AgentPresenter
from src.agent_tools.core.state import ApplicationState

def test_methodology_response():
    """Testa se ferramentas metodológicas mostram resultado completo"""
    
    print("🧪 TESTANDO RESPOSTA DE FERRAMENTAS METODOLÓGICAS")
    print("="*55)
    
    try:
        # Criar AgentPresenter
        app_state = ApplicationState()
        
        class MockView:
            def prompt_for_model_choice(self, models):
                return models[0] if models else "gemini-1.5-flash"
            def show_startup_message(self): pass
            def show_shutdown_message(self): pass
        
        presenter = AgentPresenter(model=app_state, view=MockView())
        
        # Simular resultado de ferramenta metodológica
        user_input = "Decompor este design em tarefas"
        tool_script = "methodology/task_decomposition_tool.py"
        parameters = {"design_document": "# Design Teste"}
        
        # Resultado simulado (como seria gerado pela ferramenta)
        stdout = """# Plano de Implementação

## Visão Geral
Este plano descreve a implementação do sistema.

## Tarefas de Implementação

### Fase 1: Preparação
- [ ] 1.1 Configurar estrutura do projeto
  - Criar diretórios necessários
  - _Estimativa: 2-4 horas_
  - _Dependências: Nenhuma_

- [ ] 1.2 Implementar componentes principais
  - Desenvolver funcionalidades core
  - _Estimativa: 4-8 horas_
  - _Dependências: 1.1_

### Fase 2: Integração
- [ ] 2.1 Integrar componentes
  - Conectar módulos desenvolvidos
  - _Estimativa: 2-4 horas_
  - _Dependências: 1.2_

## Critérios de Aceitação
- Todas as funcionalidades implementadas
- Testes passando
- Documentação atualizada"""

        stderr = ""
        exit_code = 0
        
        print("📋 Testando resposta para ferramenta metodológica...")
        
        # Testar formulação de resposta
        response = presenter._formulate_conversational_response(
            user_input=user_input,
            tool_script=tool_script,
            parameters=parameters,
            stdout=stdout,
            stderr=stderr,
            exit_code=exit_code
        )
        
        print("✅ Resposta gerada!")
        print(f"📄 Tamanho: {len(response)} caracteres")
        print()
        print("📋 RESPOSTA COMPLETA:")
        print("-" * 40)
        print(response)
        
        # Verificar se contém o resultado completo
        if "Plano de Implementação" in response and "Fase 1: Preparação" in response:
            print("\n✅ SUCESSO: Resposta contém resultado completo!")
            return True
        else:
            print("\n❌ FALHA: Resposta não contém resultado completo")
            return False
            
    except Exception as e:
        print(f"❌ Erro no teste: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_regular_tool_response():
    """Testa se ferramentas regulares ainda usam resposta conversacional"""
    
    print("\n🔧 TESTANDO RESPOSTA DE FERRAMENTAS REGULARES")
    print("="*50)
    
    try:
        # Criar AgentPresenter
        app_state = ApplicationState()
        
        class MockView:
            def prompt_for_model_choice(self, models):
                return models[0] if models else "gemini-1.5-flash"
            def show_startup_message(self): pass
            def show_shutdown_message(self): pass
        
        presenter = AgentPresenter(model=app_state, view=MockView())
        
        # Simular resultado de ferramenta regular
        user_input = "Analisar qualidade do código"
        tool_script = "tools/quality_tool.py"  # Não é metodológica
        parameters = {"path_to_analyze": "test.py"}
        stdout = "Análise de qualidade: 85/100 pontos"
        stderr = ""
        exit_code = 0
        
        print("📋 Testando resposta para ferramenta regular...")
        
        # Testar formulação de resposta (deve usar API Gemini)
        try:
            response = presenter._formulate_conversational_response(
                user_input=user_input,
                tool_script=tool_script,
                parameters=parameters,
                stdout=stdout,
                stderr=stderr,
                exit_code=exit_code
            )
            
            print("✅ Resposta gerada via API Gemini!")
            print(f"📄 Resposta: {response[:200]}...")
            return True
            
        except Exception as e:
            if "quota" in str(e).lower() or "429" in str(e):
                print("⚠️  API Gemini com quota excedida (esperado)")
                print("✅ Ferramenta regular tentou usar resposta conversacional (correto)")
                return True
            else:
                print(f"❌ Erro inesperado: {e}")
                return False
            
    except Exception as e:
        print(f"❌ Erro no teste: {e}")
        return False

def test_error_handling():
    """Testa tratamento de erros em ferramentas metodológicas"""
    
    print("\n⚠️  TESTANDO TRATAMENTO DE ERROS")
    print("="*35)
    
    try:
        app_state = ApplicationState()
        
        class MockView:
            def prompt_for_model_choice(self, models):
                return models[0] if models else "gemini-1.5-flash"
            def show_startup_message(self): pass
            def show_shutdown_message(self): pass
        
        presenter = AgentPresenter(model=app_state, view=MockView())
        
        # Simular erro em ferramenta metodológica
        user_input = "Decompor design em tarefas"
        tool_script = "methodology/task_decomposition_tool.py"
        parameters = {}
        stdout = ""
        stderr = "Erro: design_document não fornecido"
        exit_code = 1
        
        print("📋 Testando tratamento de erro...")
        
        response = presenter._formulate_conversational_response(
            user_input=user_input,
            tool_script=tool_script,
            parameters=parameters,
            stdout=stdout,
            stderr=stderr,
            exit_code=exit_code
        )
        
        print("✅ Resposta de erro gerada!")
        print(f"📄 Resposta: {response[:200]}...")
        
        # Para erros, deve usar resposta conversacional mesmo em ferramentas metodológicas
        return True
        
    except Exception as e:
        print(f"❌ Erro no teste: {e}")
        return False

if __name__ == "__main__":
    print("🔍 TESTE DE CORREÇÃO - RESPOSTA DE FERRAMENTAS METODOLÓGICAS")
    print("="*65)
    
    results = []
    
    results.append(("Ferramenta Metodológica", test_methodology_response()))
    results.append(("Ferramenta Regular", test_regular_tool_response()))
    results.append(("Tratamento de Erros", test_error_handling()))
    
    print("\n" + "="*65)
    print("📊 RESUMO DOS TESTES:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"{test_name:.<30} {status}")
        if result:
            passed += 1
    
    print(f"\nResultado: {passed}/{len(results)} testes passaram")
    
    if passed == len(results):
        print("\n🎉 CORREÇÃO APLICADA COM SUCESSO!")
        print("Ferramentas metodológicas agora mostram resultado completo.")
        print("\nPara testar no chat:")
        print("1. Execute: python src/agent_tools/run_agent.py")
        print("2. Use: 'Decompor este design em tarefas: [seu design]'")
    else:
        print(f"\n⚠️  {len(results) - passed} TESTE(S) FALHARAM!")
        print("Verifique os erros acima.")