"""
Sistema integrado de consolidação de documentos fragmentados.

Este módulo integra os algoritmos de clustering, métricas de coerência e
recomendações de merge para fornecer uma solução completa de consolidação
de documentos fragmentados.
"""

import logging
from typing import List, Tuple, Dict, Any, Optional
from dataclasses import dataclass
from pathlib import Path
from datetime import datetime

from .models import DocumentInfo
from .document_clustering import DocumentClusteringEngine, ClusteringResult
from .coherence_metrics import CoherenceMetricsEngine, DocumentCoherenceAnalysis
from .merge_recommendations import MergeRecommendationEngine, MergeRecommendationResult

@dataclass
class ConsolidationAnalysisResult:
    """Resultado completo da análise de consolidação de documentos."""
    clustering_result: ClusteringResult
    coherence_analysis: DocumentCoherenceAnalysis
    merge_recommendations: MergeRecommendationResult
    overall_assessment: Dict[str, Any]
    implementation_priority: str  # "high", "medium", "low"
    estimated_impact: Dict[str, float]

class DocumentConsolidationSystem:
    """Sistema principal para consolidação de documentos fragmentados."""
    
    def __init__(self, consolidation_threshold: float = 0.6):
        """
        Inicializa o sistema de consolidação.
        
        Args:
            consolidation_threshold: Threshold para recomendações de consolidação (padrão 60%)
        """
        self.consolidation_threshold = consolidation_threshold
        self.logger = logging.getLogger(__name__)
        
        # Inicializar engines
        self.clustering_engine = DocumentClusteringEngine()
        self.coherence_engine = CoherenceMetricsEngine()
        self.recommendation_engine = MergeRecommendationEngine(consolidation_threshold)
    
    def analyze_documents(self, documents: List[Tuple[DocumentInfo, str]], 
                         clustering_method: str = "auto") -> ConsolidationAnalysisResult:
        """
        Executa análise completa de consolidação de documentos.
        
        Args:
            documents: Lista de tuplas (DocumentInfo, conteúdo)
            clustering_method: Método de clustering ("kmeans", "hierarchical", "topic", "auto")
            
        Returns:
            ConsolidationAnalysisResult com análise completa
        """
        self.logger.info(f"Iniciando análise de consolidação para {len(documents)} documentos")
        
        # 1. Executar clustering de documentos
        self.logger.info("Executando clustering de documentos...")
        clustering_result = self.clustering_engine.cluster_documents(documents, clustering_method)
        
        # 2. Calcular métricas de coerência
        self.logger.info("Calculando métricas de coerência...")
        coherence_analysis = self.coherence_engine.calculate_coherence(documents, clustering_result)
        
        # 3. Gerar recomendações de merge
        self.logger.info("Gerando recomendações de merge...")
        merge_recommendations = self.recommendation_engine.generate_recommendations(
            documents, clustering_result, coherence_analysis
        )
        
        # 4. Avaliar situação geral
        overall_assessment = self._assess_overall_situation(
            clustering_result, coherence_analysis, merge_recommendations
        )
        
        # 5. Determinar prioridade de implementação
        implementation_priority = self._determine_implementation_priority(
            coherence_analysis, merge_recommendations
        )
        
        # 6. Estimar impacto geral
        estimated_impact = self._estimate_overall_impact(
            clustering_result, coherence_analysis, merge_recommendations
        )
        
        result = ConsolidationAnalysisResult(
            clustering_result=clustering_result,
            coherence_analysis=coherence_analysis,
            merge_recommendations=merge_recommendations,
            overall_assessment=overall_assessment,
            implementation_priority=implementation_priority,
            estimated_impact=estimated_impact
        )
        
        self.logger.info(f"Análise concluída. Prioridade: {implementation_priority}")
        return result
    
    def _assess_overall_situation(self, clustering_result: ClusteringResult,
                                 coherence_analysis: DocumentCoherenceAnalysis,
                                 merge_recommendations: MergeRecommendationResult) -> Dict[str, Any]:
        """Avalia a situação geral dos documentos."""
        assessment = {
            "fragmentation_level": "unknown",
            "coherence_level": "unknown",
            "consolidation_potential": "unknown",
            "main_issues": [],
            "key_metrics": {},
            "recommendations_summary": {}
        }
        
        # Avaliar nível de fragmentação
        if clustering_result.clusters:
            singleton_clusters = len([c for c in clustering_result.clusters if len(c.documents) == 1])
            fragmentation_ratio = singleton_clusters / len(clustering_result.clusters)
            
            if fragmentation_ratio > 0.6:
                assessment["fragmentation_level"] = "high"
                assessment["main_issues"].append("Alta fragmentação de documentos")
            elif fragmentation_ratio > 0.3:
                assessment["fragmentation_level"] = "medium"
                assessment["main_issues"].append("Fragmentação moderada de documentos")
            else:
                assessment["fragmentation_level"] = "low"
        
        # Avaliar nível de coerência
        coherence_score = coherence_analysis.coherence_score.overall_coherence
        if coherence_score < 0.4:
            assessment["coherence_level"] = "low"
            assessment["main_issues"].append("Baixa coerência informacional")
        elif coherence_score < 0.7:
            assessment["coherence_level"] = "medium"
        else:
            assessment["coherence_level"] = "high"
        
        # Avaliar potencial de consolidação
        high_priority_recs = len(merge_recommendations.high_priority_merges)
        total_recs = len(merge_recommendations.recommendations)
        
        if high_priority_recs >= 3 or (total_recs > 0 and high_priority_recs / total_recs > 0.5):
            assessment["consolidation_potential"] = "high"
        elif high_priority_recs >= 1 or total_recs >= 3:
            assessment["consolidation_potential"] = "medium"
        else:
            assessment["consolidation_potential"] = "low"
        
        # Métricas-chave
        assessment["key_metrics"] = {
            "total_documents": len(coherence_analysis.documents),
            "total_clusters": len(clustering_result.clusters),
            "coherence_score": coherence_score,
            "fragmentation_ratio": fragmentation_ratio if clustering_result.clusters else 0,
            "high_priority_recommendations": high_priority_recs,
            "total_recommendations": total_recs
        }
        
        # Resumo das recomendações
        assessment["recommendations_summary"] = {
            "total": total_recs,
            "high_priority": high_priority_recs,
            "medium_priority": len(merge_recommendations.medium_priority_merges),
            "low_priority": len(merge_recommendations.low_priority_merges),
            "estimated_effort": merge_recommendations.estimated_total_effort
        }
        
        return assessment
    
    def _determine_implementation_priority(self, coherence_analysis: DocumentCoherenceAnalysis,
                                         merge_recommendations: MergeRecommendationResult) -> str:
        """Determina a prioridade de implementação das consolidações."""
        # Fatores para determinar prioridade
        coherence_score = coherence_analysis.coherence_score.overall_coherence
        maintenance_burden = coherence_analysis.coherence_score.maintenance_burden
        high_priority_recs = len(merge_recommendations.high_priority_merges)
        
        # Calcular score de prioridade
        priority_score = 0.0
        
        # Baixa coerência aumenta prioridade
        if coherence_score < 0.4:
            priority_score += 0.4
        elif coherence_score < 0.6:
            priority_score += 0.2
        
        # Alto burden de manutenção aumenta prioridade
        if maintenance_burden > 0.7:
            priority_score += 0.3
        elif maintenance_burden > 0.5:
            priority_score += 0.2
        
        # Muitas recomendações de alta prioridade aumentam prioridade
        if high_priority_recs >= 5:
            priority_score += 0.3
        elif high_priority_recs >= 2:
            priority_score += 0.2
        elif high_priority_recs >= 1:
            priority_score += 0.1
        
        # Determinar prioridade final
        if priority_score >= 0.7:
            return "high"
        elif priority_score >= 0.4:
            return "medium"
        else:
            return "low"
    
    def _estimate_overall_impact(self, clustering_result: ClusteringResult,
                               coherence_analysis: DocumentCoherenceAnalysis,
                               merge_recommendations: MergeRecommendationResult) -> Dict[str, float]:
        """Estima o impacto geral das consolidações propostas."""
        impact = {
            "documentation_quality_improvement": 0.0,
            "maintenance_effort_reduction": 0.0,
            "user_experience_enhancement": 0.0,
            "technical_debt_reduction": 0.0,
            "fragmentation_reduction": 0.0
        }
        
        if not merge_recommendations.recommendations:
            return impact
        
        # Calcular impactos baseados nas recomendações
        total_weight = 0.0
        
        for rec in merge_recommendations.recommendations:
            weight = rec.priority_score
            total_weight += weight
            
            if rec.impact_analysis:
                impact_data = rec.impact_analysis
                impact["maintenance_effort_reduction"] += impact_data.get("maintenance_improvement", 0) * weight
                impact["user_experience_enhancement"] += impact_data.get("user_experience_impact", 0) * weight
                impact["technical_debt_reduction"] += impact_data.get("technical_debt_reduction", 0) * weight
        
        # Normalizar pelos pesos
        if total_weight > 0:
            for key in ["maintenance_effort_reduction", "user_experience_enhancement", "technical_debt_reduction"]:
                impact[key] /= total_weight
        
        # Calcular melhoria na qualidade da documentação
        current_coherence = coherence_analysis.coherence_score.overall_coherence
        potential_improvement = min(0.3, (1.0 - current_coherence) * 0.5)  # Estimativa conservadora
        impact["documentation_quality_improvement"] = potential_improvement
        
        # Calcular redução de fragmentação
        if clustering_result.clusters:
            current_fragmentation = len([c for c in clustering_result.clusters if len(c.documents) == 1]) / len(clustering_result.clusters)
            docs_to_consolidate = sum(len(rec.source_documents) for rec in merge_recommendations.recommendations)
            total_docs = len(coherence_analysis.documents)
            
            if total_docs > 0:
                fragmentation_reduction = min(0.5, docs_to_consolidate / total_docs)
                impact["fragmentation_reduction"] = fragmentation_reduction
        
        return impact
    
    def generate_comprehensive_report(self, result: ConsolidationAnalysisResult) -> str:
        """Gera um relatório abrangente da análise de consolidação."""
        from .document_clustering import create_clustering_report
        from .coherence_metrics import create_coherence_report
        from .merge_recommendations import create_merge_recommendations_report
        
        report_lines = []
        
        # Cabeçalho
        report_lines.append("# Relatório Abrangente de Consolidação de Documentos")
        report_lines.append("")
        report_lines.append(f"**Data da análise:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"**Prioridade de implementação:** {result.implementation_priority.upper()}")
        report_lines.append("")
        
        # Resumo executivo
        report_lines.append("## Resumo Executivo")
        report_lines.append("")
        
        assessment = result.overall_assessment
        report_lines.append(f"- **Nível de fragmentação:** {assessment['fragmentation_level']}")
        report_lines.append(f"- **Nível de coerência:** {assessment['coherence_level']}")
        report_lines.append(f"- **Potencial de consolidação:** {assessment['consolidation_potential']}")
        report_lines.append("")
        
        # Métricas-chave
        metrics = assessment["key_metrics"]
        report_lines.append("### Métricas-Chave")
        report_lines.append(f"- Total de documentos: {metrics['total_documents']}")
        report_lines.append(f"- Total de clusters: {metrics['total_clusters']}")
        report_lines.append(f"- Score de coerência: {metrics['coherence_score']:.3f}")
        report_lines.append(f"- Taxa de fragmentação: {metrics['fragmentation_ratio']:.2f}")
        report_lines.append(f"- Recomendações de alta prioridade: {metrics['high_priority_recommendations']}")
        report_lines.append("")
        
        # Impacto estimado
        report_lines.append("### Impacto Estimado das Consolidações")
        report_lines.append("")
        for impact_type, value in result.estimated_impact.items():
            impact_name = impact_type.replace('_', ' ').title()
            report_lines.append(f"- **{impact_name}:** {value:.2f}")
        report_lines.append("")
        
        # Principais problemas identificados
        if assessment["main_issues"]:
            report_lines.append("### Principais Problemas Identificados")
            report_lines.append("")
            for issue in assessment["main_issues"]:
                report_lines.append(f"- {issue}")
            report_lines.append("")
        
        # Separador
        report_lines.append("---")
        report_lines.append("")
        
        # Relatórios detalhados
        report_lines.append("# Análises Detalhadas")
        report_lines.append("")
        
        # Relatório de clustering
        clustering_analysis = result.clustering_result.analysis_metadata.get('combined_methods', [])
        if clustering_analysis:
            relationship_analysis = self.clustering_engine.analyze_cluster_relationships(result.clustering_result)
            clustering_report = create_clustering_report(result.clustering_result, relationship_analysis)
            report_lines.append(clustering_report)
            report_lines.append("")
            report_lines.append("---")
            report_lines.append("")
        
        # Relatório de coerência
        coherence_report = create_coherence_report(result.coherence_analysis)
        report_lines.append(coherence_report)
        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")
        
        # Relatório de recomendações
        recommendations_report = create_merge_recommendations_report(result.merge_recommendations)
        report_lines.append(recommendations_report)
        
        return "\n".join(report_lines)

# Função de conveniência para análise rápida
def analyze_document_consolidation(documents: List[Tuple[DocumentInfo, str]], 
                                 consolidation_threshold: float = 0.6,
                                 clustering_method: str = "auto") -> ConsolidationAnalysisResult:
    """
    Função de conveniência para executar análise completa de consolidação.
    
    Args:
        documents: Lista de tuplas (DocumentInfo, conteúdo)
        consolidation_threshold: Threshold para consolidação (padrão 60%)
        clustering_method: Método de clustering a usar
        
    Returns:
        ConsolidationAnalysisResult com análise completa
    """
    system = DocumentConsolidationSystem(consolidation_threshold)
    return system.analyze_documents(documents, clustering_method)