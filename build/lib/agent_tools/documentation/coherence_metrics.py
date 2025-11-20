"""
Sistema de cálculo de métricas de coerência informacional.

Este módulo implementa algoritmos para calcular coherence scores baseados em sobreposição
de tópicos, métricas de similaridade de audiência e propósito, e análise de burden
de manutenção por fragmentação.
"""

import logging
from typing import List, Dict, Tuple, Optional, Any, Set
from dataclasses import dataclass, field
from collections import defaultdict, Counter
import re
import math
from pathlib import Path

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

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    from sklearn.decomposition import LatentDirichletAllocation
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logging.warning("scikit-learn não disponível. Métricas de coerência limitadas.")

from .models import DocumentInfo
from .document_clustering import DocumentCluster, ClusteringResult

@dataclass
class CoherenceScore:
    """Representa um score de coerência para um conjunto de documentos."""
    topic_coherence: float = 0.0
    audience_similarity: float = 0.0
    purpose_alignment: float = 0.0
    maintenance_burden: float = 0.0
    overall_coherence: float = 0.0
    fragmentation_penalty: float = 0.0
    
    def calculate_overall(self) -> float:
        """Calcula o score geral de coerência."""
        # Peso balanceado entre as métricas
        weights = {
            'topic': 0.3,
            'audience': 0.25,
            'purpose': 0.25,
            'maintenance': 0.2
        }
        
        self.overall_coherence = (
            self.topic_coherence * weights['topic'] +
            self.audience_similarity * weights['audience'] +
            self.purpose_alignment * weights['purpose'] +
            (1.0 - self.maintenance_burden) * weights['maintenance']  # Inverter burden
        ) - self.fragmentation_penalty
        
        # Garantir que está entre 0 e 1
        self.overall_coherence = max(0.0, min(1.0, self.overall_coherence))
        return self.overall_coherence

@dataclass
class DocumentCoherenceAnalysis:
    """Análise completa de coerência de um conjunto de documentos."""
    documents: List[DocumentInfo]
    coherence_score: CoherenceScore
    topic_distribution: Dict[str, float] = field(default_factory=dict)
    audience_groups: Dict[str, List[str]] = field(default_factory=dict)
    purpose_categories: Dict[str, List[str]] = field(default_factory=dict)
    maintenance_metrics: Dict[str, Any] = field(default_factory=dict)
    fragmentation_analysis: Dict[str, Any] = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)

class CoherenceMetricsEngine:
    """Engine principal para cálculo de métricas de coerência informacional."""
    
    def __init__(self):
        """Inicializa o engine de métricas de coerência."""
        self.logger = logging.getLogger(__name__)
        
        # Padrões para identificação de audiência
        self.audience_patterns = {
            'developer': [r'\bdev\b', r'developer', r'programmer', r'code', r'api', r'implementation'],
            'user': [r'\buser\b', r'guide', r'tutorial', r'how.?to', r'getting.?started'],
            'admin': [r'admin', r'configuration', r'setup', r'installation', r'deployment'],
            'executive': [r'executive', r'summary', r'overview', r'roadmap', r'strategy'],
            'contributor': [r'contribut', r'development', r'guidelines', r'standards']
        }
        
        # Padrões para identificação de propósito
        self.purpose_patterns = {
            'documentation': [r'document', r'spec', r'reference', r'manual'],
            'tutorial': [r'tutorial', r'guide', r'walkthrough', r'example'],
            'reference': [r'api', r'reference', r'documentation', r'spec'],
            'process': [r'process', r'workflow', r'procedure', r'guidelines'],
            'analysis': [r'analysis', r'report', r'review', r'assessment']
        }
    
    def calculate_coherence(self, documents: List[Tuple[DocumentInfo, str]], 
                          clustering_result: Optional[ClusteringResult] = None) -> DocumentCoherenceAnalysis:
        """
        Calcula métricas de coerência para um conjunto de documentos.
        
        Args:
            documents: Lista de tuplas (DocumentInfo, conteúdo)
            clustering_result: Resultado opcional de clustering para análise adicional
            
        Returns:
            DocumentCoherenceAnalysis com todas as métricas calculadas
        """
        doc_infos = [doc for doc, _ in documents]
        doc_contents = [content for _, content in documents]
        
        # Calcular cada componente da coerência
        topic_coherence = self._calculate_topic_coherence(doc_contents)
        audience_similarity = self._calculate_audience_similarity(doc_infos, doc_contents)
        purpose_alignment = self._calculate_purpose_alignment(doc_infos, doc_contents)
        maintenance_burden = self._calculate_maintenance_burden(doc_infos, clustering_result)
        fragmentation_penalty = self._calculate_fragmentation_penalty(doc_infos, clustering_result)
        
        # Criar score de coerência
        coherence_score = CoherenceScore(
            topic_coherence=topic_coherence,
            audience_similarity=audience_similarity,
            purpose_alignment=purpose_alignment,
            maintenance_burden=maintenance_burden,
            fragmentation_penalty=fragmentation_penalty
        )
        coherence_score.calculate_overall()
        
        # Análises detalhadas
        topic_distribution = self._analyze_topic_distribution(doc_contents)
        audience_groups = self._analyze_audience_groups(doc_infos, doc_contents)
        purpose_categories = self._analyze_purpose_categories(doc_infos, doc_contents)
        maintenance_metrics = self._analyze_maintenance_metrics(doc_infos)
        fragmentation_analysis = self._analyze_fragmentation(doc_infos, clustering_result)
        
        # Gerar recomendações
        recommendations = self._generate_coherence_recommendations(
            coherence_score, topic_distribution, audience_groups, 
            purpose_categories, fragmentation_analysis
        )
        
        return DocumentCoherenceAnalysis(
            documents=doc_infos,
            coherence_score=coherence_score,
            topic_distribution=topic_distribution,
            audience_groups=audience_groups,
            purpose_categories=purpose_categories,
            maintenance_metrics=maintenance_metrics,
            fragmentation_analysis=fragmentation_analysis,
            recommendations=recommendations
        )
    
    def _calculate_topic_coherence(self, doc_contents: List[str]) -> float:
        """Calcula coerência baseada em sobreposição de tópicos."""
        if not SKLEARN_AVAILABLE or len(doc_contents) < 2:
            return self._basic_topic_coherence(doc_contents)
        
        try:
            # Usar TF-IDF para identificar tópicos principais
            vectorizer = TfidfVectorizer(
                max_features=100,
                stop_words='english',
                ngram_range=(1, 2),
                min_df=1
            )
            
            tfidf_matrix = vectorizer.fit_transform(doc_contents)
            feature_names = vectorizer.get_feature_names_out()
            
            # Calcular similaridade média entre documentos
            similarity_matrix = cosine_similarity(tfidf_matrix)
            
            # Remover diagonal (similaridade consigo mesmo)
            np.fill_diagonal(similarity_matrix, 0)
            
            # Calcular coerência como média das similaridades
            if similarity_matrix.size > 0:
                coherence = np.mean(similarity_matrix)
            else:
                coherence = 0.0
            
            return max(0.0, min(1.0, coherence))
            
        except Exception as e:
            self.logger.warning(f"Erro no cálculo de coerência de tópicos: {e}")
            return self._basic_topic_coherence(doc_contents)
    
    def _basic_topic_coherence(self, doc_contents: List[str]) -> float:
        """Cálculo básico de coerência de tópicos sem scikit-learn."""
        if len(doc_contents) < 2:
            return 1.0
        
        # Extrair palavras-chave de cada documento
        all_words = []
        doc_words = []
        
        for content in doc_contents:
            words = set(re.findall(r'\b\w{4,}\b', content.lower()))
            doc_words.append(words)
            all_words.extend(words)
        
        # Calcular palavras comuns
        word_counts = Counter(all_words)
        common_words = {word for word, count in word_counts.items() if count > 1}
        
        if not common_words:
            return 0.0
        
        # Calcular sobreposição média
        overlaps = []
        for i in range(len(doc_words)):
            for j in range(i + 1, len(doc_words)):
                overlap = len(doc_words[i] & doc_words[j] & common_words)
                total_unique = len(doc_words[i] | doc_words[j])
                if total_unique > 0:
                    overlaps.append(overlap / total_unique)
        
        return np.mean(overlaps) if overlaps else 0.0
    
    def _calculate_audience_similarity(self, doc_infos: List[DocumentInfo], 
                                     doc_contents: List[str]) -> float:
        """Calcula similaridade de audiência entre documentos."""
        audience_scores = []
        
        for i, (doc1, content1) in enumerate(zip(doc_infos, doc_contents)):
            audience1 = self._identify_audience(doc1, content1)
            
            for j, (doc2, content2) in enumerate(zip(doc_infos, doc_contents)):
                if i != j:
                    audience2 = self._identify_audience(doc2, content2)
                    similarity = self._calculate_audience_overlap(audience1, audience2)
                    audience_scores.append(similarity)
        
        return np.mean(audience_scores) if audience_scores else 0.0
    
    def _identify_audience(self, doc_info: DocumentInfo, content: str) -> Dict[str, float]:
        """Identifica a audiência de um documento."""
        audience_scores = {}
        content_lower = content.lower()
        
        for audience_type, patterns in self.audience_patterns.items():
            score = 0.0
            for pattern in patterns:
                matches = len(re.findall(pattern, content_lower))
                score += matches
            
            # Normalizar pelo tamanho do conteúdo
            if len(content) > 0:
                audience_scores[audience_type] = score / (len(content) / 1000)  # Por 1000 caracteres
            else:
                audience_scores[audience_type] = 0.0
        
        # Normalizar scores
        total_score = sum(audience_scores.values())
        if total_score > 0:
            audience_scores = {k: v / total_score for k, v in audience_scores.items()}
        
        return audience_scores
    
    def _calculate_audience_overlap(self, audience1: Dict[str, float], 
                                   audience2: Dict[str, float]) -> float:
        """Calcula sobreposição entre duas audiências."""
        overlap = 0.0
        
        for audience_type in audience1:
            if audience_type in audience2:
                overlap += min(audience1[audience_type], audience2[audience_type])
        
        return overlap
    
    def _calculate_purpose_alignment(self, doc_infos: List[DocumentInfo], 
                                   doc_contents: List[str]) -> float:
        """Calcula alinhamento de propósito entre documentos."""
        purpose_scores = []
        
        for i, (doc1, content1) in enumerate(zip(doc_infos, doc_contents)):
            purpose1 = self._identify_purpose(doc1, content1)
            
            for j, (doc2, content2) in enumerate(zip(doc_infos, doc_contents)):
                if i != j:
                    purpose2 = self._identify_purpose(doc2, content2)
                    alignment = self._calculate_purpose_overlap(purpose1, purpose2)
                    purpose_scores.append(alignment)
        
        return np.mean(purpose_scores) if purpose_scores else 0.0
    
    def _identify_purpose(self, doc_info: DocumentInfo, content: str) -> Dict[str, float]:
        """Identifica o propósito de um documento."""
        purpose_scores = {}
        content_lower = content.lower()
        
        for purpose_type, patterns in self.purpose_patterns.items():
            score = 0.0
            for pattern in patterns:
                matches = len(re.findall(pattern, content_lower))
                score += matches
            
            # Considerar também o caminho do arquivo
            path_lower = doc_info.path.lower()
            for pattern in patterns:
                if re.search(pattern, path_lower):
                    score += 2  # Peso maior para o caminho
            
            # Normalizar pelo tamanho do conteúdo
            if len(content) > 0:
                purpose_scores[purpose_type] = score / (len(content) / 1000)
            else:
                purpose_scores[purpose_type] = 0.0
        
        # Normalizar scores
        total_score = sum(purpose_scores.values())
        if total_score > 0:
            purpose_scores = {k: v / total_score for k, v in purpose_scores.items()}
        
        return purpose_scores
    
    def _calculate_purpose_overlap(self, purpose1: Dict[str, float], 
                                  purpose2: Dict[str, float]) -> float:
        """Calcula sobreposição entre dois propósitos."""
        overlap = 0.0
        
        for purpose_type in purpose1:
            if purpose_type in purpose2:
                overlap += min(purpose1[purpose_type], purpose2[purpose_type])
        
        return overlap 
   
    def _calculate_maintenance_burden(self, doc_infos: List[DocumentInfo], 
                                    clustering_result: Optional[ClusteringResult]) -> float:
        """Calcula burden de manutenção por fragmentação."""
        if len(doc_infos) <= 1:
            return 0.0
        
        # Fatores que contribuem para o burden de manutenção
        burden_factors = []
        
        # 1. Fragmentação de arquivos
        total_files = len(doc_infos)
        if clustering_result:
            # Se há muitos clusters pequenos, maior burden
            small_clusters = len([c for c in clustering_result.clusters if len(c.documents) <= 2])
            fragmentation_burden = small_clusters / len(clustering_result.clusters) if clustering_result.clusters else 0
        else:
            # Estimativa baseada em estrutura de diretórios
            directories = set(str(Path(doc.path).parent) for doc in doc_infos)
            fragmentation_burden = len(directories) / total_files if total_files > 0 else 0
        
        burden_factors.append(fragmentation_burden)
        
        # 2. Inconsistência de nomenclatura
        naming_inconsistency = self._calculate_naming_inconsistency(doc_infos)
        burden_factors.append(naming_inconsistency)
        
        # 3. Tamanhos muito desiguais
        sizes = [doc.size for doc in doc_infos if hasattr(doc, 'size') and doc.size]
        if sizes:
            size_variance = np.var(sizes) / (np.mean(sizes) ** 2) if np.mean(sizes) > 0 else 0
            size_burden = min(1.0, size_variance / 10)  # Normalizar
        else:
            size_burden = 0.0
        burden_factors.append(size_burden)
        
        # 4. Falta de estrutura hierárquica
        hierarchy_burden = self._calculate_hierarchy_burden(doc_infos)
        burden_factors.append(hierarchy_burden)
        
        # Média ponderada dos fatores
        weights = [0.4, 0.2, 0.2, 0.2]  # Fragmentação tem maior peso
        total_burden = sum(factor * weight for factor, weight in zip(burden_factors, weights))
        
        return max(0.0, min(1.0, total_burden))
    
    def _calculate_naming_inconsistency(self, doc_infos: List[DocumentInfo]) -> float:
        """Calcula inconsistência na nomenclatura de arquivos."""
        if len(doc_infos) <= 1:
            return 0.0
        
        # Analisar padrões de nomenclatura
        naming_patterns = {
            'snake_case': 0,
            'kebab-case': 0,
            'camelCase': 0,
            'PascalCase': 0,
            'mixed': 0
        }
        
        for doc in doc_infos:
            filename = Path(doc.path).stem
            
            if '_' in filename and '-' not in filename:
                naming_patterns['snake_case'] += 1
            elif '-' in filename and '_' not in filename:
                naming_patterns['kebab-case'] += 1
            elif filename.islower() and any(c.isupper() for c in filename):
                naming_patterns['camelCase'] += 1
            elif filename[0].isupper() and any(c.isupper() for c in filename[1:]):
                naming_patterns['PascalCase'] += 1
            else:
                naming_patterns['mixed'] += 1
        
        # Calcular inconsistência como 1 - (padrão dominante / total)
        total_files = len(doc_infos)
        dominant_pattern_count = max(naming_patterns.values())
        
        return 1.0 - (dominant_pattern_count / total_files)
    
    def _calculate_hierarchy_burden(self, doc_infos: List[DocumentInfo]) -> float:
        """Calcula burden devido à falta de estrutura hierárquica."""
        if len(doc_infos) <= 1:
            return 0.0
        
        # Analisar profundidade da estrutura de diretórios
        depths = []
        for doc in doc_infos:
            path_parts = Path(doc.path).parts
            depths.append(len(path_parts))
        
        # Estrutura muito plana ou muito profunda indica problemas
        avg_depth = np.mean(depths)
        depth_variance = np.var(depths)
        
        # Penalizar estruturas muito planas (< 2 níveis) ou muito profundas (> 5 níveis)
        if avg_depth < 2:
            depth_burden = 0.5  # Estrutura muito plana
        elif avg_depth > 5:
            depth_burden = 0.7  # Estrutura muito profunda
        else:
            depth_burden = 0.0
        
        # Penalizar alta variância na profundidade
        variance_burden = min(0.5, depth_variance / 10)
        
        return depth_burden + variance_burden
    
    def _calculate_fragmentation_penalty(self, doc_infos: List[DocumentInfo], 
                                       clustering_result: Optional[ClusteringResult]) -> float:
        """Calcula penalidade por fragmentação excessiva."""
        if not clustering_result or len(doc_infos) <= 2:
            return 0.0
        
        total_docs = len(doc_infos)
        total_clusters = len(clustering_result.clusters)
        
        # Penalizar quando há muitos clusters pequenos
        singleton_clusters = len([c for c in clustering_result.clusters if len(c.documents) == 1])
        small_clusters = len([c for c in clustering_result.clusters if len(c.documents) <= 2])
        
        # Calcular penalidades
        singleton_penalty = (singleton_clusters / total_clusters) * 0.3
        small_cluster_penalty = (small_clusters / total_clusters) * 0.2
        
        # Penalizar quando há muitos clusters em relação ao número de documentos
        cluster_ratio_penalty = 0.0
        if total_docs > 0:
            cluster_ratio = total_clusters / total_docs
            if cluster_ratio > 0.5:  # Mais de 50% dos docs em clusters próprios
                cluster_ratio_penalty = (cluster_ratio - 0.5) * 0.4
        
        total_penalty = singleton_penalty + small_cluster_penalty + cluster_ratio_penalty
        return max(0.0, min(0.5, total_penalty))  # Máximo de 50% de penalidade
    
    def _analyze_topic_distribution(self, doc_contents: List[str]) -> Dict[str, float]:
        """Analisa a distribuição de tópicos nos documentos."""
        if not SKLEARN_AVAILABLE:
            return self._basic_topic_distribution(doc_contents)
        
        try:
            # Usar TF-IDF para extrair tópicos principais
            vectorizer = TfidfVectorizer(
                max_features=50,
                stop_words='english',
                ngram_range=(1, 2),
                min_df=1
            )
            
            tfidf_matrix = vectorizer.fit_transform(doc_contents)
            feature_names = vectorizer.get_feature_names_out()
            
            # Calcular importância média de cada termo
            mean_scores = np.mean(tfidf_matrix.toarray(), axis=0)
            
            # Criar distribuição de tópicos
            topic_distribution = {}
            for i, term in enumerate(feature_names):
                if mean_scores[i] > 0:
                    topic_distribution[term] = float(mean_scores[i])
            
            # Normalizar
            total_score = sum(topic_distribution.values())
            if total_score > 0:
                topic_distribution = {k: v / total_score for k, v in topic_distribution.items()}
            
            return dict(sorted(topic_distribution.items(), key=lambda x: x[1], reverse=True)[:20])
            
        except Exception as e:
            self.logger.warning(f"Erro na análise de distribuição de tópicos: {e}")
            return self._basic_topic_distribution(doc_contents)
    
    def _basic_topic_distribution(self, doc_contents: List[str]) -> Dict[str, float]:
        """Análise básica de distribuição de tópicos."""
        all_words = []
        
        for content in doc_contents:
            words = re.findall(r'\b\w{4,}\b', content.lower())
            all_words.extend(words)
        
        word_counts = Counter(all_words)
        total_words = sum(word_counts.values())
        
        if total_words == 0:
            return {}
        
        # Retornar top 20 palavras
        top_words = dict(word_counts.most_common(20))
        return {word: count / total_words for word, count in top_words.items()}
    
    def _analyze_audience_groups(self, doc_infos: List[DocumentInfo], 
                               doc_contents: List[str]) -> Dict[str, List[str]]:
        """Analisa grupos de audiência dos documentos."""
        audience_groups = defaultdict(list)
        
        for doc, content in zip(doc_infos, doc_contents):
            audience_scores = self._identify_audience(doc, content)
            
            # Atribuir documento à audiência dominante
            if audience_scores:
                dominant_audience = max(audience_scores.items(), key=lambda x: x[1])
                if dominant_audience[1] > 0.1:  # Threshold mínimo
                    audience_groups[dominant_audience[0]].append(doc.path)
        
        return dict(audience_groups)
    
    def _analyze_purpose_categories(self, doc_infos: List[DocumentInfo], 
                                  doc_contents: List[str]) -> Dict[str, List[str]]:
        """Analisa categorias de propósito dos documentos."""
        purpose_categories = defaultdict(list)
        
        for doc, content in zip(doc_infos, doc_contents):
            purpose_scores = self._identify_purpose(doc, content)
            
            # Atribuir documento ao propósito dominante
            if purpose_scores:
                dominant_purpose = max(purpose_scores.items(), key=lambda x: x[1])
                if dominant_purpose[1] > 0.1:  # Threshold mínimo
                    purpose_categories[dominant_purpose[0]].append(doc.path)
        
        return dict(purpose_categories)
    
    def _analyze_maintenance_metrics(self, doc_infos: List[DocumentInfo]) -> Dict[str, Any]:
        """Analisa métricas detalhadas de manutenção."""
        metrics = {
            'total_documents': len(doc_infos),
            'directory_structure': {},
            'file_sizes': {},
            'naming_patterns': {},
            'maintenance_complexity': 0.0
        }
        
        # Análise de estrutura de diretórios
        directories = defaultdict(int)
        for doc in doc_infos:
            dir_path = str(Path(doc.path).parent)
            directories[dir_path] += 1
        
        metrics['directory_structure'] = {
            'unique_directories': len(directories),
            'files_per_directory': dict(directories),
            'average_files_per_dir': np.mean(list(directories.values())) if directories else 0
        }
        
        # Análise de tamanhos de arquivo
        sizes = [doc.size for doc in doc_infos if hasattr(doc, 'size') and doc.size]
        if sizes:
            metrics['file_sizes'] = {
                'min_size': min(sizes),
                'max_size': max(sizes),
                'average_size': np.mean(sizes),
                'size_variance': np.var(sizes)
            }
        
        # Análise de padrões de nomenclatura
        naming_patterns = defaultdict(int)
        for doc in doc_infos:
            filename = Path(doc.path).stem
            if '_' in filename:
                naming_patterns['snake_case'] += 1
            elif '-' in filename:
                naming_patterns['kebab-case'] += 1
            elif any(c.isupper() for c in filename):
                naming_patterns['mixed_case'] += 1
            else:
                naming_patterns['lowercase'] += 1
        
        metrics['naming_patterns'] = dict(naming_patterns)
        
        # Calcular complexidade de manutenção
        complexity_factors = [
            len(directories) / len(doc_infos) if doc_infos else 0,  # Fragmentação de diretórios
            len(naming_patterns) / 4,  # Diversidade de padrões de nomenclatura
            np.var(sizes) / (np.mean(sizes) ** 2) if sizes and np.mean(sizes) > 0 else 0  # Variância de tamanhos
        ]
        
        metrics['maintenance_complexity'] = np.mean(complexity_factors)
        
        return metrics
    
    def _analyze_fragmentation(self, doc_infos: List[DocumentInfo], 
                             clustering_result: Optional[ClusteringResult]) -> Dict[str, Any]:
        """Analisa fragmentação detalhada dos documentos."""
        analysis = {
            'total_documents': len(doc_infos),
            'fragmentation_level': 'unknown',
            'cluster_analysis': {},
            'directory_fragmentation': {},
            'recommendations': []
        }
        
        if clustering_result:
            clusters = clustering_result.clusters
            analysis['cluster_analysis'] = {
                'total_clusters': len(clusters),
                'singleton_clusters': len([c for c in clusters if len(c.documents) == 1]),
                'small_clusters': len([c for c in clusters if len(c.documents) <= 2]),
                'large_clusters': len([c for c in clusters if len(c.documents) >= 5]),
                'average_cluster_size': np.mean([len(c.documents) for c in clusters]) if clusters else 0
            }
            
            # Determinar nível de fragmentação
            singleton_ratio = analysis['cluster_analysis']['singleton_clusters'] / len(clusters) if clusters else 0
            if singleton_ratio > 0.6:
                analysis['fragmentation_level'] = 'high'
            elif singleton_ratio > 0.3:
                analysis['fragmentation_level'] = 'medium'
            else:
                analysis['fragmentation_level'] = 'low'
        
        # Análise de fragmentação de diretórios
        directories = defaultdict(int)
        for doc in doc_infos:
            dir_path = str(Path(doc.path).parent)
            directories[dir_path] += 1
        
        analysis['directory_fragmentation'] = {
            'unique_directories': len(directories),
            'single_file_directories': len([d for d, count in directories.items() if count == 1]),
            'directory_utilization': {d: count for d, count in directories.items()}
        }
        
        return analysis
    
    def _generate_coherence_recommendations(self, coherence_score: CoherenceScore,
                                          topic_distribution: Dict[str, float],
                                          audience_groups: Dict[str, List[str]],
                                          purpose_categories: Dict[str, List[str]],
                                          fragmentation_analysis: Dict[str, Any]) -> List[str]:
        """Gera recomendações baseadas na análise de coerência."""
        recommendations = []
        
        # Recomendações baseadas no score geral
        if coherence_score.overall_coherence < 0.4:
            recommendations.append("🔴 Coerência geral baixa - considere reestruturação completa")
        elif coherence_score.overall_coherence < 0.6:
            recommendations.append("🟡 Coerência moderada - melhorias pontuais recomendadas")
        else:
            recommendations.append("🟢 Boa coerência geral - manutenção preventiva")
        
        # Recomendações específicas por métrica
        if coherence_score.topic_coherence < 0.5:
            recommendations.append("📝 Baixa coerência de tópicos - consolidar documentos similares")
        
        if coherence_score.audience_similarity < 0.5:
            recommendations.append("👥 Audiências muito diversas - considere separação por público-alvo")
        
        if coherence_score.purpose_alignment < 0.5:
            recommendations.append("🎯 Propósitos desalinhados - reorganizar por função/objetivo")
        
        if coherence_score.maintenance_burden > 0.7:
            recommendations.append("⚠️ Alto burden de manutenção - simplificar estrutura")
        
        # Recomendações baseadas na fragmentação
        if fragmentation_analysis.get('fragmentation_level') == 'high':
            recommendations.append("📂 Alta fragmentação - consolidar arquivos pequenos")
        
        # Recomendações baseadas em grupos de audiência
        if len(audience_groups) > 5:
            recommendations.append("👥 Muitos grupos de audiência - considere estrutura hierárquica")
        
        # Recomendações baseadas em categorias de propósito
        if len(purpose_categories) > 4:
            recommendations.append("🎯 Muitas categorias de propósito - simplificar taxonomia")
        
        return recommendations

def create_coherence_report(analysis: DocumentCoherenceAnalysis) -> str:
    """Cria um relatório detalhado da análise de coerência."""
    report_lines = []
    
    report_lines.append("# Relatório de Coerência Informacional")
    report_lines.append("")
    
    # Score geral
    score = analysis.coherence_score
    report_lines.append("## Score de Coerência Geral")
    report_lines.append("")
    report_lines.append(f"**Score Geral:** {score.overall_coherence:.3f}")
    report_lines.append("")
    report_lines.append("### Componentes:")
    report_lines.append(f"- **Coerência de Tópicos:** {score.topic_coherence:.3f}")
    report_lines.append(f"- **Similaridade de Audiência:** {score.audience_similarity:.3f}")
    report_lines.append(f"- **Alinhamento de Propósito:** {score.purpose_alignment:.3f}")
    report_lines.append(f"- **Burden de Manutenção:** {score.maintenance_burden:.3f}")
    report_lines.append(f"- **Penalidade por Fragmentação:** {score.fragmentation_penalty:.3f}")
    report_lines.append("")
    
    # Distribuição de tópicos
    if analysis.topic_distribution:
        report_lines.append("## Distribuição de Tópicos")
        report_lines.append("")
        for topic, weight in list(analysis.topic_distribution.items())[:10]:
            report_lines.append(f"- **{topic}:** {weight:.3f}")
        report_lines.append("")
    
    # Grupos de audiência
    if analysis.audience_groups:
        report_lines.append("## Grupos de Audiência")
        report_lines.append("")
        for audience, docs in analysis.audience_groups.items():
            report_lines.append(f"### {audience.title()} ({len(docs)} documentos)")
            for doc in docs[:5]:  # Limitar a 5 documentos por grupo
                report_lines.append(f"- {doc}")
            if len(docs) > 5:
                report_lines.append(f"- ... e mais {len(docs) - 5} documentos")
            report_lines.append("")
    
    # Categorias de propósito
    if analysis.purpose_categories:
        report_lines.append("## Categorias de Propósito")
        report_lines.append("")
        for purpose, docs in analysis.purpose_categories.items():
            report_lines.append(f"### {purpose.title()} ({len(docs)} documentos)")
            for doc in docs[:5]:
                report_lines.append(f"- {doc}")
            if len(docs) > 5:
                report_lines.append(f"- ... e mais {len(docs) - 5} documentos")
            report_lines.append("")
    
    # Análise de fragmentação
    if analysis.fragmentation_analysis:
        frag = analysis.fragmentation_analysis
        report_lines.append("## Análise de Fragmentação")
        report_lines.append("")
        report_lines.append(f"- **Nível de Fragmentação:** {frag.get('fragmentation_level', 'unknown')}")
        report_lines.append(f"- **Total de Documentos:** {frag.get('total_documents', 0)}")
        
        if 'cluster_analysis' in frag:
            cluster_info = frag['cluster_analysis']
            report_lines.append(f"- **Total de Clusters:** {cluster_info.get('total_clusters', 0)}")
            report_lines.append(f"- **Clusters Isolados:** {cluster_info.get('singleton_clusters', 0)}")
            report_lines.append(f"- **Tamanho Médio do Cluster:** {cluster_info.get('average_cluster_size', 0):.1f}")
        
        report_lines.append("")
    
    # Recomendações
    if analysis.recommendations:
        report_lines.append("## Recomendações")
        report_lines.append("")
        for rec in analysis.recommendations:
            report_lines.append(f"- {rec}")
        report_lines.append("")
    
    return "\n".join(report_lines)