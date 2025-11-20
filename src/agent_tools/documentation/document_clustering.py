"""Sistema de clustering de documentos para consolidação."""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.metrics.pairwise import cosine_similarity
from pathlib import Path
from typing import List, Dict, Any, Tuple
import re


class DocumentClustering:
    """Sistema de clustering para agrupamento de documentos relacionados."""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        self.lda_model = None
        
    def preprocess_text(self, text: str) -> str:
        """Pré-processar texto para análise."""
        # Remover markdown e formatação
        text = re.sub(r'```.*?```', '', text, flags=re.DOTALL)
        text = re.sub(r'`[^`]+`', '', text)
        text = re.sub(r'#+ ', '', text)
        text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
        
        # Limpar caracteres especiais
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip().lower()
    
    def extract_document_features(self, files: List[str]) -> Dict[str, Any]:
        """Extrair features dos documentos."""
        documents = []
        file_paths = []
        
        for file_path in files:
            try:
                content = Path(file_path).read_text(encoding='utf-8')
                processed_content = self.preprocess_text(content)
                
                if processed_content:  # Só adicionar se não estiver vazio
                    documents.append(processed_content)
                    file_paths.append(file_path)
            except Exception as e:
                print(f"Erro ao processar {file_path}: {e}")
                continue
        
        if not documents:
            return {"documents": [], "file_paths": [], "tfidf_matrix": None}
        
        # Criar matriz TF-IDF
        tfidf_matrix = self.vectorizer.fit_transform(documents)
        
        return {
            "documents": documents,
            "file_paths": file_paths,
            "tfidf_matrix": tfidf_matrix,
            "feature_names": self.vectorizer.get_feature_names_out()
        }
    
    def perform_kmeans_clustering(self, tfidf_matrix, num_clusters: int = 5) -> Dict[int, List[int]]:
        """Executar clustering K-means."""
        if tfidf_matrix is None or tfidf_matrix.shape[0] < num_clusters:
            return {}
        
        kmeans = KMeans(n_clusters=num_clusters, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(tfidf_matrix)
        
        # Organizar por clusters
        clusters = {}
        for idx, label in enumerate(cluster_labels):
            if label not in clusters:
                clusters[label] = []
            clusters[label].append(idx)
        
        return clusters
    
    def perform_hierarchical_clustering(self, tfidf_matrix, num_clusters: int = 5) -> Dict[int, List[int]]:
        """Executar clustering hierárquico."""
        if tfidf_matrix is None or tfidf_matrix.shape[0] < 2:
            return {}
        
        # Usar clustering aglomerativo
        clustering = AgglomerativeClustering(
            n_clusters=min(num_clusters, tfidf_matrix.shape[0]),
            linkage='ward'
        )
        
        # Converter para matriz densa se necessário
        if hasattr(tfidf_matrix, 'toarray'):
            matrix_dense = tfidf_matrix.toarray()
        else:
            matrix_dense = tfidf_matrix
        
        cluster_labels = clustering.fit_predict(matrix_dense)
        
        # Organizar por clusters
        clusters = {}
        for idx, label in enumerate(cluster_labels):
            if label not in clusters:
                clusters[label] = []
            clusters[label].append(idx)
        
        return clusters
    
    def perform_topic_modeling(self, tfidf_matrix, num_topics: int = 5) -> Dict[str, Any]:
        """Executar topic modeling usando LDA."""
        if tfidf_matrix is None or tfidf_matrix.shape[0] < 2:
            return {"topics": [], "document_topics": []}
        
        # LDA funciona melhor com contagens, não TF-IDF
        # Mas vamos usar TF-IDF mesmo assim para simplicidade
        self.lda_model = LatentDirichletAllocation(
            n_components=min(num_topics, tfidf_matrix.shape[0]),
            random_state=42,
            max_iter=10
        )
        
        document_topics = self.lda_model.fit_transform(tfidf_matrix)
        
        # Extrair tópicos principais
        feature_names = self.vectorizer.get_feature_names_out()
        topics = []
        
        for topic_idx, topic in enumerate(self.lda_model.components_):
            top_words_idx = topic.argsort()[-10:][::-1]
            top_words = [feature_names[i] for i in top_words_idx]
            topics.append({
                "id": topic_idx,
                "words": top_words,
                "weights": topic[top_words_idx].tolist()
            })
        
        return {
            "topics": topics,
            "document_topics": document_topics,
            "topic_assignments": document_topics.argmax(axis=1).tolist()
        }
    
    def analyze_cross_references(self, files: List[str]) -> Dict[str, List[str]]:
        """Analisar cross-references entre documentos."""
        cross_refs = {}
        
        for file_path in files:
            try:
                content = Path(file_path).read_text(encoding='utf-8')
                refs = []
                
                # Procurar por links markdown
                markdown_links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', content)
                for link_text, link_url in markdown_links:
                    if not link_url.startswith(('http', 'https', 'mailto')):
                        refs.append(link_url)
                
                # Procurar por referências a outros arquivos
                file_refs = re.findall(r'(?:see|refer|check|view)\s+([a-zA-Z0-9_.-]+\.(?:md|py|txt))', content, re.IGNORECASE)
                refs.extend(file_refs)
                
                cross_refs[file_path] = list(set(refs))
                
            except Exception as e:
                print(f"Erro ao analisar cross-references em {file_path}: {e}")
                cross_refs[file_path] = []
        
        return cross_refs
    
    def calculate_cluster_coherence(self, cluster_docs: List[str]) -> float:
        """Calcular coerência de um cluster."""
        if len(cluster_docs) < 2:
            return 0.0
        
        # Calcular similaridade média entre documentos do cluster
        tfidf_matrix = self.vectorizer.fit_transform(cluster_docs)
        similarity_matrix = cosine_similarity(tfidf_matrix)
        
        # Calcular média das similaridades (excluindo diagonal)
        total_similarity = 0.0
        count = 0
        
        for i in range(len(cluster_docs)):
            for j in range(i + 1, len(cluster_docs)):
                total_similarity += similarity_matrix[i][j]
                count += 1
        
        return total_similarity / count if count > 0 else 0.0
    
    def generate_document_clusters(self, files: List[str], method: str = "kmeans", num_clusters: int = 5) -> Dict[str, Any]:
        """Gerar clusters de documentos."""
        # Extrair features
        features = self.extract_document_features(files)
        
        if not features["documents"]:
            return {"clusters": {}, "method": method, "coherence_scores": {}}
        
        tfidf_matrix = features["tfidf_matrix"]
        file_paths = features["file_paths"]
        
        # Executar clustering
        if method == "kmeans":
            cluster_indices = self.perform_kmeans_clustering(tfidf_matrix, num_clusters)
        elif method == "hierarchical":
            cluster_indices = self.perform_hierarchical_clustering(tfidf_matrix, num_clusters)
        else:
            raise ValueError(f"Método de clustering não suportado: {method}")
        
        # Converter índices para paths de arquivos
        clusters = {}
        coherence_scores = {}
        
        for cluster_id, indices in cluster_indices.items():
            cluster_files = [file_paths[i] for i in indices]
            cluster_docs = [features["documents"][i] for i in indices]
            
            clusters[cluster_id] = {
                "files": cluster_files,
                "size": len(cluster_files),
                "coherence": self.calculate_cluster_coherence(cluster_docs)
            }
            
            coherence_scores[cluster_id] = clusters[cluster_id]["coherence"]
        
        # Analisar cross-references
        cross_refs = self.analyze_cross_references(files)
        
        # Executar topic modeling
        topic_analysis = self.perform_topic_modeling(tfidf_matrix)
        
        return {
            "clusters": clusters,
            "method": method,
            "coherence_scores": coherence_scores,
            "cross_references": cross_refs,
            "topic_analysis": topic_analysis,
            "total_files": len(files),
            "clustered_files": len(file_paths)
        }