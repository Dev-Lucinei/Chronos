import logging
from datetime import datetime
from typing import List, Tuple, Optional

from .models import (
    ConversationContext, ConversationConfig, OptimizationPlan, 
    OptimizationResult, HistoryEntry
)
from .summary_factory import SummaryEntryFactory

class HistoryOptimizationService:
    """
    Serviço responsável pela otimização do histórico de conversas.
    Gerencia compressão, sumarização e limpeza de entradas antigas.
    """
    
    def __init__(self, config: ConversationConfig, summary_factory: Optional[SummaryEntryFactory] = None):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.summary_factory = summary_factory or SummaryEntryFactory()
        
    def should_optimize(self, context: ConversationContext) -> bool:
        """Determina se o histórico precisa ser otimizado."""
        if not self.config.auto_optimize_history:
            return False
        
        # Verificar limite de entradas
        if len(context.recent_history) >= self.config.max_history_entries:
            return True
        
        # Verificar limite de tokens
        if context.estimate_total_tokens() >= self.config.token_limit:
            return True
        
        # Verificar número de interações
        if context.total_interactions >= self.config.summarize_after_interactions:
            return True
        
        return False
        
    def optimize_history(self, context: ConversationContext) -> OptimizationResult:
        """
        Executa a otimização do histórico no contexto fornecido.
        
        Args:
            context: Contexto da conversa a ser otimizado
            
        Returns:
            Resultado da otimização com métricas
        """
        start_time = datetime.now()
        
        # Métricas antes da otimização
        entries_before = len(context.recent_history)
        tokens_before = context.estimate_total_tokens()
        
        # Criar plano de otimização
        plan = self._create_optimization_plan(context)
        
        # Aplicar otimização
        optimized_entries, summaries_created = self._apply_optimization_plan(context, plan)
        
        # Atualizar contexto
        context.recent_history = optimized_entries
        
        # Métricas após otimização
        entries_after = len(context.recent_history)
        tokens_after = context.estimate_total_tokens()
        entities_preserved = len(context.current_entities) if context.current_entities else 0
        
        # Calcular tempo de execução
        optimization_time = (datetime.now() - start_time).total_seconds()
        
        # Criar resultado
        result = OptimizationResult(
            entries_before=entries_before,
            entries_after=entries_after,
            tokens_before=tokens_before,
            tokens_after=tokens_after,
            summaries_created=summaries_created,
            entities_preserved=entities_preserved,
            optimization_time=optimization_time,
            strategy_used=plan.compression_strategy
        )
        
        self.logger.info(f"Otimização concluída para {context.session_id}: {result.get_summary()}")
        
        return result

    def _create_optimization_plan(self, context: ConversationContext) -> OptimizationPlan:
        """Cria plano de otimização baseado no estado atual."""
        current_tokens = context.estimate_total_tokens()
        target_tokens = int(self.config.token_limit * 0.7)  # 70% do limite
        
        # Determinar estratégia baseada na pressão de tokens
        if current_tokens > self.config.token_limit * 1.5:
            strategy = "aggressive"
            keep_recent = max(5, self.config.preserve_recent_count // 2)
        elif current_tokens > self.config.token_limit:
            strategy = "intelligent"
            keep_recent = self.config.preserve_recent_count
        else:
            strategy = "conservative"
            keep_recent = min(20, self.config.preserve_recent_count * 2)
        
        return OptimizationPlan(
            keep_recent=keep_recent,
            summarize_older=True,
            preserve_entities=True,
            target_token_count=target_tokens,
            compression_strategy=strategy
        )
    
    def _apply_optimization_plan(self, context: ConversationContext, 
                                plan: OptimizationPlan) -> Tuple[List[HistoryEntry], int]:
        """
        Aplica o plano de otimização ao contexto.
        
        Returns:
            Tupla com (entradas_otimizadas, número_de_resumos_criados)
        """
        entries = context.recent_history
        
        if len(entries) <= plan.keep_recent:
            return entries, 0
        
        # Separar entradas recentes das antigas
        recent_entries = entries[-plan.keep_recent:]
        older_entries = entries[:-plan.keep_recent]
        
        # Preservar entradas importantes das antigas
        preserved_entries = []
        entries_to_summarize = []
        
        for entry in older_entries:
            if plan.should_preserve_entry(entry):
                preserved_entries.append(entry)
            else:
                entries_to_summarize.append(entry)
        
        summaries_created = 0
        
        # Criar resumo das entradas antigas se necessário
        if entries_to_summarize and plan.summarize_older:
            summary_entry = self.summary_factory.create_summary_entry(
                entries_to_summarize, context.session_id
            )
            preserved_entries.insert(0, summary_entry)  # Adicionar no início
            summaries_created = 1
        
        # Combinar entradas preservadas + recentes
        optimized_entries = preserved_entries + recent_entries
        
        return optimized_entries, summaries_created
