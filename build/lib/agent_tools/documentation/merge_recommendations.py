"""
Sistema de geração de recomendações de merge com análise de impacto.

Este módulo implementa algoritmos para criar sistema de scoring para priorizar
consolidações, implementar estimativa de esforço e impacto para merges propostos,
e desenvolver estruturas de documentos unificados otimizadas.
"""

import logging
from typing import List, Dict, Tuple, Optional, Any, Set
from dataclasses import dataclass, field
from collections import defaultdict
from pathlib import Path
import json
from datetime import datetime

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    # Criar substitutos básicos para numpy
    class np:
        @staticmethod
        def mean(arr):
            return sum(arr) / len(arr) if arr else 0
        
        @staticmethod
        def var(arr):
            if not arr:
                return 0
            mean_val = sum(arr) / len(arr)
            return sum((x - mean_val) ** 2 for x in arr) / len(arr)

from .models import DocumentInfo
from .document_clustering import DocumentCluster, ClusteringResult
from .coherence_metrics import DocumentCoherenceAnalysis, CoherenceScore

@dataclass
class MergeRecommendation:
    """Representa uma recomendação de merge entre documentos."""
    recommendation_id: str
    source_documents: List[DocumentInfo]
    target_document_path: str
    merge_type: str  # "consolidation", "restructure", "split"
    priority_score: float
    confidence_score: float
    estimated_effort: str  # "low", "medium", "high"
    impact_analysis: Dict[str, Any] = field(default_factory=dict)
    benefits: List[str] = field(default_factory=list)
    risks: List[str] = field(default_factory=list)
    implementation_steps: List[str] = field(default_factory=list)
    unified_structure: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ImpactAnalysis:
    """Análise de impacto de uma recomendação de merge."""
    affected_documents: List[str]
    broken_links_risk: float
    content_loss_risk: float
    maintenance_improvement: float
    user_experience_impact: float
    technical_debt_reduction: float
    overall_impact_score: float = 0.0
    
    def calculate_overall_impact(self) -> float:
        """Calcula o score geral de impacto."""
        # Fatores positivos
        positive_impact = (
            self.maintenance_improvement * 0.4 +
            self.user_experience_impact * 0.3 +
            self.technical_debt_reduction * 0.3
        )
        
        # Fatores de risco (negativos)
        risk_impact = (
            self.broken_links_risk * 0.6 +
            self.content_loss_risk * 0.4
        )
        
        # Score final (positivo - riscos)
        self.overall_impact_score = max(0.0, min(1.0, positive_impact - risk_impact))
        return self.overall_impact_score

@dataclass
class MergeRecommendationResult:
    """Resultado completo das recomendações de merge."""
    recommendations: List[MergeRecommendation]
    total_documents_analyzed: int
    high_priority_merges: List[MergeRecommendation] = field(default_factory=list)
    medium_priority_merges: List[MergeRecommendation] = field(default_factory=list)
    low_priority_merges: List[MergeRecommendation] = field(default_factory=list)
    implementation_roadmap: Dict[str, List[str]] = field(default_factory=dict)
    estimated_total_effort: str = "unknown"
    expected_benefits: Dict[str, float] = field(default_factory=dict)

class MergeRecommendationEngine:
    """Engine principal para geração de recomendações de merge."""
    
    def __init__(self, consolidation_threshold: float = 0.6):
        """
        Inicializa o engine de recomendações de merge.
        
        Args:
            consolidation_threshold: Threshold mínimo para recomendar consolidação (padrão 60%)
        """
        self.consolidation_threshold = consolidation_threshold
        self.logger = logging.getLogger(__name__)
        
        # Pesos para cálculo de priority score
        self.priority_weights = {
            'coherence_score': 0.25,
            'maintenance_burden': 0.25,
            'fragmentation_penalty': 0.20,
            'size_similarity': 0.15,
            'topic_overlap': 0.15
        }
    
    def generate_recommendations(self, 
                               documents: List[Tuple[DocumentInfo, str]],
                               clustering_result: ClusteringResult,
                               coherence_analysis: DocumentCoherenceAnalysis) -> MergeRecommendationResult:
        """
        Gera recomendações de merge baseadas em análises de clustering e coerência.
        
        Args:
            documents: Lista de tuplas (DocumentInfo, conteúdo)
            clustering_result: Resultado do clustering de documentos
            coherence_analysis: Análise de coerência informacional
            
        Returns:
            MergeRecommendationResult com todas as recomendações
        """
        recommendations = []
        doc_contents_map = {doc.path: content for doc, content in documents}
        
        # 1. Recomendações baseadas em clusters
        cluster_recommendations = self._generate_cluster_based_recommendations(
            clustering_result, doc_contents_map
        )
        recommendations.extend(cluster_recommendations)
        
        # 2. Recomendações baseadas em coerência
        coherence_recommendations = self._generate_coherence_based_recommendations(
            coherence_analysis, doc_contents_map
        )
        recommendations.extend(coherence_recommendations)
        
        # 3. Recomendações baseadas em fragmentação
        fragmentation_recommendations = self._generate_fragmentation_based_recommendations(
            documents, clustering_result
        )
        recommendations.extend(fragmentation_recommendations)
        
        # 4. Calcular scores e prioridades
        for rec in recommendations:
            rec.priority_score = self._calculate_priority_score(rec, coherence_analysis)
            rec.confidence_score = self._calculate_confidence_score(rec)
            rec.impact_analysis = self._analyze_impact(rec, documents)
        
        # 5. Filtrar e ordenar recomendações
        filtered_recommendations = self._filter_recommendations(recommendations)
        sorted_recommendations = sorted(filtered_recommendations, 
                                      key=lambda x: x.priority_score, reverse=True)
        
        # 6. Categorizar por prioridade
        result = self._categorize_recommendations(sorted_recommendations)
        result.total_documents_analyzed = len(documents)
        
        # 7. Gerar roadmap de implementação
        result.implementation_roadmap = self._generate_implementation_roadmap(result)
        
        # 8. Calcular benefícios esperados
        result.expected_benefits = self._calculate_expected_benefits(result)
        
        return result
    
    def _generate_cluster_based_recommendations(self, 
                                              clustering_result: ClusteringResult,
                                              doc_contents_map: Dict[str, str]) -> List[MergeRecommendation]:
        """Gera recomendações baseadas nos resultados de clustering."""
        recommendations = []
        
        for cluster in clustering_result.clusters:
            if len(cluster.documents) <= 1:
                continue
            
            # Verificar se o cluster é candidato a consolidação
            if cluster.coherence_score >= self.consolidation_threshold:
                # Encontrar o melhor documento como target
                target_doc = self._select_target_document(cluster.documents, doc_contents_map)
                source_docs = [doc for doc in cluster.documents if doc.path != target_doc.path]
                
                if source_docs:
                    rec_id = f"cluster_{cluster.cluster_id}_consolidation"
                    
                    recommendation = MergeRecommendation(
                        recommendation_id=rec_id,
                        source_documents=source_docs,
                        target_document_path=target_doc.path,
                        merge_type="consolidation",
                        priority_score=0.0,  # Será calculado depois
                        confidence_score=cluster.coherence_score,
                        estimated_effort=self._estimate_effort(len(source_docs)),
                        benefits=[
                            f"Consolidar {len(source_docs)} documentos relacionados",
                            f"Melhorar coerência de tópicos: {', '.join(cluster.centroid_terms[:3])}",
                            "Reduzir fragmentação de documentação"
                        ],
                        unified_structure=self._design_unified_structure(cluster, doc_contents_map)
                    )
                    
                    recommendations.append(recommendation)
        
        return recommendations
    
    def _generate_coherence_based_recommendations(self,
                                                coherence_analysis: DocumentCoherenceAnalysis,
                                                doc_contents_map: Dict[str, str]) -> List[MergeRecommendation]:
        """Gera recomendações baseadas na análise de coerência."""
        recommendations = []
        
        # Recomendações baseadas em grupos de audiência
        for audience, doc_paths in coherence_analysis.audience_groups.items():
            if len(doc_paths) > 3:  # Muitos documentos para a mesma audiência
                # Sugerir consolidação por audiência
                docs = [doc for doc in coherence_analysis.documents if doc.path in doc_paths]
                target_doc = self._select_target_document(docs, doc_contents_map)
                source_docs = [doc for doc in docs if doc.path != target_doc.path]
                
                rec_id = f"audience_{audience}_consolidation"
                
                recommendation = MergeRecommendation(
                    recommendation_id=rec_id,
                    source_documents=source_docs,
                    target_document_path=target_doc.path,
                    merge_type="consolidation",
                    priority_score=0.0,
                    confidence_score=coherence_analysis.coherence_score.audience_similarity,
                    estimated_effort=self._estimate_effort(len(source_docs)),
                    benefits=[
                        f"Consolidar documentação para audiência: {audience}",
                        "Melhorar experiência do usuário",
                        "Reduzir duplicação de informações"
                    ]
                )
                
                recommendations.append(recommendation)
        
        # Recomendações baseadas em categorias de propósito
        for purpose, doc_paths in coherence_analysis.purpose_categories.items():
            if len(doc_paths) > 2:  # Múltiplos documentos com mesmo propósito
                docs = [doc for doc in coherence_analysis.documents if doc.path in doc_paths]
                
                # Verificar se faz sentido consolidar
                if self._should_consolidate_by_purpose(purpose, docs, doc_contents_map):
                    target_doc = self._select_target_document(docs, doc_contents_map)
                    source_docs = [doc for doc in docs if doc.path != target_doc.path]
                    
                    rec_id = f"purpose_{purpose}_consolidation"
                    
                    recommendation = MergeRecommendation(
                        recommendation_id=rec_id,
                        source_documents=source_docs,
                        target_document_path=target_doc.path,
                        merge_type="consolidation",
                        priority_score=0.0,
                        confidence_score=coherence_analysis.coherence_score.purpose_alignment,
                        estimated_effort=self._estimate_effort(len(source_docs)),
                        benefits=[
                            f"Consolidar documentos de {purpose}",
                            "Melhorar organização funcional",
                            "Facilitar manutenção"
                        ]
                    )
                    
                    recommendations.append(recommendation)
        
        return recommendations
    
    def _generate_fragmentation_based_recommendations(self,
                                                    documents: List[Tuple[DocumentInfo, str]],
                                                    clustering_result: ClusteringResult) -> List[MergeRecommendation]:
        """Gera recomendações baseadas na análise de fragmentação."""
        recommendations = []
        
        # Identificar documentos isolados (singleton clusters)
        singleton_docs = []
        for cluster in clustering_result.clusters:
            if len(cluster.documents) == 1:
                singleton_docs.extend(cluster.documents)
        
        if len(singleton_docs) >= 3:  # Se há muitos documentos isolados
            # Agrupar por diretório
            docs_by_dir = defaultdict(list)
            for doc in singleton_docs:
                dir_path = str(Path(doc.path).parent)
                docs_by_dir[dir_path].append(doc)
            
            # Sugerir consolidação por diretório
            for dir_path, docs in docs_by_dir.items():
                if len(docs) >= 2:
                    target_doc = self._select_target_document(docs, 
                                                            {doc.path: content for doc, content in documents})
                    source_docs = [doc for doc in docs if doc.path != target_doc.path]
                    
                    rec_id = f"fragmentation_{dir_path.replace('/', '_')}_consolidation"
                    
                    recommendation = MergeRecommendation(
                        recommendation_id=rec_id,
                        source_documents=source_docs,
                        target_document_path=target_doc.path,
                        merge_type="consolidation",
                        priority_score=0.0,
                        confidence_score=0.7,  # Confiança moderada para fragmentação
                        estimated_effort=self._estimate_effort(len(source_docs)),
                        benefits=[
                            "Reduzir fragmentação de documentos",
                            f"Consolidar documentos em {dir_path}",
                            "Melhorar navegabilidade"
                        ],
                        risks=[
                            "Possível perda de contexto específico",
                            "Necessidade de reestruturação de links"
                        ]
                    )
                    
                    recommendations.append(recommendation)
        
        return recommendations
    
    def _select_target_document(self, documents: List[DocumentInfo], 
                               doc_contents_map: Dict[str, str]) -> DocumentInfo:
        """Seleciona o melhor documento como target para merge."""
        if len(documents) == 1:
            return documents[0]
        
        # Critérios para seleção:
        # 1. Maior tamanho (mais conteúdo)
        # 2. Nome mais genérico
        # 3. Localização mais central
        
        scores = []
        for doc in documents:
            score = 0.0
            
            # Critério 1: Tamanho do conteúdo
            content = doc_contents_map.get(doc.path, "")
            size_score = len(content) / 10000  # Normalizar por 10k caracteres
            score += min(1.0, size_score) * 0.4
            
            # Critério 2: Nome genérico (menos específico é melhor)
            filename = Path(doc.path).stem.lower()
            generic_terms = ['index', 'main', 'overview', 'readme', 'introduction', 'guide']
            if any(term in filename for term in generic_terms):
                score += 0.3
            
            # Critério 3: Profundidade do diretório (menos profundo é melhor)
            depth = len(Path(doc.path).parts)
            depth_score = max(0.0, 1.0 - (depth - 1) / 10)  # Normalizar profundidade
            score += depth_score * 0.3
            
            scores.append((doc, score))
        
        # Retornar documento com maior score
        return max(scores, key=lambda x: x[1])[0]
    
    def _should_consolidate_by_purpose(self, purpose: str, documents: List[DocumentInfo],
                                     doc_contents_map: Dict[str, str]) -> bool:
        """Determina se documentos devem ser consolidados baseado no propósito."""
        # Alguns propósitos são mais adequados para consolidação
        consolidation_friendly_purposes = ['tutorial', 'guide', 'reference', 'documentation']
        
        if purpose not in consolidation_friendly_purposes:
            return False
        
        # Verificar se os documentos são pequenos o suficiente para consolidação
        total_size = sum(len(doc_contents_map.get(doc.path, "")) for doc in documents)
        
        # Não consolidar se o resultado seria muito grande (>50k caracteres)
        return total_size < 50000
    
    def _calculate_priority_score(self, recommendation: MergeRecommendation,
                                coherence_analysis: DocumentCoherenceAnalysis) -> float:
        """Calcula o score de prioridade para uma recomendação."""
        score_components = {}
        
        # Componente 1: Score de coerência
        score_components['coherence_score'] = recommendation.confidence_score
        
        # Componente 2: Burden de manutenção
        maintenance_burden = coherence_analysis.coherence_score.maintenance_burden
        score_components['maintenance_burden'] = maintenance_burden
        
        # Componente 3: Penalidade por fragmentação
        fragmentation_penalty = coherence_analysis.coherence_score.fragmentation_penalty
        score_components['fragmentation_penalty'] = fragmentation_penalty
        
        # Componente 4: Similaridade de tamanho (documentos de tamanho similar são mais fáceis de consolidar)
        sizes = [getattr(doc, 'size', 1000) for doc in recommendation.source_documents]
        if sizes:
            size_variance = np.var(sizes) / (np.mean(sizes) ** 2) if np.mean(sizes) > 0 else 1.0
            score_components['size_similarity'] = max(0.0, 1.0 - size_variance)
        else:
            score_components['size_similarity'] = 0.5
        
        # Componente 5: Sobreposição de tópicos (estimativa)
        score_components['topic_overlap'] = min(1.0, len(recommendation.source_documents) / 5.0)
        
        # Calcular score final ponderado
        final_score = sum(
            score_components[component] * self.priority_weights[component]
            for component in score_components
        )
        
        return max(0.0, min(1.0, final_score))
    
    def _calculate_confidence_score(self, recommendation: MergeRecommendation) -> float:
        """Calcula o score de confiança para uma recomendação."""
        confidence_factors = []
        
        # Fator 1: Número de documentos (menos documentos = maior confiança)
        num_docs = len(recommendation.source_documents)
        doc_confidence = max(0.0, 1.0 - (num_docs - 2) / 10.0)
        confidence_factors.append(doc_confidence)
        
        # Fator 2: Tipo de merge (consolidação é mais confiável)
        type_confidence = 0.8 if recommendation.merge_type == "consolidation" else 0.6
        confidence_factors.append(type_confidence)
        
        # Fator 3: Esforço estimado (menor esforço = maior confiança)
        effort_confidence = {
            "low": 0.9,
            "medium": 0.7,
            "high": 0.5
        }.get(recommendation.estimated_effort, 0.5)
        confidence_factors.append(effort_confidence)
        
        return np.mean(confidence_factors)
    
    def _analyze_impact(self, recommendation: MergeRecommendation,
                       documents: List[Tuple[DocumentInfo, str]]) -> Dict[str, Any]:
        """Analisa o impacto de uma recomendação de merge."""
        doc_contents_map = {doc.path: content for doc, content in documents}
        
        # Documentos afetados
        affected_docs = [doc.path for doc in recommendation.source_documents]
        affected_docs.append(recommendation.target_document_path)
        
        # Análise de links quebrados
        broken_links_risk = self._assess_broken_links_risk(recommendation, doc_contents_map)
        
        # Risco de perda de conteúdo
        content_loss_risk = self._assess_content_loss_risk(recommendation, doc_contents_map)
        
        # Melhoria na manutenção
        maintenance_improvement = self._assess_maintenance_improvement(recommendation)
        
        # Impacto na experiência do usuário
        ux_impact = self._assess_user_experience_impact(recommendation)
        
        # Redução de débito técnico
        tech_debt_reduction = self._assess_tech_debt_reduction(recommendation)
        
        # Criar análise de impacto
        impact = ImpactAnalysis(
            affected_documents=affected_docs,
            broken_links_risk=broken_links_risk,
            content_loss_risk=content_loss_risk,
            maintenance_improvement=maintenance_improvement,
            user_experience_impact=ux_impact,
            technical_debt_reduction=tech_debt_reduction
        )
        
        impact.calculate_overall_impact()
        
        return {
            "affected_documents": impact.affected_documents,
            "broken_links_risk": impact.broken_links_risk,
            "content_loss_risk": impact.content_loss_risk,
            "maintenance_improvement": impact.maintenance_improvement,
            "user_experience_impact": impact.user_experience_impact,
            "technical_debt_reduction": impact.technical_debt_reduction,
            "overall_impact_score": impact.overall_impact_score
        }   
 
    def _assess_broken_links_risk(self, recommendation: MergeRecommendation,
                                 doc_contents_map: Dict[str, str]) -> float:
        """Avalia o risco de links quebrados após o merge."""
        risk_score = 0.0
        
        # Contar links internos nos documentos fonte
        total_internal_links = 0
        for doc in recommendation.source_documents:
            content = doc_contents_map.get(doc.path, "")
            # Procurar por links markdown e referências
            import re
            markdown_links = len(re.findall(r'\[.*?\]\(.*?\)', content))
            relative_links = len(re.findall(r'\]\(\./.*?\)', content))
            total_internal_links += markdown_links + relative_links
        
        # Mais links = maior risco
        if total_internal_links > 0:
            risk_score = min(1.0, total_internal_links / 20.0)  # Normalizar por 20 links
        
        return risk_score
    
    def _assess_content_loss_risk(self, recommendation: MergeRecommendation,
                                 doc_contents_map: Dict[str, str]) -> float:
        """Avalia o risco de perda de conteúdo durante o merge."""
        # Risco baseado na diversidade de conteúdo
        contents = [doc_contents_map.get(doc.path, "") for doc in recommendation.source_documents]
        
        if not contents:
            return 0.0
        
        # Calcular diversidade de conteúdo (palavras únicas)
        all_words = set()
        doc_words = []
        
        for content in contents:
            import re
            words = set(re.findall(r'\b\w{3,}\b', content.lower()))
            doc_words.append(words)
            all_words.update(words)
        
        if not all_words:
            return 0.0
        
        # Calcular sobreposição média
        overlaps = []
        for i in range(len(doc_words)):
            for j in range(i + 1, len(doc_words)):
                if doc_words[i] or doc_words[j]:
                    overlap = len(doc_words[i] & doc_words[j]) / len(doc_words[i] | doc_words[j])
                    overlaps.append(overlap)
        
        # Menor sobreposição = maior risco de perda
        avg_overlap = np.mean(overlaps) if overlaps else 1.0
        return max(0.0, 1.0 - avg_overlap)
    
    def _assess_maintenance_improvement(self, recommendation: MergeRecommendation) -> float:
        """Avalia a melhoria na manutenção após o merge."""
        # Melhoria baseada na redução do número de arquivos
        num_source_docs = len(recommendation.source_documents)
        
        # Mais documentos consolidados = maior melhoria
        improvement = min(1.0, num_source_docs / 10.0)  # Normalizar por 10 documentos
        
        # Bonus para tipos específicos de merge
        if recommendation.merge_type == "consolidation":
            improvement *= 1.2
        
        return min(1.0, improvement)
    
    def _assess_user_experience_impact(self, recommendation: MergeRecommendation) -> float:
        """Avalia o impacto na experiência do usuário."""
        # UX melhora com menos fragmentação
        num_docs = len(recommendation.source_documents)
        
        # Consolidar muitos documentos pequenos melhora UX
        ux_improvement = min(1.0, num_docs / 8.0)
        
        # Penalizar se o merge pode criar documentos muito grandes
        if num_docs > 10:
            ux_improvement *= 0.7  # Documentos muito grandes podem prejudicar UX
        
        return ux_improvement
    
    def _assess_tech_debt_reduction(self, recommendation: MergeRecommendation) -> float:
        """Avalia a redução de débito técnico."""
        # Débito técnico reduz com menos arquivos para manter
        num_docs = len(recommendation.source_documents)
        
        # Redução baseada no número de arquivos eliminados
        debt_reduction = min(1.0, (num_docs - 1) / 5.0)  # Normalizar por 5 arquivos
        
        return debt_reduction
    
    def _estimate_effort(self, num_documents: int) -> str:
        """Estima o esforço necessário para o merge."""
        if num_documents <= 2:
            return "low"
        elif num_documents <= 5:
            return "medium"
        else:
            return "high"
    
    def _design_unified_structure(self, cluster: DocumentCluster,
                                 doc_contents_map: Dict[str, str]) -> Dict[str, Any]:
        """Projeta a estrutura unificada para um cluster de documentos."""
        structure = {
            "title": f"Documentação Consolidada - {cluster.centroid_terms[0] if cluster.centroid_terms else 'Tópico'}",
            "sections": [],
            "metadata": {
                "source_documents": [doc.path for doc in cluster.documents],
                "main_topics": cluster.centroid_terms[:5],
                "cluster_type": cluster.cluster_type
            }
        }
        
        # Criar seções baseadas nos documentos originais
        for doc in cluster.documents:
            content = doc_contents_map.get(doc.path, "")
            section = {
                "title": Path(doc.path).stem.replace('_', ' ').replace('-', ' ').title(),
                "source_file": doc.path,
                "estimated_length": len(content),
                "main_topics": self._extract_main_topics_from_content(content)
            }
            structure["sections"].append(section)
        
        # Sugerir ordem das seções
        structure["suggested_order"] = self._suggest_section_order(structure["sections"])
        
        return structure
    
    def _extract_main_topics_from_content(self, content: str) -> List[str]:
        """Extrai tópicos principais de um conteúdo."""
        import re
        
        # Extrair headers markdown
        headers = re.findall(r'^#+\s+(.+)$', content, re.MULTILINE)
        
        # Extrair palavras-chave importantes
        words = re.findall(r'\b[A-Z][a-z]+\b', content)
        word_freq = {}
        for word in words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        # Combinar headers e palavras frequentes
        topics = headers[:3]  # Top 3 headers
        frequent_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:3]
        topics.extend([word for word, _ in frequent_words])
        
        return topics[:5]  # Máximo 5 tópicos
    
    def _suggest_section_order(self, sections: List[Dict[str, Any]]) -> List[str]:
        """Sugere a ordem das seções no documento unificado."""
        # Ordenar por critérios lógicos
        ordered_sections = []
        
        # 1. Seções introdutórias primeiro
        intro_keywords = ['intro', 'overview', 'getting', 'start', 'readme']
        intro_sections = [s for s in sections 
                         if any(keyword in s['title'].lower() for keyword in intro_keywords)]
        ordered_sections.extend([s['source_file'] for s in intro_sections])
        
        # 2. Seções de conteúdo principal
        remaining_sections = [s for s in sections if s not in intro_sections]
        remaining_sections.sort(key=lambda x: x['estimated_length'], reverse=True)
        ordered_sections.extend([s['source_file'] for s in remaining_sections])
        
        return ordered_sections
    
    def _filter_recommendations(self, recommendations: List[MergeRecommendation]) -> List[MergeRecommendation]:
        """Filtra recomendações para remover duplicatas e conflitos."""
        filtered = []
        used_documents = set()
        
        # Ordenar por confidence score para priorizar melhores recomendações
        sorted_recs = sorted(recommendations, key=lambda x: x.confidence_score, reverse=True)
        
        for rec in sorted_recs:
            # Verificar se algum documento já foi usado
            rec_docs = {doc.path for doc in rec.source_documents}
            rec_docs.add(rec.target_document_path)
            
            if not rec_docs & used_documents:  # Sem interseção
                filtered.append(rec)
                used_documents.update(rec_docs)
        
        return filtered
    
    def _categorize_recommendations(self, recommendations: List[MergeRecommendation]) -> MergeRecommendationResult:
        """Categoriza recomendações por prioridade."""
        high_priority = [r for r in recommendations if r.priority_score >= 0.7]
        medium_priority = [r for r in recommendations if 0.4 <= r.priority_score < 0.7]
        low_priority = [r for r in recommendations if r.priority_score < 0.4]
        
        # Estimar esforço total
        effort_counts = {"low": 0, "medium": 0, "high": 0}
        for rec in recommendations:
            effort_counts[rec.estimated_effort] += 1
        
        if effort_counts["high"] > 3:
            total_effort = "high"
        elif effort_counts["medium"] > 5:
            total_effort = "medium"
        else:
            total_effort = "low"
        
        return MergeRecommendationResult(
            recommendations=recommendations,
            total_documents_analyzed=0,  # Será definido posteriormente
            high_priority_merges=high_priority,
            medium_priority_merges=medium_priority,
            low_priority_merges=low_priority,
            estimated_total_effort=total_effort
        )
    
    def _generate_implementation_roadmap(self, result: MergeRecommendationResult) -> Dict[str, List[str]]:
        """Gera roadmap de implementação das recomendações."""
        roadmap = {
            "phase_1_immediate": [],
            "phase_2_short_term": [],
            "phase_3_long_term": []
        }
        
        # Fase 1: Recomendações de alta prioridade e baixo esforço
        for rec in result.high_priority_merges:
            if rec.estimated_effort == "low":
                roadmap["phase_1_immediate"].append(rec.recommendation_id)
        
        # Fase 2: Recomendações de média prioridade e esforço moderado
        for rec in result.medium_priority_merges:
            if rec.estimated_effort in ["low", "medium"]:
                roadmap["phase_2_short_term"].append(rec.recommendation_id)
        
        # Fase 3: Recomendações de alto esforço ou baixa prioridade
        for rec in result.high_priority_merges:
            if rec.estimated_effort == "high":
                roadmap["phase_3_long_term"].append(rec.recommendation_id)
        
        for rec in result.low_priority_merges:
            roadmap["phase_3_long_term"].append(rec.recommendation_id)
        
        return roadmap
    
    def _calculate_expected_benefits(self, result: MergeRecommendationResult) -> Dict[str, float]:
        """Calcula benefícios esperados das recomendações."""
        benefits = {
            "maintenance_reduction": 0.0,
            "user_experience_improvement": 0.0,
            "technical_debt_reduction": 0.0,
            "fragmentation_reduction": 0.0
        }
        
        total_recs = len(result.recommendations)
        if total_recs == 0:
            return benefits
        
        for rec in result.recommendations:
            impact = rec.impact_analysis
            weight = rec.priority_score  # Ponderar pelos scores de prioridade
            
            benefits["maintenance_reduction"] += impact.get("maintenance_improvement", 0) * weight
            benefits["user_experience_improvement"] += impact.get("user_experience_impact", 0) * weight
            benefits["technical_debt_reduction"] += impact.get("technical_debt_reduction", 0) * weight
            benefits["fragmentation_reduction"] += (1.0 - len(rec.source_documents) / 10.0) * weight
        
        # Normalizar pelos scores totais
        total_weight = sum(rec.priority_score for rec in result.recommendations)
        if total_weight > 0:
            for key in benefits:
                benefits[key] /= total_weight
        
        return benefits

def create_merge_recommendations_report(result: MergeRecommendationResult) -> str:
    """Cria um relatório detalhado das recomendações de merge."""
    report_lines = []
    
    report_lines.append("# Relatório de Recomendações de Merge")
    report_lines.append("")
    report_lines.append(f"**Total de documentos analisados:** {result.total_documents_analyzed}")
    report_lines.append(f"**Total de recomendações:** {len(result.recommendations)}")
    report_lines.append(f"**Esforço total estimado:** {result.estimated_total_effort}")
    report_lines.append("")
    
    # Resumo por prioridade
    report_lines.append("## Resumo por Prioridade")
    report_lines.append("")
    report_lines.append(f"- **Alta prioridade:** {len(result.high_priority_merges)} recomendações")
    report_lines.append(f"- **Média prioridade:** {len(result.medium_priority_merges)} recomendações")
    report_lines.append(f"- **Baixa prioridade:** {len(result.low_priority_merges)} recomendações")
    report_lines.append("")
    
    # Benefícios esperados
    if result.expected_benefits:
        report_lines.append("## Benefícios Esperados")
        report_lines.append("")
        for benefit, value in result.expected_benefits.items():
            benefit_name = benefit.replace('_', ' ').title()
            report_lines.append(f"- **{benefit_name}:** {value:.2f}")
        report_lines.append("")
    
    # Recomendações de alta prioridade
    if result.high_priority_merges:
        report_lines.append("## Recomendações de Alta Prioridade")
        report_lines.append("")
        
        for rec in result.high_priority_merges:
            report_lines.append(f"### {rec.recommendation_id}")
            report_lines.append(f"- **Tipo:** {rec.merge_type}")
            report_lines.append(f"- **Prioridade:** {rec.priority_score:.3f}")
            report_lines.append(f"- **Confiança:** {rec.confidence_score:.3f}")
            report_lines.append(f"- **Esforço estimado:** {rec.estimated_effort}")
            report_lines.append(f"- **Documento alvo:** {rec.target_document_path}")
            report_lines.append(f"- **Documentos fonte:** {len(rec.source_documents)}")
            
            if rec.benefits:
                report_lines.append("- **Benefícios:**")
                for benefit in rec.benefits:
                    report_lines.append(f"  - {benefit}")
            
            if rec.risks:
                report_lines.append("- **Riscos:**")
                for risk in rec.risks:
                    report_lines.append(f"  - {risk}")
            
            report_lines.append("")
    
    # Roadmap de implementação
    if result.implementation_roadmap:
        report_lines.append("## Roadmap de Implementação")
        report_lines.append("")
        
        for phase, recommendations in result.implementation_roadmap.items():
            if recommendations:
                phase_name = phase.replace('_', ' ').title()
                report_lines.append(f"### {phase_name}")
                for rec_id in recommendations:
                    report_lines.append(f"- {rec_id}")
                report_lines.append("")
    
    # Recomendações detalhadas
    report_lines.append("## Todas as Recomendações")
    report_lines.append("")
    
    for i, rec in enumerate(result.recommendations, 1):
        report_lines.append(f"### {i}. {rec.recommendation_id}")
        report_lines.append(f"**Prioridade:** {rec.priority_score:.3f} | **Confiança:** {rec.confidence_score:.3f}")
        report_lines.append("")
        report_lines.append(f"**Documentos fonte:**")
        for doc in rec.source_documents:
            report_lines.append(f"- {doc.path}")
        report_lines.append(f"**Documento alvo:** {rec.target_document_path}")
        report_lines.append("")
        
        # Análise de impacto
        if rec.impact_analysis:
            impact = rec.impact_analysis
            report_lines.append("**Análise de Impacto:**")
            report_lines.append(f"- Score geral de impacto: {impact.get('overall_impact_score', 0):.3f}")
            report_lines.append(f"- Risco de links quebrados: {impact.get('broken_links_risk', 0):.3f}")
            report_lines.append(f"- Risco de perda de conteúdo: {impact.get('content_loss_risk', 0):.3f}")
            report_lines.append(f"- Melhoria na manutenção: {impact.get('maintenance_improvement', 0):.3f}")
            report_lines.append("")
        
        # Estrutura unificada
        if rec.unified_structure:
            structure = rec.unified_structure
            report_lines.append("**Estrutura Unificada Proposta:**")
            report_lines.append(f"- Título: {structure.get('title', 'N/A')}")
            if 'sections' in structure:
                report_lines.append(f"- Seções: {len(structure['sections'])}")
                for section in structure['sections'][:3]:  # Mostrar apenas as primeiras 3
                    report_lines.append(f"  - {section.get('title', 'N/A')}")
                if len(structure['sections']) > 3:
                    report_lines.append(f"  - ... e mais {len(structure['sections']) - 3} seções")
            report_lines.append("")
        
        report_lines.append("---")
        report_lines.append("")
    
    return "\n".join(report_lines)