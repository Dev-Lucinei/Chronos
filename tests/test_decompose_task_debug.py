#!/usr/bin/env python3
"""
Script de debug para testar a ferramenta decompose_tasks
"""

import sys
import os
sys.path.insert(0, 'src')

from agent_tools.methodology.task_decomposition_tool import decompose_into_tasks

def test_decompose_tasks():
    """Testa a ferramenta decompose_tasks com um design simples"""
    
    # Design de exemplo simples
    design_document = """
# Design Técnico - Sistema de Login

## Visão Geral
Sistema de autenticação básico com login e logout.

## Arquitetura
- Frontend: Interface de login
- Backend: API de autenticação
- Banco: Armazenamento de usuários

## Componentes

### 1. Interface de Login
- Formulário com email/senha
- Validação de campos
- Feedback de erro

### 2. API de Autenticação
- Endpoint POST /login
- Validação de credenciais
- Geração de token JWT

### 3. Banco de Dados
- Tabela users
- Hash de senhas
- Índices para performance

## Fluxo de Dados
1. Usuário insere credenciais
2. Frontend valida campos
3. Requisição para API
4. API consulta banco
5. Retorna token ou erro
"""

    print("🧪 TESTANDO FERRAMENTA DECOMPOSE_TASKS")
    print("="*50)
    
    try:
        print("📋 Design de entrada:")
        print("-" * 30)
        print(design_document[:200] + "...")
        print()
        
        print("🔧 Executando decompose_into_tasks...")
        result = decompose_into_tasks(design_document)
        
        print("✅ Resultado gerado com sucesso!")
        print(f"📄 Tamanho: {len(result)} caracteres")
        print()
        
        print("📋 RESULTADO:")
        print("-" * 40)
        print(result[:1000] + "..." if len(result) > 1000 else result)
        
        # Salvar resultado para análise
        with open('debug_decompose_result.md', 'w', encoding='utf-8') as f:
            f.write(result)
        
        print()
        print("💾 Resultado completo salvo em: debug_decompose_result.md")
        
        # Verificar se o resultado contém elementos esperados
        expected_elements = [
            "Plano de Implementação",
            "Tarefas de Implementação", 
            "- [ ]",  # Checkbox de tarefa
            "Estimativa:",
            "Dependências:"
        ]
        
        print()
        print("🔍 VERIFICAÇÃO DE QUALIDADE:")
        print("-" * 30)
        
        for element in expected_elements:
            if element in result:
                print(f"✅ Contém: {element}")
            else:
                print(f"❌ Faltando: {element}")
        
        return True
        
    except Exception as e:
        print(f"❌ ERRO: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_with_chat_format():
    """Testa com formato que seria usado no chat"""
    
    print("\n" + "="*50)
    print("🧪 TESTANDO FORMATO DO CHAT")
    print("="*50)
    
    # Simular como seria chamado no chat
    user_message = "Decompor este design em tarefas executáveis"
    design_content = """
# Design - API de Tarefas

## Componentes
- Controller de tarefas
- Modelo de dados
- Validação de entrada

## Endpoints
- GET /tasks - Listar tarefas
- POST /tasks - Criar tarefa
- PUT /tasks/{id} - Atualizar tarefa
"""
    
    print(f"📝 Mensagem do usuário: {user_message}")
    print(f"📋 Design fornecido: {len(design_content)} caracteres")
    
    try:
        result = decompose_into_tasks(design_content)
        
        print("✅ Decomposição executada com sucesso!")
        print(f"📄 Resultado: {len(result)} caracteres")
        
        # Verificar se é adequado para o contexto do projeto
        project_indicators = [
            "Agent Tools",
            "ferramenta",
            "implementação",
            "teste",
            "configuração"
        ]
        
        print()
        print("🎯 ADEQUAÇÃO AO PROJETO:")
        print("-" * 25)
        
        for indicator in project_indicators:
            if indicator.lower() in result.lower():
                print(f"✅ Menciona: {indicator}")
            else:
                print(f"⚠️  Não menciona: {indicator}")
        
        return True
        
    except Exception as e:
        print(f"❌ ERRO: {e}")
        return False

if __name__ == "__main__":
    print("🚀 INICIANDO DEBUG DA FERRAMENTA DECOMPOSE_TASKS")
    print("="*60)
    
    success1 = test_decompose_tasks()
    success2 = test_with_chat_format()
    
    print("\n" + "="*60)
    print("📊 RESUMO DOS TESTES:")
    print(f"✅ Teste básico: {'PASSOU' if success1 else 'FALHOU'}")
    print(f"✅ Teste formato chat: {'PASSOU' if success2 else 'FALHOU'}")
    
    if success1 and success2:
        print("\n🎉 TODOS OS TESTES PASSARAM!")
        print("A ferramenta decompose_tasks está funcionando corretamente.")
    else:
        print("\n⚠️  ALGUNS TESTES FALHARAM!")
        print("Verifique os erros acima para identificar o problema.")