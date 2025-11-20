"""
Sistema de consolidação de documentos fragmentados.
Implementa algoritmos de clustering e métricas de coerência.
"""

from pathlib import Path
from typing import List, Dict, Tuple, Any
from dataclasses import dataclass
import json
import re
from collections import Counter

from .models import DocumentInfo, DocumentationInventory, CategoryType


@dataclass
class ConsolidationRecommendation:
    """Recomendação de consolidação de documentos."""
    source_docs: List[str]
    target_path: str
    coherence_score: float
    effort_estimate: int  # em horas
    impact_level: str  # "low", "medium", "high"
    reason: str


class FragmentConsolidator:
    """Sistema de consolidação de documentos fragmentados."""
    
    def __init__(self, inventory: DocumentationInventory):
        self.inventory = inventory
        self.coherence_threshold = 0.6  # 60% como especificado
        
    def analyze_fragmentation(self) -> Dict[str, Any]:
        """Analisa fragmentação em todas as categorias."""
        results = {}
        
        for category in CategoryType:
            docs = self.inventory.get_documents_by_category(category)
            if len(docs) > 1:
                fragmentation = self._analyze_category_fragmentation(docs, category)
                if fragmentation['recommendations']:
                    results[category.value] = fragmentation
        
        return results
    
    def _analyze_category_fragmentation(self, docs: List[DocumentInfo], category: CategoryType) -> Dict[str, Any]:
        """Analisa fragmentação em uma categoria específica."""
        # Calcular matriz de similaridade
        similarity_matrix = self._calculate_similarity_matrix(docs)
        
        # Identificar clusters de documentos relacionados
        clusters = self._identify_clusters(docs, similarity_matrix)
        
        # Calcular métricas de coerência
        coherence_scores = self._calculate_coherence_scores(clusters, docs)
        
        # Gerar recomendações
        recommendations = self._generate_consolidation_recommendations(
            clusters, docs, coherence_scores, category
        )
        
        return {
            'total_docs': len(docs),
            'clusters_found': len(clusters),
            'avg_coherence': sum(coherence_scores.values()) / len(coherence_scores) if coherence_scores else 0,
            'fragmented_clusters': len([c for c in clusters if len(c) > 1]),
            'recommendations': recommendations
        }
    
    def _calculate_similarity_matrix(self, docs: List[DocumentInfo]) -> Dict[Tuple[str, str], float]:
        """Calcula matriz de similaridade entre documentos."""
        similarity_matrix = {}
        
        for i, doc1 in enumerate(docs):
            for j, doc2 in enumerate(docs[i+1:], i+1):
                similarity = self._calculate_document_similarity(doc1, doc2)
                similarity_matrix[(doc1.path, doc2.path)] = similarity
        
        return similarity_matrix
    
    def _calculate_document_similarity(self, doc1: DocumentInfo, doc2: DocumentInfo) -> float:
        """Calcula similaridade entre dois documentos."""
        # Similaridade baseada em título
        title_sim = self._text_similarity(doc1.title, doc2.title)
        
        # Similaridade baseada em tipo
        type_sim = 1.0 if doc1.doc_type == doc2.doc_type else 0.0
        
        # Similaridade baseada em caminho (estrutura)
        path_sim = self._path_similarity(doc1.path, doc2.path)
        
        # Peso combinado
        return (title_sim * 0.4 + type_sim * 0.3 + path_sim * 0.3)
    
    def _text_similarity(self, text1: str, text2: str) -> float:
        """Calcula similaridade textual simples."""
        words1 = set(re.findall(r'\w+', text1.lower()))
        words2 = set(re.findall(r'\w+', text2.lower()))
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return intersection / union if union > 0 else 0.0
    
    def _path_similarity(self, path1: str, path2: str) -> float:
        """Calcula similaridade baseada em estrutura de diretórios."""
        parts1 = Path(path1).parts
        parts2 = Path(path2).parts
        
        # Contar partes comuns do diretório
        common_parts = 0
        for p1, p2 in zip(parts1[:-1], parts2[:-1]):  # Excluir nome do arquivo
            if p1 == p2:
                common_parts += 1
            else:
                break
        
        max_parts = max(len(parts1) - 1, len(parts2) - 1)
        return common_parts / max_parts if max_parts > 0 else 0.0
    
    def _identify_clusters(self, docs: List[DocumentInfo], similarity_matrix: Dict[Tuple[str, str], float]) -> List[List[int]]:
        """Identifica clusters de documentos relacionados usando threshold."""
        clusters = []
        processed = set()
        
        for i, doc in enumerate(docs):
            if i in processed:
                continue
            
            cluster = [i]
            processed.add(i)
            
            # Encontrar documentos similares
            for j, other_doc in enumerate(docs):
                if j in processed or i == j:
                    continue
                
                key = (doc.path, other_doc.path) if (doc.path, other_doc.path) in similarity_matrix else (other_doc.path, doc.path)
                
                if key in similarity_matrix and similarity_matrix[key] > 0.5:  # Threshold para clustering
                    cluster.append(j)
                    processed.add(j)
            
            clusters.append(cluster)
        
        return clusters
    
    def _calculate_coherence_scores(self, clusters: List[List[int]], docs: List[DocumentInfo]) -> Dict[int, float]:
        """Calcula scores de coerência para cada cluster."""
        coherence_scores = {}
        
        for cluster_idx, cluster in enumerate(clusters):
            if len(cluster) == 1:
                coherence_scores[cluster_idx] = 1.0  # Documento único = coerente
                continue
            
            # Calcular coerência baseada em:
            # 1. Consistência de tipo de documento
            # 2. Proximidade de diretório
            # 3. Similaridade de conteúdo (aproximada por título)
            
            cluster_docs = [docs[i] for i in cluster]
            
            # Consistência de tipo
            types = [doc.doc_type for doc in cluster_docs]
            type_consistency = len(set(types)) / len(types)  # Menor = mais consistente
            
            # Proximidade de diretório
            paths = [Path(doc.path).parent for doc in cluster_docs]
            path_consistency = len(set(paths)) / len(paths)
            
            # Score de coerência (inverso da inconsistência)
            coherence = 1.0 - ((type_consistency - 1/len(types)) + (path_consistency - 1/len(paths))) / 2
            coherence_scores[cluster_idx] = max(0.0, min(1.0, coherence))
        
        return coherence_scores
    
    def _generate_consolidation_recommendations(
        self, 
        clusters: List[List[int]], 
        docs: List[DocumentInfo], 
        coherence_scores: Dict[int, float],
        category: CategoryType
    ) -> List[ConsolidationRecommendation]:
        """Gera recomendações de consolidação."""
        recommendations = []
        
        for cluster_idx, cluster in enumerate(clusters):
            if len(cluster) <= 1:
                continue
            
            coherence = coherence_scores.get(cluster_idx, 0.0)
            
            # Só recomendar consolidação se coerência estiver abaixo do threshold
            if coherence < self.coherence_threshold:
                cluster_docs = [docs[i] for i in cluster]
                
                # Determinar documento alvo (maior ou mais recente)
                target_doc = max(cluster_docs, key=lambda d: (d.size, d.last_modified))
                
                # Calcular esforço estimado (baseado no número de docs e tamanho)
                total_size = sum(doc.size for doc in cluster_docs)
                effort_hours = max(1, min(8, len(cluster_docs) + total_size // 10000))
                
                # Determinar nível de impacto
                if len(cluster_docs) >= 5 or total_size > 50000:
                    impact = "high"
                elif len(cluster_docs) >= 3 or total_size > 20000:
                    impact = "medium"
                else:
                    impact = "low"
                
                recommendation = ConsolidationRecommendation(
                    source_docs=[doc.path for doc in cluster_docs],
                    target_path=target_doc.path,
                    coherence_score=coherence,
                    effort_estimate=effort_hours,
                    impact_level=impact,
                    reason=f"Fragmentação detectada: {len(cluster_docs)} documentos com coerência {coherence:.2f} (< {self.coherence_threshold})"
                )
                
                recommendations.append(recommendation)
        
        # Ordenar por prioridade (menor coerência = maior prioridade)
        recommendations.sort(key=lambda r: (r.coherence_score, -len(r.source_docs)))
        
        return recommendations
    
    def generate_consolidation_report(self) -> str:
        """Gera relatório completo de consolidação."""
        analysis = self.analyze_fragmentation()
        
        report = "# Relatório de Consolidação de Documentos Fragmentados\n\n"
        report += f"**Análise realizada em:** {Path().cwd()}\n"
        report += f"**Threshold de coerência:** {self.coherence_threshold}\n\n"
        
        if not analysis:
            report += "✅ **Nenhuma fragmentação significativa detectada.**\n"
            return report
        
        report += "## Resumo Executivo\n\n"
        total_recommendations = sum(len(cat['recommendations']) for cat in analysis.values())
        report += f"- **Categorias com fragmentação:** {len(analysis)}\n"
        report += f"- **Total de recomendações:** {total_recommendations}\n\n"
        
        for category, data in analysis.items():
            report += f"### {category.title()}\n\n"
            report += f"- **Documentos analisados:** {data['total_docs']}\n"
            report += f"- **Clusters identificados:** {data['clusters_found']}\n"
            report += f"- **Coerência média:** {data['avg_coherence']:.2f}\n"
            report += f"- **Clusters fragmentados:** {data['fragmented_clusters']}\n"
            report += f"- **Recomendações:** {len(data['recommendations'])}\n\n"
            
            if data['recommendations']:
                report += "#### Recomendações de Consolidação\n\n"
                for i, rec in enumerate(data['recommendations'], 1):
                    report += f"**{i}. Consolidação {rec.impact_level.title()}**\n"
                    report += f"- **Coerência:** {rec.coherence_score:.2f}\n"
                    report += f"- **Esforço:** {rec.effort_estimate}h\n"
                    report += f"- **Documentos:** {len(rec.source_docs)}\n"
                    report += f"- **Alvo:** `{rec.target_path}`\n"
                    report += f"- **Razão:** {rec.reason}\n\n"
        
        return report
    
    def save_analysis(self, output_path: str = "consolidation_analysis.json"):
        """Salva análise em arquivo JSON."""
        analysis = self.analyze_fragmentation()
        
        # Converter para formato serializável
        serializable = {}
        for category, data in analysis.items():
            serializable[category] = {
                'total_docs': data['total_docs'],
                'clusters_found': data['clusters_found'],
                'avg_coherence': data['avg_coherence'],
                'fragmented_clusters': data['fragmented_clusters'],
                'recommendations': [
                    {
                        'source_docs': rec.source_docs,
                        'target_path': rec.target_path,
                        'coherence_score': rec.coherence_score,
                        'effort_estimate': rec.effort_estimate,
                        'impact_level': rec.impact_level,
                        'reason': rec.reason
                    }
                    for rec in data['recommendations']
                ]
            }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(serializable, f, indent=2, ensure_ascii=False)