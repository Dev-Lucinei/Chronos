#!/usr/bin/env python3
"""
Simulação completa do uso da ferramenta decompose_tasks no chat
para identificar problemas específicos
"""

import sys
import os
import json
sys.path.insert(0, 'src')

from src.agent_tools.core.agent_presenter import AgentPresenter
from src.agent_tools.core.state import ApplicationState
from src.agent_tools.core.view import ConsoleView

def simulate_chat_interaction():
    """Simula uma interação completa do chat"""
    
    print("🎭 SIMULAÇÃO COMPLETA DO CHAT")
    print("="*40)
    
    try:
        # Criar componentes do sistema
        app_state = ApplicationState()
        
        # Mock da view para não precisar de input do usuário
        class MockView(ConsoleView):
            def __init__(self):
                super().__init__()
                self.responses = []
            
            def get_user_input(self):
                # Simular entrada do usuário
                return "Decompor este design em tarefas executáveis"
            
            def display_message(self, message):
                self.responses.append(message)
                print(f"🤖 Resposta: {message[:200]}...")
            
            def prompt_for_model_choice(self, models):
                # Escolher primeiro modelo disponível
                return models[0] if models else "gemini-1.5-flash"
            
            def show_startup_message(self):
                print("🚀 Chat iniciado (simulação)")
            
            def show_shutdown_message(self):
                print("👋 Chat finalizado (simulação)")
        
        mock_view = MockView()
        
        # Criar presenter
        presenter = AgentPresenter(model=app_state, view=mock_view)
        
        print("✅ Sistema inicializado com sucesso")
        
        # Simular interpretação de intenção
        user_input = "Decompor este design em tarefas executáveis"
        print(f"📝 Entrada do usuário: {user_input}")
        
        # Testar interpretação diretamente
        intent_data = presenter._interpret_user_intent(user_input)
        print(f"🧠 Intenção interpretada: {intent_data}")
        
        if intent_data.get('intent') == 'decompose_tasks':
            print("✅ Intenção corretamente identificada como decompose_tasks")
            
            # Verificar se há design_document nos parâmetros
            params = intent_data.get('parameters', {})
            if 'design_document' in params:
                print("✅ Parâmetro design_document encontrado")
                print(f"   Conteúdo: {params['design_document'][:100]}...")
            else:
                print("⚠️  Parâmetro design_document NÃO encontrado")
                print("   Isso pode ser o problema!")
                
                # Sugerir solução
                print("\n💡 POSSÍVEL SOLUÇÃO:")
                print("   O usuário precisa fornecer o design junto com o comando.")
                print("   Exemplo: 'Decompor este design em tarefas: [conteúdo do design]'")
                
        else:
            print(f"❌ Intenção incorreta: {intent_data.get('intent')}")
            print("   Deveria ser 'decompose_tasks'")
            
        return True
        
    except Exception as e:
        print(f"❌ Erro na simulação: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_with_design_content():
    """Testa com conteúdo de design incluído na mensagem"""
    
    print("\n🎯 TESTE COM DESIGN INCLUÍDO")
    print("="*35)
    
    try:
        # Simular mensagem com design incluído
        user_message = """
Decompor este design em tarefas executáveis:

# Design - Sistema de Cache

## Visão Geral
Sistema de cache distribuído para melhorar performance.

## Componentes
- Cache Manager
- Redis Backend  
- API Interface

## Funcionalidades
- Armazenamento de dados
- Invalidação automática
- Métricas de performance
"""
        
        # Criar sistema básico
        app_state = ApplicationState()
        
        class MockView:
            def prompt_for_model_choice(self, models):
                return models[0] if models else "gemini-1.5-flash"
            def show_startup_message(self): pass
            def show_shutdown_message(self): pass
        
        presenter = AgentPresenter(model=app_state, view=MockView())
        
        print("📝 Testando mensagem com design incluído...")
        
        # Interpretar intenção
        intent_data = presenter._interpret_user_intent(user_message)
        
        print(f"🧠 Resultado: {intent_data}")
        
        if intent_data.get('intent') == 'decompose_tasks':
            params = intent_data.get('parameters', {})
            design_doc = params.get('design_document', '')
            
            if design_doc and len(design_doc) > 50:
                print("✅ Design document extraído com sucesso!")
                print(f"   Tamanho: {len(design_doc)} caracteres")
                
                # Testar execução da ferramenta
                from src.agent_tools.methodology.task_decomposition_tool import decompose_into_tasks
                
                result = decompose_into_tasks(design_doc)
                print(f"✅ Ferramenta executada! Resultado: {len(result)} caracteres")
                
                return True
            else:
                print("⚠️  Design document não extraído adequadamente")
                return False
        else:
            print(f"❌ Intenção incorreta: {intent_data.get('intent')}")
            return False
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        return False

def analyze_common_issues():
    """Analisa problemas comuns que podem ocorrer"""
    
    print("\n🔍 ANÁLISE DE PROBLEMAS COMUNS")
    print("="*35)
    
    issues = []
    
    # 1. Verificar se API Gemini está funcionando
    try:
        from src.agent_tools.api.gemini_api import call_gemini
        test_response = call_gemini("Responda apenas 'OK'")
        if "OK" in test_response:
            print("✅ API Gemini funcionando")
        else:
            print("⚠️  API Gemini pode ter problemas")
            issues.append("API Gemini não responde adequadamente")
    except Exception as e:
        print(f"❌ API Gemini com erro: {e}")
        issues.append(f"Erro na API Gemini: {e}")
    
    # 2. Verificar configuração de ferramentas
    try:
        config_path = 'src/agent_tools/config/tools_config.json'
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        decompose_tool = None
        for tool in config.get('tools', []):
            if tool.get('intent') == 'decompose_tasks':
                decompose_tool = tool
                break
        
        if decompose_tool:
            print("✅ Ferramenta configurada corretamente")
            print(f"   Script: {decompose_tool['script']}")
            print(f"   Função: {decompose_tool['function']}")
        else:
            print("❌ Ferramenta não encontrada na configuração")
            issues.append("decompose_tasks não está em tools_config.json")
            
    except Exception as e:
        print(f"❌ Erro na configuração: {e}")
        issues.append(f"Problema na configuração: {e}")
    
    # 3. Verificar prompt de interpretação
    try:
        prompt_path = 'src/agent_tools/config/prompts/interpret_intent.prompt'
        with open(prompt_path, 'r', encoding='utf-8') as f:
            prompt_content = f.read()
        
        if 'decompose_tasks' in prompt_content:
            print("✅ Prompt de interpretação correto")
        else:
            print("❌ Prompt não menciona decompose_tasks")
            issues.append("Prompt de interpretação não atualizado")
            
    except Exception as e:
        print(f"❌ Erro no prompt: {e}")
        issues.append(f"Problema no prompt: {e}")
    
    return issues

def provide_solutions(issues):
    """Fornece soluções para os problemas identificados"""
    
    if not issues:
        print("\n🎉 NENHUM PROBLEMA IDENTIFICADO!")
        print("A ferramenta deveria funcionar corretamente no chat.")
        print("\nSe ainda há problemas, verifique:")
        print("1. O formato da mensagem do usuário")
        print("2. Se o design está incluído na mensagem")
        print("3. Se há quota disponível na API Gemini")
        return
    
    print(f"\n🔧 SOLUÇÕES PARA {len(issues)} PROBLEMA(S):")
    print("="*40)
    
    for i, issue in enumerate(issues, 1):
        print(f"\n{i}. {issue}")
        
        if "API Gemini" in issue:
            print("   💡 Solução: Verificar chave de API e quota")
            print("   - Confirmar GEMINI_API_KEY no ambiente")
            print("   - Verificar se há quota disponível")
            
        elif "configuração" in issue:
            print("   💡 Solução: Verificar tools_config.json")
            print("   - Confirmar que decompose_tasks está listado")
            print("   - Verificar caminho do script")
            
        elif "prompt" in issue:
            print("   💡 Solução: Atualizar prompt de interpretação")
            print("   - Adicionar exemplos de decompose_tasks")
            print("   - Verificar sintaxe do prompt")

if __name__ == "__main__":
    print("🔍 DIAGNÓSTICO COMPLETO - PROBLEMAS NO CHAT")
    print("="*50)
    
    # Executar testes
    results = []
    
    print("1️⃣ Simulação básica do chat...")
    results.append(simulate_chat_interaction())
    
    print("\n2️⃣ Teste com design incluído...")
    results.append(test_with_design_content())
    
    print("\n3️⃣ Análise de problemas comuns...")
    issues = analyze_common_issues()
    
    # Fornecer soluções
    provide_solutions(issues)
    
    # Resumo final
    print("\n" + "="*50)
    print("📊 RESUMO FINAL:")
    
    passed = sum(results)
    total = len(results)
    
    print(f"Testes passaram: {passed}/{total}")
    print(f"Problemas identificados: {len(issues)}")
    
    if passed == total and not issues:
        print("\n✅ SISTEMA FUNCIONANDO CORRETAMENTE")
        print("Se ainda há problemas, pode ser:")
        print("- Formato da mensagem do usuário")
        print("- Conteúdo do design não fornecido")
        print("- Problema temporário da API")
    else:
        print("\n⚠️  PROBLEMAS IDENTIFICADOS")
        print("Verifique as soluções sugeridas acima.")