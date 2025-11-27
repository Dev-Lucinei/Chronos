from datetime import datetime
from typing import List, Set
from .models import HistoryEntry

class SummaryEntryFactory:
    """
    Responsável por criar entradas de resumo a partir de histórico de conversas.
    """
    
    def create_summary_entry(self, entries: List[HistoryEntry], session_id: str) -> HistoryEntry:
        """
        Cria uma entrada de resumo para um conjunto de entradas.
        
        Args:
            entries: Lista de entradas para resumir
            session_id: ID da sessão
            
        Returns:
            Entrada de histórico contendo o resumo
        """
        if not entries:
            return HistoryEntry(content="[Resumo vazio]", session_id=session_id)
        
        # Extrair informações importantes
        important_points = []
        entities_mentioned: Set[str] = set()
        tools_used: Set[str] = set()
        
        for entry in entries:
            # Coletar entidades
            if entry.entities:
                for entity in entry.entities:
                    entities_mentioned.add(f"{entity.name} ({entity.type.value})")
            
            # Detectar uso de ferramentas
            if entry.content and "executando ferramenta" in entry.content.lower():
                tool_match = entry.content.lower()
                if "'" in tool_match:
                    try:
                        tool_name = tool_match.split("'")[1]
                        tools_used.add(tool_name)
                    except IndexError:
                        pass
            
            # Preservar entradas importantes
            if entry.importance_score >= 0.7:
                # Truncar conteúdo muito longo para o resumo
                content_preview = entry.content[:100] + "..." if len(entry.content) > 100 else entry.content
                important_points.append(content_preview)
        
        # Construir resumo
        summary_parts = []
        
        if tools_used:
            summary_parts.append(f"Ferramentas utilizadas: {', '.join(sorted(tools_used))}")
        
        if entities_mentioned:
            entities_list = sorted(list(entities_mentioned))[:5]  # Limitar a 5
            summary_parts.append(f"Contexto: {', '.join(entities_list)}")
        
        if important_points:
            summary_parts.append("Pontos importantes:")
            summary_parts.extend(important_points[:3])  # Máximo 3 pontos
        
        # Informações sobre o período
        start_time = entries[0].timestamp
        end_time = entries[-1].timestamp
        duration = end_time - start_time
        
        summary_parts.insert(0, f"[RESUMO: {len(entries)} interações em {duration}]")
        
        summary_content = "\n".join(summary_parts)
        
        # Criar entrada de resumo
        summary_entry = HistoryEntry(
            content=summary_content,
            role="system",
            session_id=session_id,
            importance_score=0.6,
            metadata={
                "type": "summary",
                "original_entries": len(entries),
                "summary_created": datetime.now().isoformat(),
                "entities_count": len(entities_mentioned),
                "tools_count": len(tools_used)
            }
        )
        
        return summary_entry
