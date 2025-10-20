"""
Algoritmos de clustering para agrupamento de documentos relacionados.

Este módulo implementa algoritmos avançados de clustering incluindo K-means,
clustering hierárquico e análise de topic modeling usando LDA (Latent Dirichlet Allocation).
"""

import logging
from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass, field
from collections import defaultdict
import json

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
        
        @staticmethod
        def array(arr):
            return arr
        
        @staticmethod
        def fill_diagonal(matrix, value):
            pass  # Implementação básica vazia

try:
    from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
    from sklearn.cluster import KMeans, AgglomerativeClustering
    from sklearn.decomposition import LatentDirichletAllocation
    from sklearn.metrics import silhouette_score
    from sklearn.preprocessing import StandardScaler
    from scipy.cluster.hierarchy import dendrogram, linkage
    from scipy.spatial.distance import pdist, squareform
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logging.warning("scikit-learn não disponível. Funcionalidades de clustering limitadas.")

from .models import DocumentInfo

@dataclass
class DocumentCluster:
    """Representa um cluster de documentos relacionados."""
    cluster_id: int
    documents: List[DocumentInfo]
    centroid_terms: List[str] = field(default_factory=list)
    coherence_score: float = 0.0
    cluster_type: str = "unknown"  # kmeans, hierarchical, topic
    topic_words: List[str] = field(default_factory=list)
    similarity_matrix: Optional[Any] = None

@dataclass
class ClusteringResult:
    """Resultado completo da análise de clustering."""
    clusters: List[DocumentCluster]
    silhouette_score: float = 0.0
    optimal_k: int = 0
    cross_references: Dict[str, List[str]] = field(default_factory=dict)
    topic_model_results: Dict[str, Any] = field(default_factory=dict)
    analysis_metadata: Dict[str, Any] = field(default_factory=dict)

class DocumentClusteringEngine:
    """Engine principal para clustering de documentos."""
    
    def __init__(self, min_df: int = 2, max_df: float = 0.8, max_features: int = 1000):
        """
        Inicializa o engine de clustering.
        
        Args:
            min_df: Frequência mínima de termos
            max_df: Frequência máxima de termos (como fração)
            max_features: Número máximo de features para vetorização
        """
        self.min_df = min_df
        self.max_df = max_df
        self.max_features = max_features
        self.logger = logging.getLogger(__name__)
        
        if not SKLEARN_AVAILABLE:
            self.logger.warning("scikit-learn não disponível. Usando clustering básico.")
    
    def cluster_documents(self, documents: List[Tuple[DocumentInfo, str]], 
                         method: str = "auto") -> ClusteringResult:
        """
        Executa clustering de documentos usando o método especificado.
        
        Args:
            documents: Lista de tuplas (DocumentInfo, conteúdo)
            method: Método de clustering ("kmeans", "hierarchical", "topic", "auto")
            
        Returns:
            ClusteringResult com os clusters identificados
        """
        if not SKLEARN_AVAILABLE:
            return self._basic_clustering(documents)
        
        if len(documents) < 2:
            self.logger.warning("Número insuficiente de documentos para clustering")
            return ClusteringResult(clusters=[])
        
        # Preparar dados
        doc_contents = [content for _, content in documents]
        doc_infos = [doc for doc, _ in documents]
        
        # Vetorização TF-IDF
        vectorizer = TfidfVectorizer(
            min_df=self.min_df,
            max_df=self.max_df,
            max_features=self.max_features,
            stop_words='english',
            ngram_range=(1, 2)
        )
        
        try:
            tfidf_matrix = vectorizer.fit_transform(doc_contents)
            feature_names = vectorizer.get_feature_names_out()
        except Exception as e:
            self.logger.error(f"Erro na vetorização TF-IDF: {e}")
            return self._basic_clustering(documents)
        
        # Executar clustering baseado no método
        if method == "auto":
            method = self._select_best_method(tfidf_matrix, len(documents))
        
        if method == "kmeans":
            return self._kmeans_clustering(doc_infos, tfidf_matrix, feature_names)
        elif method == "hierarchical":
            return self._hierarchical_clustering(doc_infos, tfidf_matrix, feature_names)
        elif method == "topic":
            return self._topic_modeling_clustering(doc_infos, doc_contents, feature_names)
        else:
            # Combinar todos os métodos
            return self._combined_clustering(doc_infos, doc_contents, tfidf_matrix, feature_names)
    
    def _select_best_method(self, tfidf_matrix: Any, n_docs: int) -> str:
        """Seleciona o melhor método de clustering baseado nos dados."""
        if n_docs < 10:
            return "hierarchical"
        elif n_docs < 50:
            return "kmeans"
        else:
            return "topic"
    
    def _kmeans_clustering(self, doc_infos: List[DocumentInfo], 
                          tfidf_matrix: Any, 
                          feature_names: Any) -> ClusteringResult:
        """Executa K-means clustering."""
        n_docs = len(doc_infos)
        
        # Determinar número ótimo de clusters
        optimal_k = self._find_optimal_k(tfidf_matrix, max_k=min(10, n_docs-1))
        
        # Executar K-means
        kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(tfidf_matrix)
        
        # Calcular silhouette score
        silhouette_avg = silhouette_score(tfidf_matrix, cluster_labels) if optimal_k > 1 else 0.0
        
        # Criar clusters
        clusters = []
        for cluster_id in range(optimal_k):
            cluster_docs = [doc_infos[i] for i, label in enumerate(cluster_labels) if label == cluster_id]
            
            if cluster_docs:
                # Extrair termos centrais do cluster
                centroid = kmeans.cluster_centers_[cluster_id]
                top_indices = centroid.argsort()[-10:][::-1]
                centroid_terms = [feature_names[i] for i in top_indices]
                
                cluster = DocumentCluster(
                    cluster_id=cluster_id,
                    documents=cluster_docs,
                    centroid_terms=centroid_terms,
                    cluster_type="kmeans",
                    coherence_score=silhouette_avg
                )
                clusters.append(cluster)
        
        # Identificar cross-references
        cross_refs = self._identify_cross_references(clusters)
        
        return ClusteringResult(
            clusters=clusters,
            silhouette_score=silhouette_avg,
            optimal_k=optimal_k,
            cross_references=cross_refs,
            analysis_metadata={
                "method": "kmeans",
                "n_features": len(feature_names),
                "n_documents": n_docs
            }
        )
    
    def _hierarchical_clustering(self, doc_infos: List[DocumentInfo],
                                tfidf_matrix: Any,
                                feature_names: Any) -> ClusteringResult:
        """Executa clustering hierárquico."""
        n_docs = len(doc_infos)
        
        # Determinar número de clusters baseado na estrutura hierárquica
        optimal_k = min(5, max(2, n_docs // 3))
        
        # Executar clustering hierárquico
        hierarchical = AgglomerativeClustering(
            n_clusters=optimal_k,
            linkage='ward'
        )
        cluster_labels = hierarchical.fit_predict(tfidf_matrix.toarray())
        
        # Calcular silhouette score
        silhouette_avg = silhouette_score(tfidf_matrix, cluster_labels) if optimal_k > 1 else 0.0
        
        # Criar clusters
        clusters = []
        for cluster_id in range(optimal_k):
            cluster_docs = [doc_infos[i] for i, label in enumerate(cluster_labels) if label == cluster_id]
            
            if cluster_docs:
                # Calcular termos representativos do cluster
                cluster_indices = [i for i, label in enumerate(cluster_labels) if label == cluster_id]
                cluster_tfidf = tfidf_matrix[cluster_indices].mean(axis=0).A1
                top_indices = cluster_tfidf.argsort()[-10:][::-1]
                centroid_terms = [feature_names[i] for i in top_indices]
                
                cluster = DocumentCluster(
                    cluster_id=cluster_id,
                    documents=cluster_docs,
                    centroid_terms=centroid_terms,
                    cluster_type="hierarchical",
                    coherence_score=silhouette_avg
                )
                clusters.append(cluster)
        
        # Identificar cross-references
        cross_refs = self._identify_cross_references(clusters)
        
        return ClusteringResult(
            clusters=clusters,
            silhouette_score=silhouette_avg,
            optimal_k=optimal_k,
            cross_references=cross_refs,
            analysis_metadata={
                "method": "hierarchical",
                "linkage": "ward",
                "n_features": len(feature_names),
                "n_documents": n_docs
            }
        )
    
    def _topic_modeling_clustering(self, doc_infos: List[DocumentInfo],
                                  doc_contents: List[str],
                                  feature_names: Any) -> ClusteringResult:
        """Executa clustering baseado em topic modeling com LDA."""
        n_docs = len(doc_infos)
        n_topics = min(8, max(2, n_docs // 4))
        
        # Preparar dados para LDA (usa Count Vectorizer ao invés de TF-IDF)
        count_vectorizer = CountVectorizer(
            min_df=self.min_df,
            max_df=self.max_df,
            max_features=self.max_features,
            stop_words='english',
            ngram_range=(1, 2)
        )
        
        try:
            count_matrix = count_vectorizer.fit_transform(doc_contents)
            count_feature_names = count_vectorizer.get_feature_names_out()
        except Exception as e:
            self.logger.error(f"Erro na vetorização para LDA: {e}")
            return ClusteringResult(clusters=[])
        
        # Executar LDA
        lda = LatentDirichletAllocation(
            n_components=n_topics,
            random_state=42,
            max_iter=100
        )
        
        try:
            lda_matrix = lda.fit_transform(count_matrix)
        except Exception as e:
            self.logger.error(f"Erro no LDA: {e}")
            return ClusteringResult(clusters=[])
        
        # Atribuir documentos aos tópicos dominantes
        dominant_topics = lda_matrix.argmax(axis=1)
        
        # Criar clusters baseados em tópicos
        clusters = []
        topic_results = {}
        
        for topic_id in range(n_topics):
            cluster_docs = [doc_infos[i] for i, topic in enumerate(dominant_topics) if topic == topic_id]
            
            if cluster_docs:
                # Extrair palavras do tópico
                topic_words_indices = lda.components_[topic_id].argsort()[-10:][::-1]
                topic_words = [count_feature_names[i] for i in topic_words_indices]
                
                # Calcular coherence score para o tópico
                topic_coherence = np.mean(lda_matrix[:, topic_id])
                
                cluster = DocumentCluster(
                    cluster_id=topic_id,
                    documents=cluster_docs,
                    centroid_terms=topic_words,
                    topic_words=topic_words,
                    cluster_type="topic",
                    coherence_score=topic_coherence
                )
                clusters.append(cluster)
                
                topic_results[f"topic_{topic_id}"] = {
                    "words": topic_words,
                    "coherence": float(topic_coherence),
                    "n_documents": len(cluster_docs)
                }
        
        # Identificar cross-references
        cross_refs = self._identify_cross_references(clusters)
        
        return ClusteringResult(
            clusters=clusters,
            silhouette_score=0.0,  # LDA não usa silhouette score
            optimal_k=n_topics,
            cross_references=cross_refs,
            topic_model_results=topic_results,
            analysis_metadata={
                "method": "topic_modeling",
                "n_topics": n_topics,
                "n_features": len(count_feature_names),
                "n_documents": n_docs
            }
        )    

    def _combined_clustering(self, doc_infos: List[DocumentInfo],
                           doc_contents: List[str],
                           tfidf_matrix: Any,
                           feature_names: Any) -> ClusteringResult:
        """Combina múltiplos métodos de clustering para melhor resultado."""
        # Executar todos os métodos
        kmeans_result = self._kmeans_clustering(doc_infos, tfidf_matrix, feature_names)
        hierarchical_result = self._hierarchical_clustering(doc_infos, tfidf_matrix, feature_names)
        topic_result = self._topic_modeling_clustering(doc_infos, doc_contents, feature_names)
        
        # Selecionar o melhor resultado baseado no silhouette score
        results = [
            ("kmeans", kmeans_result),
            ("hierarchical", hierarchical_result),
            ("topic", topic_result)
        ]
        
        best_method, best_result = max(results, key=lambda x: x[1].silhouette_score)
        
        # Combinar cross-references de todos os métodos
        combined_cross_refs = {}
        for method, result in results:
            for doc_path, refs in result.cross_references.items():
                if doc_path not in combined_cross_refs:
                    combined_cross_refs[doc_path] = []
                combined_cross_refs[doc_path].extend(refs)
        
        # Remover duplicatas
        for doc_path in combined_cross_refs:
            combined_cross_refs[doc_path] = list(set(combined_cross_refs[doc_path]))
        
        best_result.cross_references = combined_cross_refs
        best_result.analysis_metadata["combined_methods"] = [method for method, _ in results]
        best_result.analysis_metadata["best_method"] = best_method
        
        return best_result
    
    def _find_optimal_k(self, tfidf_matrix: Any, max_k: int = 10) -> int:
        """Encontra o número ótimo de clusters usando método do cotovelo."""
        if max_k < 2:
            return 1
        
        inertias = []
        k_range = range(2, min(max_k + 1, tfidf_matrix.shape[0]))
        
        for k in k_range:
            try:
                kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
                kmeans.fit(tfidf_matrix)
                inertias.append(kmeans.inertia_)
            except Exception as e:
                self.logger.warning(f"Erro ao calcular K={k}: {e}")
                continue
        
        if not inertias:
            return 2
        
        # Método do cotovelo simplificado
        if len(inertias) < 2:
            return 2
        
        # Calcular diferenças
        diffs = [inertias[i] - inertias[i+1] for i in range(len(inertias)-1)]
        
        # Encontrar o ponto onde a diferença diminui mais significativamente
        if len(diffs) > 1:
            second_diffs = [diffs[i] - diffs[i+1] for i in range(len(diffs)-1)]
            optimal_idx = second_diffs.index(max(second_diffs))
            return list(k_range)[optimal_idx + 1]
        
        return 3  # Default
    
    def _identify_cross_references(self, clusters: List[DocumentCluster]) -> Dict[str, List[str]]:
        """Identifica cross-references entre documentos nos clusters."""
        cross_refs = defaultdict(list)
        
        for cluster in clusters:
            # Para cada documento no cluster, adicionar referências aos outros
            for doc in cluster.documents:
                other_docs = [other.path for other in cluster.documents if other.path != doc.path]
                cross_refs[doc.path].extend(other_docs)
        
        # Identificar referências entre clusters baseadas em termos similares
        for i, cluster1 in enumerate(clusters):
            for j, cluster2 in enumerate(clusters):
                if i != j:
                    # Calcular similaridade entre termos centrais
                    common_terms = set(cluster1.centroid_terms[:5]) & set(cluster2.centroid_terms[:5])
                    if len(common_terms) >= 2:  # Se há pelo menos 2 termos em comum
                        # Adicionar referências cruzadas
                        for doc1 in cluster1.documents:
                            for doc2 in cluster2.documents:
                                cross_refs[doc1.path].append(doc2.path)
        
        # Remover duplicatas
        for doc_path in cross_refs:
            cross_refs[doc_path] = list(set(cross_refs[doc_path]))
        
        return dict(cross_refs)
    
    def _basic_clustering(self, documents: List[Tuple[DocumentInfo, str]]) -> ClusteringResult:
        """Clustering básico quando scikit-learn não está disponível."""
        self.logger.info("Usando clustering básico (scikit-learn não disponível)")
        
        # Agrupamento simples baseado em tipo de documento
        clusters_by_type = defaultdict(list)
        
        for doc, content in documents:
            doc_type = doc.doc_type.value if hasattr(doc.doc_type, 'value') else str(doc.doc_type)
            clusters_by_type[doc_type].append(doc)
        
        clusters = []
        for cluster_id, (doc_type, docs) in enumerate(clusters_by_type.items()):
            cluster = DocumentCluster(
                cluster_id=cluster_id,
                documents=docs,
                centroid_terms=[doc_type],
                cluster_type="basic_type",
                coherence_score=1.0 if len(docs) > 1 else 0.5
            )
            clusters.append(cluster)
        
        # Cross-references básicas
        cross_refs = {}
        for cluster in clusters:
            for doc in cluster.documents:
                cross_refs[doc.path] = [other.path for other in cluster.documents if other.path != doc.path]
        
        return ClusteringResult(
            clusters=clusters,
            silhouette_score=0.0,
            optimal_k=len(clusters),
            cross_references=cross_refs,
            analysis_metadata={
                "method": "basic_type_clustering",
                "n_documents": len(documents)
            }
        )
    
    def analyze_cluster_relationships(self, clustering_result: ClusteringResult) -> Dict[str, Any]:
        """Analisa relacionamentos entre clusters para identificar padrões."""
        analysis = {
            "cluster_summary": [],
            "inter_cluster_relationships": [],
            "consolidation_opportunities": [],
            "fragmentation_analysis": {}
        }
        
        # Resumo dos clusters
        for cluster in clustering_result.clusters:
            cluster_info = {
                "cluster_id": cluster.cluster_id,
                "n_documents": len(cluster.documents),
                "type": cluster.cluster_type,
                "coherence_score": cluster.coherence_score,
                "main_topics": cluster.centroid_terms[:5],
                "document_paths": [doc.path for doc in cluster.documents]
            }
            analysis["cluster_summary"].append(cluster_info)
        
        # Análise de relacionamentos entre clusters
        for i, cluster1 in enumerate(clustering_result.clusters):
            for j, cluster2 in enumerate(clustering_result.clusters):
                if i < j:  # Evitar duplicatas
                    common_terms = set(cluster1.centroid_terms[:10]) & set(cluster2.centroid_terms[:10])
                    if len(common_terms) >= 3:
                        relationship = {
                            "cluster1_id": cluster1.cluster_id,
                            "cluster2_id": cluster2.cluster_id,
                            "common_terms": list(common_terms),
                            "similarity_strength": len(common_terms) / 10.0,
                            "potential_merge": len(common_terms) >= 5
                        }
                        analysis["inter_cluster_relationships"].append(relationship)
        
        # Identificar oportunidades de consolidação
        for cluster in clustering_result.clusters:
            if len(cluster.documents) == 1:
                # Cluster com apenas um documento - candidato a merge
                opportunity = {
                    "type": "singleton_cluster",
                    "cluster_id": cluster.cluster_id,
                    "document": cluster.documents[0].path,
                    "suggested_action": "merge_with_similar_cluster",
                    "main_topics": cluster.centroid_terms[:3]
                }
                analysis["consolidation_opportunities"].append(opportunity)
            elif cluster.coherence_score < 0.3:
                # Cluster com baixa coerência - pode estar fragmentado
                opportunity = {
                    "type": "low_coherence_cluster",
                    "cluster_id": cluster.cluster_id,
                    "coherence_score": cluster.coherence_score,
                    "n_documents": len(cluster.documents),
                    "suggested_action": "review_and_potentially_split"
                }
                analysis["consolidation_opportunities"].append(opportunity)
        
        # Análise de fragmentação
        total_docs = sum(len(cluster.documents) for cluster in clustering_result.clusters)
        singleton_clusters = len([c for c in clustering_result.clusters if len(c.documents) == 1])
        
        analysis["fragmentation_analysis"] = {
            "total_documents": total_docs,
            "total_clusters": len(clustering_result.clusters),
            "singleton_clusters": singleton_clusters,
            "fragmentation_ratio": singleton_clusters / len(clustering_result.clusters) if clustering_result.clusters else 0,
            "average_cluster_size": total_docs / len(clustering_result.clusters) if clustering_result.clusters else 0,
            "fragmentation_level": "high" if singleton_clusters / len(clustering_result.clusters) > 0.5 else "medium" if singleton_clusters / len(clustering_result.clusters) > 0.2 else "low"
        }
        
        return analysis

def create_clustering_report(clustering_result: ClusteringResult, 
                           relationship_analysis: Dict[str, Any]) -> str:
    """Cria um relatório detalhado dos resultados de clustering."""
    report_lines = []
    
    report_lines.append("# Relatório de Clustering de Documentos")
    report_lines.append("")
    report_lines.append(f"**Método utilizado:** {clustering_result.analysis_metadata.get('method', 'unknown')}")
    report_lines.append(f"**Número de clusters:** {len(clustering_result.clusters)}")
    report_lines.append(f"**Silhouette Score:** {clustering_result.silhouette_score:.3f}")
    report_lines.append("")
    
    # Resumo dos clusters
    report_lines.append("## Resumo dos Clusters")
    report_lines.append("")
    
    for cluster_info in relationship_analysis["cluster_summary"]:
        report_lines.append(f"### Cluster {cluster_info['cluster_id']} ({cluster_info['type']})")
        report_lines.append(f"- **Documentos:** {cluster_info['n_documents']}")
        report_lines.append(f"- **Coerência:** {cluster_info['coherence_score']:.3f}")
        report_lines.append(f"- **Tópicos principais:** {', '.join(cluster_info['main_topics'])}")
        report_lines.append("- **Documentos:**")
        for doc_path in cluster_info['document_paths']:
            report_lines.append(f"  - {doc_path}")
        report_lines.append("")
    
    # Relacionamentos entre clusters
    if relationship_analysis["inter_cluster_relationships"]:
        report_lines.append("## Relacionamentos Entre Clusters")
        report_lines.append("")
        
        for rel in relationship_analysis["inter_cluster_relationships"]:
            report_lines.append(f"**Clusters {rel['cluster1_id']} ↔ {rel['cluster2_id']}**")
            report_lines.append(f"- Similaridade: {rel['similarity_strength']:.2f}")
            report_lines.append(f"- Termos comuns: {', '.join(rel['common_terms'])}")
            if rel['potential_merge']:
                report_lines.append("- ⚠️ **Candidato a merge**")
            report_lines.append("")
    
    # Oportunidades de consolidação
    if relationship_analysis["consolidation_opportunities"]:
        report_lines.append("## Oportunidades de Consolidação")
        report_lines.append("")
        
        for opp in relationship_analysis["consolidation_opportunities"]:
            if opp['type'] == 'singleton_cluster':
                report_lines.append(f"**Cluster isolado {opp['cluster_id']}**")
                report_lines.append(f"- Documento: {opp['document']}")
                report_lines.append(f"- Tópicos: {', '.join(opp['main_topics'])}")
                report_lines.append(f"- Ação sugerida: {opp['suggested_action']}")
            elif opp['type'] == 'low_coherence_cluster':
                report_lines.append(f"**Cluster com baixa coerência {opp['cluster_id']}**")
                report_lines.append(f"- Coerência: {opp['coherence_score']:.3f}")
                report_lines.append(f"- Documentos: {opp['n_documents']}")
                report_lines.append(f"- Ação sugerida: {opp['suggested_action']}")
            report_lines.append("")
    
    # Análise de fragmentação
    frag = relationship_analysis["fragmentation_analysis"]
    report_lines.append("## Análise de Fragmentação")
    report_lines.append("")
    report_lines.append(f"- **Total de documentos:** {frag['total_documents']}")
    report_lines.append(f"- **Total de clusters:** {frag['total_clusters']}")
    report_lines.append(f"- **Clusters isolados:** {frag['singleton_clusters']}")
    report_lines.append(f"- **Taxa de fragmentação:** {frag['fragmentation_ratio']:.2f}")
    report_lines.append(f"- **Tamanho médio do cluster:** {frag['average_cluster_size']:.1f}")
    report_lines.append(f"- **Nível de fragmentação:** {frag['fragmentation_level']}")
    report_lines.append("")
    
    # Cross-references
    if clustering_result.cross_references:
        report_lines.append("## Cross-References Identificadas")
        report_lines.append("")
        
        for doc_path, refs in clustering_result.cross_references.items():
            if refs:
                report_lines.append(f"**{doc_path}**")
                for ref in refs[:5]:  # Limitar a 5 referências por documento
                    report_lines.append(f"  → {ref}")
                if len(refs) > 5:
                    report_lines.append(f"  ... e mais {len(refs) - 5} referências")
                report_lines.append("")
    
    return "\n".join(report_lines)