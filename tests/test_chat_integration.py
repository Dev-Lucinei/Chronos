#!/usr/bin/env python3
"""
Teste de integração para verificar como a ferramenta decompose_tasks
funciona no contexto do chat interativo
"""

import sys
import os
import json
sys.path.insert(0, 'src')

from src.agent_tools.core.tool_executor import ToolExecutor
from src.agent_tools.core.state import ToolRegistry

def test_tool_registry():
    """Testa se a ferramenta está registrada corretamente"""
    
    print("🔧 TESTANDO REGISTRO DA FERRAMENTA")
    print("="*40)
    
    try:
        # Carregar registro de ferramentas
        registry = ToolRegistry()
        config_path = 'src/agent_tools/config/tools_config.json'
        registry.load_tools_from_config(config_path)
        
        # Verificar se decompose_tasks está registrada
        tools = registry.list_tools()
        
        if 'decompose_tasks' in tools:
            tool_info = tools['decompose_tasks']
            print("✅ Ferramenta decompose_tasks encontrada!")
            print(f"   Script: {tool_info['script']}")
            print(f"   Função: {tool_info['function']}")
            print(f"   Parâmetros: {tool_info.get('path_parameters', {})}")
            return True
        else:
            print("❌ Ferramenta decompose_tasks NÃO encontrada!")
            print("Ferramentas disponíveis:")
            for name in tools.keys():
                print(f"  - {name}")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao testar registro: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_tool_execution():
    """Testa a execução da ferramenta via ToolExecutor"""
    
    print("\n🚀 TESTANDO EXECUÇÃO VIA TOOLEXECUTOR")
    print("="*45)
    
    try:
        # Criar executor
        executor = ToolExecutor(sys.executable)
        
        # Parâmetros de teste
        design_document = """
# Design - Sistema de Notificações

## Componentes
- Serviço de notificações
- Queue de mensagens
- Interface de usuário

## Funcionalidades
- Envio de notificações push
- Histórico de notificações
- Configurações de usuário
"""
        
        args = {
            'design_document': design_document
        }
        
        print("📋 Executando ferramenta com design de teste...")
        
        # Executar ferramenta
        stdout, stderr, exit_code = executor.execute_tool(
            tool_script_path='methodology/task_decomposition_tool.py',
            function_name='decompose_into_tasks',
            args=args
        )
        
        print(f"📊 Resultado da execução:")
        print(f"   Exit Code: {exit_code}")
        print(f"   Stdout: {len(stdout)} caracteres")
        print(f"   Stderr: {stderr[:200] if stderr else 'Nenhum erro'}")
        
        if exit_code == 0:
            print("✅ Execução bem-sucedida!")
            
            # Verificar qualidade do resultado
            if "Plano de Implementação" in stdout:
                print("✅ Resultado contém estrutura esperada")
            else:
                print("⚠️  Resultado pode não estar no formato esperado")
                
            return True
        else:
            print("❌ Execução falhou!")
            return False
            
    except Exception as e:
        print(f"❌ Erro na execução: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_intent_interpretation():
    """Testa se a intenção seria interpretada corretamente"""
    
    print("\n🧠 TESTANDO INTERPRETAÇÃO DE INTENÇÃO")
    print("="*40)
    
    # Simular diferentes comandos que deveriam acionar decompose_tasks
    test_commands = [
        "Decompor este design em tarefas",
        "Quebrar este design em tarefas executáveis", 
        "Criar plano de implementação baseado neste design",
        "Gerar tarefas a partir deste design técnico",
        "Decompose this design into tasks"
    ]
    
    print("📝 Comandos que deveriam acionar decompose_tasks:")
    for i, cmd in enumerate(test_commands, 1):
        print(f"   {i}. {cmd}")
    
    # Verificar se o prompt de interpretação está correto
    try:
        prompt_path = 'src/agent_tools/config/prompts/interpret_intent.prompt'
        with open(prompt_path, 'r', encoding='utf-8') as f:
            prompt_content = f.read()
        
        if 'decompose_tasks' in prompt_content:
            print("✅ Prompt de interpretação menciona decompose_tasks")
            
            # Verificar exemplos no prompt
            if 'Decompor este design em tarefas' in prompt_content:
                print("✅ Prompt contém exemplo de uso")
            else:
                print("⚠️  Prompt pode não ter exemplo claro")
                
            return True
        else:
            print("❌ Prompt de interpretação NÃO menciona decompose_tasks")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao verificar prompt: {e}")
        return False

def test_with_project_context():
    """Testa com contexto específico do projeto Agent Tools"""
    
    print("\n🎯 TESTANDO COM CONTEXTO DO PROJETO")
    print("="*40)
    
    # Design específico do projeto Agent Tools
    project_design = """
# Design - Nova Ferramenta para Agent Tools Toolkit

## Visão Geral
Implementar uma nova ferramenta metodológica para o sistema Agent Tools.

## Componentes

### 1. Ferramenta Principal
- Arquivo: src/agent_tools/methodology/nova_ferramenta.py
- Função principal: executar_nova_funcionalidade()
- Integração com API Gemini

### 2. Configuração
- Adicionar à tools_config.json
- Definir intent e parâmetros
- Atualizar prompt de interpretação

### 3. Testes
- Testes unitários
- Teste de integração com chat
- Validação de funcionalidade

## Fluxo de Dados
1. Usuário solicita via chat
2. Intent é interpretada
3. Ferramenta é executada
4. Resultado é formatado
5. Resposta conversacional é gerada
"""
    
    try:
        from src.agent_tools.methodology.task_decomposition_tool import decompose_into_tasks
        
        print("📋 Executando com design específico do projeto...")
        result = decompose_into_tasks(project_design)
        
        print(f"✅ Execução bem-sucedida! ({len(result)} caracteres)")
        
        # Verificar se menciona elementos do projeto
        project_elements = [
            'agent_tools',
            'methodology',
            'tools_config.json',
            'Gemini',
            'chat',
            'intent'
        ]
        
        print("\n🔍 Verificando adequação ao projeto:")
        mentions = 0
        for element in project_elements:
            if element.lower() in result.lower():
                print(f"   ✅ Menciona: {element}")
                mentions += 1
            else:
                print(f"   ⚠️  Não menciona: {element}")
        
        adequacy_score = mentions / len(project_elements)
        print(f"\n📊 Score de adequação: {adequacy_score:.1%}")
        
        if adequacy_score >= 0.5:
            print("✅ Resultado adequado ao contexto do projeto")
            return True
        else:
            print("⚠️  Resultado pode não estar adequado ao projeto")
            return False
            
    except Exception as e:
        print(f"❌ Erro no teste: {e}")
        return False

if __name__ == "__main__":
    print("🔍 DIAGNÓSTICO COMPLETO - DECOMPOSE_TASKS NO CHAT")
    print("="*60)
    
    # Executar todos os testes
    results = []
    
    results.append(("Registro da Ferramenta", test_tool_registry()))
    results.append(("Execução via ToolExecutor", test_tool_execution()))
    results.append(("Interpretação de Intenção", test_intent_interpretation()))
    results.append(("Contexto do Projeto", test_with_project_context()))
    
    # Resumo final
    print("\n" + "="*60)
    print("📊 RESUMO DO DIAGNÓSTICO:")
    print("="*60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"{test_name:.<30} {status}")
        if result:
            passed += 1
    
    print(f"\nResultado: {passed}/{len(results)} testes passaram")
    
    if passed == len(results):
        print("\n🎉 TODOS OS TESTES PASSARAM!")
        print("A ferramenta decompose_tasks deveria funcionar no chat.")
        print("\nSe ainda há problemas, verifique:")
        print("1. Configuração da API Gemini")
        print("2. Formato da mensagem do usuário")
        print("3. Contexto fornecido (design_document)")
    else:
        print(f"\n⚠️  {len(results) - passed} TESTE(S) FALHARAM!")
        print("Verifique os erros acima para identificar o problema.")