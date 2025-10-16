#!/usr/bin/env python3
"""
Teste específico para carregamento de arquivos na interpretação offline
"""

import sys
import os
sys.path.insert(0, 'src')

from src.agent_tools.core.agent_presenter import AgentPresenter
from src.agent_tools.core.state import ApplicationState

def test_file_loading_patterns():
    """Testa diferentes padrões de menção de arquivos"""
    
    print("📁 TESTANDO PADRÕES DE CARREGAMENTO DE ARQUIVOS")
    print("="*50)
    
    try:
        app_state = ApplicationState()
        
        class MockView:
            def prompt_for_model_choice(self, models):
                return models[0] if models else "gemini-1.5-flash"
            def show_startup_message(self): pass
            def show_shutdown_message(self): pass
        
        presenter = AgentPresenter(model=app_state, view=MockView())
        
        # Diferentes formatos de comando que deveriam carregar o arquivo
        test_commands = [
            "Usar a ferramenta decompose_tasks com o arquivo 'PLANO_FINAL_CONSOLIDADO.md'",
            'Decompor tarefas do arquivo "PLANO_FINAL_CONSOLIDADO.md"',
            "Usar decompose_tasks para arquivo PLANO_FINAL_CONSOLIDADO.md",
            "Decompor o PLANO_FINAL_CONSOLIDADO.md em tarefas",
            "Aplicar decompose_tasks no file PLANO_FINAL_CONSOLIDADO.md"
        ]
        
        print("📝 Testando diferentes formatos:")
        
        success_count = 0
        for i, cmd in enumerate(test_commands, 1):
            print(f"\n{i}. {cmd}")
            
            # Testar interpretação offline
            result = presenter._interpret_intent_offline(cmd)
            
            intent = result.get('intent', 'unknown')
            params = result.get('parameters', {})
            
            print(f"   Intent: {intent}")
            
            if intent == 'decompose_tasks' and 'design_document' in params:
                doc_size = len(params['design_document'])
                print(f"   ✅ Arquivo carregado: {doc_size} caracteres")
                
                if doc_size > 1000:  # Arquivo real tem mais de 1000 caracteres
                    print(f"   ✅ Conteúdo real carregado!")
                    success_count += 1
                else:
                    print(f"   ⚠️  Conteúdo pequeno (pode ser fallback)")
            else:
                print(f"   ❌ Arquivo não carregado")
        
        print(f"\n📊 Resultado: {success_count}/{len(test_commands)} comandos carregaram o arquivo")
        return success_count > 0
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_specific_debug_command():
    """Testa o comando específico do debug"""
    
    print("\n🔍 TESTANDO COMANDO ESPECÍFICO DO DEBUG")
    print("="*45)
    
    try:
        app_state = ApplicationState()
        
        class MockView:
            def prompt_for_model_choice(self, models):
                return models[0] if models else "gemini-1.5-flash"
            def show_startup_message(self): pass
            def show_shutdown_message(self): pass
        
        presenter = AgentPresenter(model=app_state, view=MockView())
        
        # Comando exato do debug (com aspas simples)
        debug_command = "Usar a ferramenta `decompose_task' para decompor as tarefas do arquivo 'PLANO_FINAL_CONSOLIDADO.md'"
        
        print(f"📝 Comando do debug: {debug_command}")
        
        # Testar interpretação
        result = presenter._interpret_intent_offline(debug_command)
        
        intent = result.get('intent', 'unknown')
        params = result.get('parameters', {})
        
        print(f"🧠 Intent identificado: {intent}")
        
        if intent == 'decompose_tasks':
            print("✅ Intent correto identificado")
            
            if 'design_document' in params:
                doc_content = params['design_document']
                print(f"📄 Design document: {len(doc_content)} caracteres")
                
                # Verificar se é conteúdo real ou fallback
                if "Agent Tools Toolkit" in doc_content:
                    print("✅ SUCESSO: Conteúdo real do arquivo carregado!")
                    print(f"   Preview: {doc_content[:100]}...")
                    return True
                else:
                    print("⚠️  Conteúdo carregado, mas pode não ser o arquivo correto")
                    print(f"   Preview: {doc_content[:100]}...")
                    return False
            else:
                print("❌ Design document não encontrado nos parâmetros")
                return False
        else:
            print(f"❌ Intent incorreto: {intent}")
            return False
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_file_existence():
    """Verifica se o arquivo existe e pode ser lido"""
    
    print("\n📋 VERIFICANDO ARQUIVO")
    print("="*25)
    
    filename = "PLANO_FINAL_CONSOLIDADO.md"
    
    if os.path.exists(filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
            
            print(f"✅ Arquivo encontrado: {filename}")
            print(f"📄 Tamanho: {len(content)} caracteres")
            print(f"📝 Preview: {content[:100]}...")
            
            # Verificar se é o arquivo correto
            if "Agent Tools Toolkit" in content:
                print("✅ Conteúdo correto identificado")
                return True
            else:
                print("⚠️  Arquivo existe mas conteúdo pode estar diferente")
                return False
                
        except Exception as e:
            print(f"❌ Erro ao ler arquivo: {e}")
            return False
    else:
        print(f"❌ Arquivo não encontrado: {filename}")
        print("📁 Arquivos disponíveis:")
        for f in os.listdir('.'):
            if f.endswith('.md'):
                print(f"   - {f}")
        return False

def test_regex_patterns():
    """Testa os padrões regex individualmente"""
    
    print("\n🔍 TESTANDO PADRÕES REGEX")
    print("="*30)
    
    import re
    
    test_string = "Usar a ferramenta `decompose_task' para decompor as tarefas do arquivo 'PLANO_FINAL_CONSOLIDADO.md'"
    
    patterns = [
        (r"['\"]([^'\"]+\.md)['\"]", "Aspas simples/duplas"),
        (r"arquivo\s+['\"]?([^'\"\\s]+\.md)['\"]?", "Palavra 'arquivo'"),
        (r"file\s+['\"]?([^'\"\\s]+\.md)['\"]?", "Palavra 'file'"),
        (r"([A-Z_]+\.md)", "Maiúsculas"),
        (r"(\w+\.md)", "Qualquer .md")
    ]
    
    print(f"📝 String de teste: {test_string}")
    print()
    
    for pattern, description in patterns:
        match = re.search(pattern, test_string, re.IGNORECASE)
        if match:
            filename = match.group(1)
            print(f"✅ {description}: '{filename}'")
        else:
            print(f"❌ {description}: Não encontrado")
    
    return True

if __name__ == "__main__":
    print("🔍 DIAGNÓSTICO COMPLETO - CARREGAMENTO DE ARQUIVOS")
    print("="*55)
    
    results = []
    
    results.append(("Verificação do Arquivo", test_file_existence()))
    results.append(("Padrões Regex", test_regex_patterns()))
    results.append(("Comando do Debug", test_specific_debug_command()))
    results.append(("Padrões Diversos", test_file_loading_patterns()))
    
    print("\n" + "="*55)
    print("📊 RESUMO DOS TESTES:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"{test_name:.<30} {status}")
        if result:
            passed += 1
    
    print(f"\nResultado: {passed}/{len(results)} testes passaram")
    
    if passed == len(results):
        print("\n🎉 CARREGAMENTO DE ARQUIVOS FUNCIONANDO!")
        print("O problema pode estar em outro lugar.")
    else:
        print(f"\n⚠️  {len(results) - passed} TESTE(S) FALHARAM!")
        print("Identifique e corrija os problemas acima.")