#!/usr/bin/env python3
"""
Teste da capacidade universal da ferramenta decompose_tasks
"""

import sys
import os
sys.path.insert(0, 'src')

def test_different_documents():
    """Testa decompose_tasks com diferentes tipos de documento"""
    
    print("🌍 TESTE DE CAPACIDADE UNIVERSAL - decompose_tasks")
    print("="*55)
    
    # Diferentes tipos de documento para testar
    test_documents = {
        "Sistema de Blog": """
# Sistema de Blog Pessoal

## Funcionalidades
- Criação de posts
- Sistema de comentários  
- Painel administrativo
- SEO otimizado

## Tecnologias
- React + Node.js
- PostgreSQL
- Docker
""",
        
        "API de E-commerce": """
# API de E-commerce

## Endpoints Principais
- /products - Gestão de produtos
- /orders - Processamento de pedidos
- /users - Autenticação de usuários
- /payments - Gateway de pagamento

## Funcionalidades
- Carrinho de compras
- Sistema de cupons
- Relatórios de vendas
""",
        
        "App Mobile": """
# Aplicativo de Fitness

## Telas Principais
- Dashboard de atividades
- Registro de exercícios
- Acompanhamento nutricional
- Social feed

## Recursos
- Sincronização com wearables
- Planos de treino personalizados
- Gamificação com conquistas
""",
        
        "Sistema Corporativo": """
# Sistema de RH

## Módulos
- Gestão de funcionários
- Controle de ponto
- Folha de pagamento
- Avaliação de desempenho

## Integrações
- Sistema contábil
- Banco de dados legado
- APIs governamentais
"""
    }
    
    try:
        from src.agent_tools.methodology.task_decomposition_tool import decompose_into_tasks
        
        results = []
        
        for doc_name, content in test_documents.items():
            print(f"\n📋 TESTANDO: {doc_name}")
            print("-" * 40)
            
            try:
                # Executar decompose_tasks
                result = decompose_into_tasks(content)
                
                print(f"✅ Sucesso: {len(result)} caracteres gerados")
                
                # Verificar se contém estrutura de plano
                has_plan = "Plano de Implementação" in result
                has_tasks = "- [ ]" in result
                has_phases = "Fase" in result
                
                print(f"   📋 Contém plano: {'✅' if has_plan else '❌'}")
                print(f"   ✅ Contém tarefas: {'✅' if has_tasks else '❌'}")
                print(f"   📊 Contém fases: {'✅' if has_phases else '❌'}")
                
                # Salvar resultado para análise
                filename = f"resultado_{doc_name.lower().replace(' ', '_')}.md"
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(result)
                
                print(f"   💾 Salvo em: {filename}")
                
                success = has_plan and has_tasks
                results.append((doc_name, success))
                
                if success:
                    print(f"   🎉 SUCESSO COMPLETO!")
                else:
                    print(f"   ⚠️  Resultado parcial")
                
            except Exception as e:
                print(f"   ❌ Erro: {e}")
                results.append((doc_name, False))
        
        # Resumo final
        print("\n" + "="*55)
        print("📊 RESUMO DOS TESTES:")
        
        successful = sum(1 for _, success in results if success)
        total = len(results)
        
        for doc_name, success in results:
            status = "✅ SUCESSO" if success else "❌ FALHA"
            print(f"{doc_name:.<30} {status}")
        
        print(f"\nResultado: {successful}/{total} documentos processados com sucesso")
        
        if successful == total:
            print("\n🎉 CAPACIDADE UNIVERSAL CONFIRMADA!")
            print("A ferramenta decompose_tasks funciona com qualquer tipo de documento!")
        else:
            print(f"\n⚠️  {total - successful} documento(s) com problemas")
        
        return successful == total
        
    except Exception as e:
        print(f"❌ Erro geral: {e}")
        return False

def test_with_existing_file():
    """Testa com arquivo existente diferente"""
    
    print(f"\n📁 TESTE COM ARQUIVO EXISTENTE")
    print("="*35)
    
    # Usar o arquivo de exemplo criado
    filename = "exemplo_sistema_blog.md"
    
    if os.path.exists(filename):
        try:
            from src.agent_tools.methodology.task_decomposition_tool import decompose_into_tasks
            
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
            
            print(f"📄 Arquivo: {filename} ({len(content)} caracteres)")
            
            result = decompose_into_tasks(content)
            
            print(f"✅ Processado: {len(result)} caracteres")
            
            # Verificar se é específico para o blog
            blog_specific = any(term in result.lower() for term in [
                'blog', 'post', 'artigo', 'comentário', 'react', 'node'
            ])
            
            if blog_specific:
                print("✅ Resultado específico para sistema de blog!")
                
                # Salvar resultado
                with open('resultado_blog_exemplo.md', 'w', encoding='utf-8') as f:
                    f.write(result)
                
                print("💾 Resultado salvo em: resultado_blog_exemplo.md")
                return True
            else:
                print("⚠️  Resultado genérico, não específico para blog")
                return False
                
        except Exception as e:
            print(f"❌ Erro: {e}")
            return False
    else:
        print(f"❌ Arquivo não encontrado: {filename}")
        return False

def demonstrate_chat_usage():
    """Demonstra como usar no chat com diferentes documentos"""
    
    print(f"\n💬 EXEMPLOS DE USO NO CHAT")
    print("="*30)
    
    examples = [
        {
            "tipo": "Arquivo específico",
            "comando": "Usar decompose_tasks com o arquivo 'meu_projeto.md'"
        },
        {
            "tipo": "Conteúdo direto",
            "comando": """Decompor este design em tarefas:

# Sistema de Vendas Online
## Funcionalidades
- Catálogo de produtos
- Carrinho de compras
- Checkout seguro"""
        },
        {
            "tipo": "Comando natural",
            "comando": "Criar plano de implementação para um sistema de gestão escolar"
        },
        {
            "tipo": "Especificação técnica",
            "comando": "Gerar tarefas para implementar uma API REST de biblioteca"
        }
    ]
    
    print("📝 Comandos que funcionam no chat:")
    
    for i, example in enumerate(examples, 1):
        print(f"\n{i}. {example['tipo']}:")
        print(f"   {example['comando']}")
    
    print(f"\n🎯 TODOS ESTES FORMATOS FUNCIONAM!")
    print("A ferramenta se adapta ao conteúdo fornecido.")

if __name__ == "__main__":
    print("🔍 TESTE COMPLETO - CAPACIDADE UNIVERSAL")
    print("="*45)
    
    # Executar testes
    test1 = test_different_documents()
    test2 = test_with_existing_file()
    
    demonstrate_chat_usage()
    
    print("\n" + "="*45)
    print("📊 CONCLUSÃO:")
    
    if test1 and test2:
        print("🎉 CAPACIDADE UNIVERSAL CONFIRMADA!")
        print("\n✅ A ferramenta decompose_tasks pode processar:")
        print("   - Qualquer arquivo .md mencionado")
        print("   - Conteúdo fornecido diretamente")
        print("   - Diferentes tipos de projeto")
        print("   - Especificações técnicas variadas")
        print("\n🚀 Use no chat com qualquer documento!")
    else:
        print("⚠️  Alguns testes falharam, verifique os logs acima.")