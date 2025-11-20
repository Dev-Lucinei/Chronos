#!/usr/bin/env python3
"""
Script de teste para o sistema de histórico e memória conversacional.
"""

import sys
import os

# Adicionar o diretório src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from agent_tools.conversation import (
    ConversationManager, ConversationConfig, HistoryEntry, 
    Entity, EntityType
)
from datetime import datetime

def test_conversation_system():
    """Testa o sistema conversacional completo."""
    print("=== Teste do Sistema Conversacional ===\n")
    
    # Inicializar sistema
    config = ConversationConfig()
    manager = ConversationManager(config)
    session_id = manager.generate_session_id()
    
    print(f"✅ ConversationManager inicializado")
    print(f"   - Session ID: {session_id}")
    print(f"   - Token limit: {config.token_limit}")
    print(f"   - Max entries: {config.max_history_entries}")
    
    # Teste 1: Processamento básico de entrada
    print(f"\n🔄 Teste 1: Processamento básico de entrada")
    
    user_inputs = [
        "Analise a qualidade do arquivo main.py",
        "E sobre o teste.py também?",
        "Esse arquivo tem problemas?",
        "Execute a ferramenta de documentação"
    ]
    
    for i, user_input in enumerate(user_inputs, 1):
        print(f"\n   Entrada {i}: '{user_input}'")
        
        resolved = manager.process_user_input(user_input, session_id)
        
        if resolved.has_resolutions():
            print(f"   ✅ Resoluções aplicadas: {len(resolved.resolutions)}")
            for resolution in resolved.resolutions:
                print(f"      - '{resolution.original_phrase}' → '{resolution.resolved_phrase}'")
        else:
            print(f"   ℹ️ Nenhuma resolução aplicada")
        
        # Simular resposta do agente
        agent_response = f"Processando solicitação {i}: {resolved.resolved_text}"
        manager.add_agent_response(agent_response, session_id)
    
    # Teste 2: Entidades e contexto
    print(f"\n🔄 Teste 2: Rastreamento de entidades")
    
    context = manager.get_conversation_context(session_id)
    entities = manager.get_active_entities(session_id)
    
    print(f"   ✅ Contexto obtido:")
    print(f"      - Total de interações: {context.total_interactions}")
    print(f"      - Entradas no histórico: {len(context.recent_history)}")
    print(f"      - Entidades ativas: {len(entities)}")
    
    if entities:
        print(f"   📋 Entidades encontradas:")
        for entity in entities[:5]:
            print(f"      - {entity.name} ({entity.type.value}) - relevância: {entity.relevance_score:.2f}")
    
    # Teste 3: Foco da conversa
    print(f"\n🔄 Teste 3: Foco da conversa")
    
    current_focus = manager.get_current_focus(session_id)
    if current_focus:
        print(f"   🎯 Foco atual: {current_focus.name} ({current_focus.type.value})")
        print(f"      - Menções: {current_focus.mention_count}")
        print(f"      - Última menção: {current_focus.last_mentioned.strftime('%H:%M:%S')}")
    else:
        print(f"   ℹ️ Nenhum foco específico identificado")
    
    # Teste 4: Busca contextual
    print(f"\n🔄 Teste 4: Busca contextual")
    
    search_queries = ["main.py", "qualidade", "ferramenta"]
    
    for query in search_queries:
        results = manager.search_conversation_history(session_id, query, limit=3)
        print(f"   🔍 Busca por '{query}': {len(results)} resultados")
        
        for result in results:
            content_preview = result.content[:50] + "..." if len(result.content) > 50 else result.content
            print(f"      - [{result.role}] {content_preview}")
    
    # Teste 5: Execução de ferramenta
    print(f"\n🔄 Teste 5: Registro de execução de ferramenta")
    
    manager.add_tool_execution(
        tool_name="quality_analyzer",
        parameters={"file": "main.py", "detailed": True},
        result="Análise concluída: 8/10 pontos de qualidade. Sugestões: adicionar docstrings, reduzir complexidade ciclomática.",
        session_id=session_id
    )
    
    print(f"   ✅ Execução de ferramenta registrada")
    
    # Teste 6: Estatísticas
    print(f"\n🔄 Teste 6: Estatísticas da sessão")
    
    stats = manager.get_conversation_statistics(session_id)
    
    print(f"   📊 Estatísticas:")
    print(f"      - Total de interações: {stats['total_interactions']}")
    print(f"      - Tokens estimados: {stats['total_tokens']}")
    print(f"      - Entidades ativas: {stats['active_entities']}")
    print(f"      - Entidades relevantes: {stats['relevant_entities']}")
    
    # Teste 7: Resumo da sessão
    print(f"\n🔄 Teste 7: Resumo da sessão")
    
    summary = manager.get_session_summary(session_id)
    print(f"   📋 Resumo: {summary}")
    
    # Teste 8: Otimização (se necessário)
    print(f"\n🔄 Teste 8: Teste de otimização")
    
    # Adicionar mais entradas para forçar otimização
    for i in range(15):
        test_input = f"Comando de teste {i}: analisar arquivo_{i}.py"
        manager.process_user_input(test_input, session_id)
        manager.add_agent_response(f"Análise {i} concluída", session_id)
    
    # Verificar se otimização foi aplicada
    final_context = manager.get_conversation_context(session_id)
    final_stats = manager.get_conversation_statistics(session_id)
    
    print(f"   📈 Após adicionar mais entradas:")
    print(f"      - Interações totais: {final_stats['total_interactions']}")
    print(f"      - Entradas no histórico: {final_stats['history_entries']}")
    print(f"      - Tokens estimados: {final_stats['total_tokens']}")
    
    if final_stats['history_entries'] < final_stats['total_interactions']:
        print(f"   ✅ Otimização automática aplicada!")
        print(f"      - Compressão: {final_stats['total_interactions']} → {final_stats['history_entries']} entradas")
    
    # Teste 9: Exportação
    print(f"\n🔄 Teste 9: Exportação da conversa")
    
    exported = manager.export_conversation(session_id)
    if exported:
        print(f"   ✅ Conversa exportada com sucesso")
        print(f"      - Entradas exportadas: {len(exported['history'])}")
        print(f"      - Entidades exportadas: {len(exported['entities'])}")
    
    print(f"\n🎉 Todos os testes concluídos com sucesso!")
    
    # Estatísticas finais
    print(f"\n📊 Estatísticas finais do sistema:")
    general_stats = manager.get_conversation_statistics()
    print(f"   - Total de sessões: {general_stats['total_sessions']}")
    print(f"   - Sessões ativas: {general_stats['active_sessions_count']}")
    print(f"   - Total de entradas: {general_stats['total_entries']}")
    print(f"   - Total de tokens: {general_stats['total_tokens']}")

if __name__ == "__main__":
    test_conversation_system()