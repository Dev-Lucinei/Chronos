#!/usr/bin/env python3
"""
Teste simples do carregamento de arquivos sem dependências da API
"""

import sys
import os
import re
sys.path.insert(0, 'src')

def test_regex_extraction():
    """Testa extração de nome de arquivo com regex"""
    
    print("🔍 TESTE SIMPLES - EXTRAÇÃO DE ARQUIVO")
    print("="*40)
    
    # Comando do debug
    debug_command = "Usar a ferramenta `decompose_task' para decompor as tarefas do arquivo 'PLANO_FINAL_CONSOLIDADO.md'"
    
    print(f"📝 Comando: {debug_command}")
    
    # Padrões de regex para encontrar arquivos
    file_patterns = [
        r"['\"]([^'\"]+\.md)['\"]",  # 'arquivo.md' ou "arquivo.md"
        r"arquivo\s+['\"]?([^'\"\\s]+\.md)['\"]?",  # arquivo arquivo.md
        r"file\s+['\"]?([^'\"\\s]+\.md)['\"]?",  # file arquivo.md
        r"([A-Z_]+\.md)",  # ARQUIVO_MAIUSCULO.md
        r"(\w+\.md)"  # qualquer_arquivo.md
    ]
    
    filename = None
    for i, pattern in enumerate(file_patterns, 1):
        file_match = re.search(pattern, debug_command, re.IGNORECASE)
        if file_match:
            filename = file_match.group(1)
            print(f"✅ Padrão {i} encontrou: '{filename}'")
            break
        else:
            print(f"❌ Padrão {i} não encontrou")
    
    if filename:
        print(f"\n📁 Tentando carregar arquivo: {filename}")
        
        if os.path.exists(filename):
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                print(f"✅ Arquivo carregado com sucesso!")
                print(f"📄 Tamanho: {len(content)} caracteres")
                print(f"📝 Preview: {content[:100]}...")
                
                # Verificar se é o conteúdo correto
                if "Agent Tools Toolkit" in content:
                    print("✅ Conteúdo correto do projeto identificado!")
                    return True, content
                else:
                    print("⚠️  Arquivo carregado mas conteúdo pode estar diferente")
                    return False, content
                    
            except Exception as e:
                print(f"❌ Erro ao carregar arquivo: {e}")
                return False, None
        else:
            print(f"❌ Arquivo não encontrado: {filename}")
            return False, None
    else:
        print("❌ Nenhum arquivo identificado no comando")
        return False, None

def test_decompose_tool_directly():
    """Testa a ferramenta decompose_tasks diretamente"""
    
    print("\n🔧 TESTE DIRETO DA FERRAMENTA")
    print("="*35)
    
    try:
        # Carregar arquivo
        success, content = test_regex_extraction()
        
        if success and content:
            print("\n🔧 Executando decompose_tasks com conteúdo real...")
            
            from src.agent_tools.methodology.task_decomposition_tool import decompose_into_tasks
            
            result = decompose_into_tasks(content)
            
            print(f"✅ Ferramenta executada com sucesso!")
            print(f"📄 Resultado: {len(result)} caracteres")
            
            # Verificar se o resultado é sobre o projeto correto
            if "Agent Tools" in result or "otimização" in result.lower():
                print("✅ Resultado é sobre o projeto correto!")
                print(f"📝 Preview: {result[:200]}...")
                
                # Salvar resultado para análise
                with open('debug_correct_result.md', 'w', encoding='utf-8') as f:
                    f.write(result)
                
                print("💾 Resultado salvo em: debug_correct_result.md")
                return True
            else:
                print("❌ Resultado não é sobre o projeto correto")
                print(f"📝 Preview: {result[:200]}...")
                return False
                
        else:
            print("❌ Não foi possível carregar o arquivo")
            return False
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        return False

def simulate_offline_interpretation():
    """Simula a interpretação offline sem AgentPresenter"""
    
    print("\n🧠 SIMULAÇÃO DA INTERPRETAÇÃO OFFLINE")
    print("="*40)
    
    user_input = "Usar a ferramenta `decompose_task' para decompor as tarefas do arquivo 'PLANO_FINAL_CONSOLIDADO.md'"
    user_lower = user_input.lower()
    
    print(f"📝 Input: {user_input}")
    
    # Verificar se contém palavras-chave para decompose_tasks
    keywords = ['decomp', 'tarefa', 'task', 'plano', 'implementa']
    
    found_keywords = [kw for kw in keywords if kw in user_lower]
    print(f"🔍 Palavras-chave encontradas: {found_keywords}")
    
    if found_keywords:
        print("✅ Intent 'decompose_tasks' identificado")
        
        # Extrair arquivo
        import re
        file_patterns = [
            r"['\"]([^'\"]+\.md)['\"]",
            r"([A-Z_]+\.md)",
            r"(\w+\.md)"
        ]
        
        filename = None
        for pattern in file_patterns:
            file_match = re.search(pattern, user_input, re.IGNORECASE)
            if file_match:
                filename = file_match.group(1)
                break
        
        if filename:
            print(f"📁 Arquivo identificado: {filename}")
            
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                print(f"✅ Arquivo carregado: {len(content)} caracteres")
                
                # Simular parâmetros
                parameters = {'design_document': content}
                
                print("✅ Parâmetros criados com sucesso")
                print(f"📋 design_document: {len(parameters['design_document'])} caracteres")
                
                return True, parameters
                
            except Exception as e:
                print(f"❌ Erro ao carregar arquivo: {e}")
                return False, None
        else:
            print("❌ Arquivo não identificado")
            return False, None
    else:
        print("❌ Intent não identificado")
        return False, None

if __name__ == "__main__":
    print("🔍 DIAGNÓSTICO SIMPLES - CARREGAMENTO DE ARQUIVOS")
    print("="*50)
    
    # Executar testes
    print("1️⃣ Testando extração de arquivo...")
    success1, _ = test_regex_extraction()
    
    print("\n2️⃣ Testando ferramenta diretamente...")
    success2 = test_decompose_tool_directly()
    
    print("\n3️⃣ Simulando interpretação offline...")
    success3, params = simulate_offline_interpretation()
    
    print("\n" + "="*50)
    print("📊 RESUMO:")
    print(f"Extração de arquivo: {'✅ OK' if success1 else '❌ FALHA'}")
    print(f"Ferramenta direta: {'✅ OK' if success2 else '❌ FALHA'}")
    print(f"Interpretação offline: {'✅ OK' if success3 else '❌ FALHA'}")
    
    if success1 and success2 and success3:
        print("\n🎉 TODOS OS COMPONENTES FUNCIONANDO!")
        print("O problema deve estar na integração no chat.")
        print("\n💡 POSSÍVEL CAUSA:")
        print("- A interpretação offline pode não estar sendo chamada")
        print("- O arquivo pode não estar sendo encontrado no contexto do chat")
        print("- Pode haver problema na formatação do comando")
    else:
        print(f"\n⚠️  PROBLEMAS IDENTIFICADOS!")
        print("Verifique os erros acima para identificar a causa.")