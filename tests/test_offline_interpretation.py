#!/usr/bin/env python3
"""
Teste da interpretação offline de intenções
"""

import sys
import os
sys.path.insert(0, 'src')

from src.agent_tools.core.agent_presenter import AgentPresenter
from src.agent_tools.core.state import ApplicationState

def test_offline_interpretation():
    """Testa a interpretação offline"""
    
    print("🔧 TESTANDO INTERPRETAÇÃO OFFLINE")
    print("="*40)
    
    try:
        # Criar sistema
        app_state = ApplicationState()
        
        class MockView:
            def prompt_for_model_choice(self, models):
                return models[0] if models else "gemini-1.5-flash"
            def show_startup_message(self): pass
            def show_shutdown_message(self): pass
        
        presenter = AgentPresenter(model=app_state, view=MockView())
        
        # Testar diferentes comandos
        test_commands = [
            "Usar a ferramenta decompose_tasks com o arquivo 'PLANO_FINAL_CONSOLIDADO.md'",
            "Decompor este design em tarefas executáveis",
            "Executar este código: print('hello')",
            "Validar esta implementação",
            "Gerar especificação para sistema de login",
            "Criar design técnico para API"
        ]
        
        print("📝 Testando comandos:")
        
        for i, cmd in enumerate(test_commands, 1):
            print(f"\n{i}. {cmd}")
            
            # Testar interpretação offline diretamente
            result = presenter._interpret_intent_offline(cmd)
            
            intent = result.get('intent', 'unknown')
            params = result.get('parameters', {})
            
            print(f"   Intent: {intent}")
            if params:
                print(f"   Params: {list(params.keys())}")
            
            if intent != 'unknown':
                print("   ✅ Sucesso")
            else:
                print("   ❌ Não identificado")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_with_real_file():
    """Testa com arquivo real"""
    
    print("\n📁 TESTANDO COM ARQUIVO REAL")
    print("="*35)
    
    try:
        app_state = ApplicationState()
        
        class MockView:
            def prompt_for_model_choice(self, models):
                return models[0] if models else "gemini-1.5-flash"
            def show_startup_message(self): pass
            def show_shutdown_message(self): pass
        
        presenter = AgentPresenter(model=app_state, view=MockView())
        
        # Comando real do chat
        cmd = "Usar a ferramenta `decompose_tasks` com o arquivo 'PLANO_FINAL_CONSOLIDADO.md' para decompor as tarefas do projeto em algoritmo detalhado para cada etapa, inclusive funções e classes"
        
        print(f"📝 Comando: {cmd[:80]}...")
        
        # Testar interpretação offline
        result = presenter._interpret_intent_offline(cmd)
        
        print(f"🧠 Intent: {result.get('intent')}")
        
        params = result.get('parameters', {})
        if 'design_document' in params:
            doc_size = len(params['design_document'])
            print(f"📄 Design document: {doc_size} caracteres")
            
            if doc_size > 1000:
                print("✅ Arquivo carregado com sucesso!")
                
                # Testar execução da ferramenta
                from src.agent_tools.methodology.task_decomposition_tool import decompose_into_tasks
                
                result_doc = decompose_into_tasks(params['design_document'])
                print(f"✅ Ferramenta executada ({len(result_doc)} caracteres)")
                
                return True
            else:
                print("⚠️  Arquivo pequeno ou não carregado")
                return False
        else:
            print("❌ Design document não encontrado nos parâmetros")
            return False
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def test_full_flow():
    """Testa fluxo completo com interpretação offline"""
    
    print("\n🔄 TESTANDO FLUXO COMPLETO")
    print("="*30)
    
    try:
        app_state = ApplicationState()
        
        class MockView:
            def prompt_for_model_choice(self, models):
                return models[0] if models else "gemini-1.5-flash"
            def show_startup_message(self): pass
            def show_shutdown_message(self): pass
            def display_message(self, msg):
                print(f"CHAT: {msg[:100]}...")
        
        presenter = AgentPresenter(model=app_state, view=MockView())
        
        # Simular comando do usuário
        user_input = "Usar a ferramenta decompose_tasks com o arquivo 'PLANO_FINAL_CONSOLIDADO.md'"
        
        print(f"📝 Input: {user_input}")
        
        # Forçar uso da interpretação offline
        intent_data = presenter._interpret_intent_offline(user_input)
        
        intent = intent_data.get("intent", "unknown")
        parameters = intent_data.get("parameters", {})
        
        print(f"🧠 Intent: {intent}")
        print(f"📋 Params: {list(parameters.keys())}")
        
        if intent == "decompose_tasks" and "design_document" in parameters:
            print("✅ Interpretação offline funcionou!")
            
            # Simular execução da ferramenta
            prepared_params = presenter._prepare_tool_parameters(parameters)
            
            # Executar ferramenta
            tool_info = app_state.tool_registry.get_tool_info(intent)
            if tool_info:
                stdout, stderr, exit_code = presenter.tool_executor.execute_tool(
                    tool_info['script'], 
                    tool_info['function'], 
                    prepared_params
                )
                
                print(f"🔧 Execução: exit_code={exit_code}, stdout={len(stdout)} chars")
                
                # Formular resposta
                response = presenter._formulate_conversational_response(
                    user_input=user_input,
                    tool_script=tool_info['script'],
                    parameters=prepared_params,
                    stdout=stdout,
                    stderr=stderr,
                    exit_code=exit_code
                )
                
                print(f"💬 Resposta: {len(response)} caracteres")
                
                if "Plano de Implementação" in response:
                    print("✅ SUCESSO COMPLETO: Resultado completo mostrado!")
                    return True
                else:
                    print("⚠️  Resposta não contém resultado completo")
                    return False
            else:
                print("❌ Ferramenta não encontrada")
                return False
        else:
            print("❌ Interpretação offline falhou")
            return False
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🔍 TESTE COMPLETO - INTERPRETAÇÃO OFFLINE")
    print("="*45)
    
    results = []
    
    results.append(("Interpretação Básica", test_offline_interpretation()))
    results.append(("Arquivo Real", test_with_real_file()))
    results.append(("Fluxo Completo", test_full_flow()))
    
    print("\n" + "="*45)
    print("📊 RESUMO DOS TESTES:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"{test_name:.<25} {status}")
        if result:
            passed += 1
    
    print(f"\nResultado: {passed}/{len(results)} testes passaram")
    
    if passed == len(results):
        print("\n🎉 INTERPRETAÇÃO OFFLINE FUNCIONANDO!")
        print("Agora o chat funciona mesmo com quota da API excedida.")
        print("\nPara testar:")
        print("1. Execute: python src/agent_tools/run_agent.py")
        print("2. Use: 'Usar decompose_tasks com arquivo PLANO_FINAL_CONSOLIDADO.md'")
    else:
        print(f"\n⚠️  {len(results) - passed} TESTE(S) FALHARAM!")
        print("Verifique os erros acima.")