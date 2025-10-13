#!/usr/bin/env python3
"""
Debug específico para o problema do chat real
"""

import sys
import os
sys.path.insert(0, 'src')

from src.agent_tools.core.agent_presenter import AgentPresenter
from src.agent_tools.core.state import ApplicationState

def debug_real_chat_issue():
    """Debug do problema real do chat"""
    
    print("🔍 DEBUG DO PROBLEMA REAL DO CHAT")
    print("="*40)
    
    try:
        # Criar sistema como no chat real
        app_state = ApplicationState()
        
        class MockView:
            def prompt_for_model_choice(self, models):
                return models[0] if models else "gemini-1.5-flash"
            def show_startup_message(self): pass
            def show_shutdown_message(self): pass
            def display_message(self, msg):
                print(f"VIEW: {msg}")
        
        presenter = AgentPresenter(model=app_state, view=MockView())
        
        # Simular exatamente o que aconteceu no chat
        user_input = "Usar a ferramenta `decompose_tasks` com o arquivo 'PLANO_FINAL_CONSOLIDADO.md' para decompor as tarefas do projeto em algoritmo detalhado para cada etapa, inclusive funções e classes"
        
        print(f"📝 Input do usuário: {user_input}")
        
        # 1. Testar interpretação de intenção
        print("\n1️⃣ TESTANDO INTERPRETAÇÃO DE INTENÇÃO:")
        intent_data = presenter._interpret_user_intent(user_input)
        print(f"   Resultado: {intent_data}")
        
        intent = intent_data.get("intent", "unknown")
        parameters = intent_data.get("parameters", {})
        
        if intent != "decompose_tasks":
            print(f"❌ PROBLEMA: Intenção incorreta '{intent}', deveria ser 'decompose_tasks'")
            return False
        
        print("✅ Intenção correta identificada")
        
        # 2. Verificar parâmetros
        print("\n2️⃣ VERIFICANDO PARÂMETROS:")
        print(f"   Parâmetros: {parameters}")
        
        if 'design_document' not in parameters:
            print("❌ PROBLEMA: Parâmetro 'design_document' não encontrado")
            print("   A IA não conseguiu extrair o conteúdo do arquivo da mensagem")
            return False
        
        design_doc = parameters['design_document']
        print(f"✅ Design document encontrado ({len(design_doc)} caracteres)")
        
        # 3. Testar execução da ferramenta
        print("\n3️⃣ TESTANDO EXECUÇÃO DA FERRAMENTA:")
        
        tool_info = app_state.tool_registry.get_tool_info(intent)
        if not tool_info:
            print("❌ PROBLEMA: Ferramenta não registrada")
            return False
        
        print(f"✅ Ferramenta registrada: {tool_info}")
        
        # Executar ferramenta diretamente
        from src.agent_tools.methodology.task_decomposition_tool import decompose_into_tasks
        
        try:
            result = decompose_into_tasks(design_doc)
            print(f"✅ Ferramenta executada com sucesso ({len(result)} caracteres)")
            
            # 4. Testar formulação de resposta
            print("\n4️⃣ TESTANDO FORMULAÇÃO DE RESPOSTA:")
            
            tool_script = tool_info['script']
            response = presenter._formulate_conversational_response(
                user_input=user_input,
                tool_script=tool_script,
                parameters=parameters,
                stdout=result,
                stderr="",
                exit_code=0
            )
            
            print(f"📄 Resposta gerada ({len(response)} caracteres)")
            
            # Verificar se é resultado completo ou resumo
            if "Plano de Implementação" in response and len(response) > 1000:
                print("✅ SUCESSO: Resposta contém resultado completo!")
                print(f"   Preview: {response[:200]}...")
                return True
            else:
                print("❌ PROBLEMA: Resposta é resumo, não resultado completo")
                print(f"   Resposta: {response[:500]}...")
                
                # Debug adicional
                print(f"\n🔍 DEBUG ADICIONAL:")
                print(f"   tool_script: '{tool_script}'")
                print(f"   exit_code: 0")
                print(f"   stdout length: {len(result)}")
                
                # Verificar se está na lista de ferramentas metodológicas
                methodology_tools = [
                    'methodology/spec_tool.py',
                    'methodology/impact_analysis_tool.py', 
                    'methodology/design_tool.py',
                    'methodology/task_decomposition_tool.py',
                    'methodology/sandbox_executor.py',
                    'methodology/validation_tool.py',
                    'methodology/self_correction_tool.py',
                    'methodology/conductor.py'
                ]
                
                is_methodology = any(tool in tool_script for tool in methodology_tools)
                print(f"   É ferramenta metodológica? {is_methodology}")
                print(f"   Ferramentas metodológicas: {methodology_tools}")
                
                return False
                
        except Exception as e:
            print(f"❌ ERRO na execução da ferramenta: {e}")
            import traceback
            traceback.print_exc()
            return False
            
    except Exception as e:
        print(f"❌ ERRO geral: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_with_file_content():
    """Testa com conteúdo real do arquivo"""
    
    print("\n📁 TESTANDO COM CONTEÚDO REAL DO ARQUIVO")
    print("="*45)
    
    try:
        # Ler o arquivo real
        if os.path.exists('PLANO_FINAL_CONSOLIDADO.md'):
            with open('PLANO_FINAL_CONSOLIDADO.md', 'r', encoding='utf-8') as f:
                file_content = f.read()
            
            print(f"✅ Arquivo encontrado ({len(file_content)} caracteres)")
            
            # Testar ferramenta diretamente
            from src.agent_tools.methodology.task_decomposition_tool import decompose_into_tasks
            
            result = decompose_into_tasks(file_content)
            print(f"✅ Ferramenta executada ({len(result)} caracteres)")
            
            # Verificar se resultado é adequado
            if "Plano de Implementação" in result:
                print("✅ Resultado contém estrutura esperada")
                
                # Salvar para análise
                with open('debug_real_result.md', 'w', encoding='utf-8') as f:
                    f.write(result)
                
                print("💾 Resultado salvo em: debug_real_result.md")
                return True
            else:
                print("❌ Resultado não contém estrutura esperada")
                return False
                
        else:
            print("❌ Arquivo PLANO_FINAL_CONSOLIDADO.md não encontrado")
            return False
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

if __name__ == "__main__":
    print("🔍 DEBUG COMPLETO DO PROBLEMA DO CHAT REAL")
    print("="*50)
    
    # Executar testes
    result1 = debug_real_chat_issue()
    result2 = test_with_file_content()
    
    print("\n" + "="*50)
    print("📊 RESUMO DO DEBUG:")
    print(f"Debug simulação chat: {'✅ OK' if result1 else '❌ PROBLEMA'}")
    print(f"Teste com arquivo real: {'✅ OK' if result2 else '❌ PROBLEMA'}")
    
    if not result1:
        print("\n🔧 POSSÍVEIS SOLUÇÕES:")
        print("1. Verificar se a correção foi aplicada corretamente")
        print("2. Verificar se o arquivo está sendo lido corretamente")
        print("3. Verificar se a interpretação de intenção está funcionando")
        print("4. Verificar se os parâmetros estão sendo extraídos")
    
    if result1 and result2:
        print("\n🎉 SISTEMA FUNCIONANDO CORRETAMENTE!")
        print("O problema pode ser específico do ambiente do chat.")