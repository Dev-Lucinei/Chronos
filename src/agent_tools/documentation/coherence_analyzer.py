"""Analisador de coerência informacional para documentos."""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from pathlib import Path
from typing import List, Dict, Any, Tuple
import re
from collections import Counter
import math


class CoherenceAnalyzer:
    """Analisador de coerência informacional entre documentos."""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=500,
            stop_words='english',
            ngram_range=(1, 2)
        )
    
    def extract_topics_from_text(self, text: str) -> List[str]:
        """Extrair tópicos principais do texto."""
        # Remover formatação markdown
        clean_text = re.sub(r'```.*?```', '', text, flags=re.DOTALL)
        clean_text = re.sub(r'`[^`]+`', '', clean_text)
        clean_text = re.sub(r'#+ (.+)', r'\1', clean_text)
        
        # Extrair seções/títulos
        sections = re.findall(r'^#+\s*(.+)$', text, re.MULTILINE)
        
        # Extrair palavras-chave importantes
        keywords = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', clean_text)
        
        # Combinar seções e palavras-chave
        topics = sections + keywords
        
        # Filtrar e limpar
        topics = [topic.strip().lower() for topic in topics if len(topic.strip()) > 2]
        
        return list(set(topics))
    
    def calculate_topic_overlap(self, topics1: List[str], topics2: List[str]) -> float:
        """Calcular sobreposição de tópicos entre dois conjuntos."""
        if not topics1 or not topics2:
            return 0.0
        
        set1 = set(topics1)
        set2 = set(topics2)
        
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        
        return intersection / union if union > 0 else 0.0
    
    def calculate_coherence_score(self, documents: List[str]) -> float:
        """Calcular score de coerência baseado em sobreposição de tópicos."""
        if len(documents) < 2:
            return 0.0
        
        # Extrair tópicos de cada documento
        all_topics = []
        for doc in documents:
            topics = self.extract_topics_from_text(doc)
            all_topics.append(topics)
        
        # Calcular sobreposições par a par
        total_overlap = 0.0
        comparisons = 0
        
        for i in range(len(all_topics)):
            for j in range(i + 1, len(all_topics)):
                overlap = self.calculate_topic_overlap(all_topics[i], all_topics[j])
                total_overlap += overlap
                comparisons += 1
        
        return total_overlap / comparisons if comparisons > 0 else 0.0
    
    def analyze_audience_similarity(self, documents: List[str]) -> Dict[str, Any]:
        """Analisar similaridade de audiência entre documentos."""
        audience_indicators = {
            'technical': ['api', 'code', 'implementation', 'algorithm', 'function', 'class', 'method'],
            'user': ['guide', 'tutorial', 'how to', 'step', 'example', 'usage'],
            'business': ['requirement', 'specification', 'business', 'process', 'workflow'],
            'executive': ['summary', 'overview', 'report', 'metrics', 'performance']
        }
        
        doc_audiences = []
        
        for doc in documents:
            doc_lower = doc.lower()
            audience_scores = {}
            
            for audience, indicators in audience_indicators.items():
                score = sum(1 for indicator in indicators if indicator in doc_lower)
                audience_scores[audience] = score
            
            # Determinar audiência principal
            main_audience = max(audience_scores, key=audience_scores.get)
            doc_audiences.append({
                'main_audience': main_audience,
                'scores': audience_scores,
                'confidence': audience_scores[main_audience] / max(sum(audience_scores.values()), 1)
            })
        
        # Calcular similaridade de audiência
        audience_types = [doc['main_audience'] for doc in doc_audiences]
        audience_counter = Counter(audience_types)
        
        # Calcular coerência de audiência
        most_common_audience = audience_counter.most_common(1)[0] if audience_counter else ('unknown', 0)
        audience_coherence = most_common_audience[1] / len(documents) if documents else 0.0
        
        return {
            'document_audiences': doc_audiences,
            'audience_distribution': dict(audience_counter),
            'primary_audience': most_common_audience[0],
            'audience_coherence': audience_coherence
        }
    
    def analyze_purpose_similarity(self, documents: List[str]) -> Dict[str, Any]:
        """Analisar similaridade de propósito entre documentos."""
        purpose_indicators = {
            'documentation': ['document', 'describe', 'explain', 'overview'],
            'instruction': ['how to', 'step', 'guide', 'tutorial', 'install', 'setup'],
            'reference': ['api', 'reference', 'specification', 'parameter', 'return'],
            'analysis': ['analysis', 'report', 'metrics', 'performance', 'evaluation'],
            'planning': ['plan', 'roadmap', 'milestone', 'timeline', 'schedule']
        }
        
        doc_purposes = []
        
        for doc in documents:
            doc_lower = doc.lower()
            purpose_scores = {}
            
            for purpose, indicators in purpose_indicators.items():
                score = sum(1 for indicator in indicators if indicator in doc_lower)
                purpose_scores[purpose] = score
            
            # Determinar propósito principal
            main_purpose = max(purpose_scores, key=purpose_scores.get)
            doc_purposes.append({
                'main_purpose': main_purpose,
                'scores': purpose_scores,
                'confidence': purpose_scores[main_purpose] / max(sum(purpose_scores.values()), 1)
            })
        
        # Calcular similaridade de propósito
        purpose_types = [doc['main_purpose'] for doc in doc_purposes]
        purpose_counter = Counter(purpose_types)
        
        # Calcular coerência de propósito
        most_common_purpose = purpose_counter.most_common(1)[0] if purpose_counter else ('unknown', 0)
        purpose_coherence = most_common_purpose[1] / len(documents) if documents else 0.0
        
        return {
            'document_purposes': doc_purposes,
            'purpose_distribution': dict(purpose_counter),
            'primary_purpose': most_common_purpose[0],
            'purpose_coherence': purpose_coherence
        }
    
    def calculate_maintenance_burden(self, file_paths: List[str]) -> Dict[str, Any]:
        """Calcular burden de manutenção por fragmentação."""
        if not file_paths:
            return {'total_burden': 0, 'fragmentation_score': 0, 'file_burdens': {}}
        
        file_burdens = {}
        total_size = 0
        
        for file_path in file_paths:
            try:
                path = Path(file_path)
                if path.exists():
                    size = path.stat().st_size
                    content = path.read_text(encoding='utf-8')
                    
                    # Calcular complexidade do arquivo
                    lines = len(content.split('\n'))
                    sections = len(re.findall(r'^#+', content, re.MULTILINE))
                    links = len(re.findall(r'\[([^\]]+)\]\([^)]+\)', content))
                    
                    # Score de burden baseado em tamanho, complexidade e links
                    burden_score = (size / 1000) + (lines / 10) + (sections * 2) + (links * 1.5)
                    
                    file_burdens[file_path] = {
                        'size_bytes': size,
                        'lines': lines,
                        'sections': sections,
                        'links': links,
                        'burden_score': burden_score
                    }
                    
                    total_size += size
                    
            except Exception as e:
                print(f"Erro ao analisar {file_path}: {e}")
                file_burdens[file_path] = {'burden_score': 0}
        
        # Calcular score de fragmentação
        num_files = len(file_paths)
        avg_file_size = total_size / num_files if num_files > 0 else 0
        
        # Fragmentação é maior quando há muitos arquivos pequenos
        fragmentation_score = num_files / max(avg_file_size / 1000, 1)
        
        total_burden = sum(fb.get('burden_score', 0) for fb in file_burdens.values())
        
        return {
            'total_burden': total_burden,
            'fragmentation_score': fragmentation_score,
            'file_burdens': file_burdens,
            'average_file_size': avg_file_size,
            'total_files': num_files
        }
    
    def generate_coherence_report(self, file_paths: List[str]) -> Dict[str, Any]:
        """Gerar relatório completo de coerência informacional."""
        documents = []
        valid_paths = []
        
        # Carregar documentos
        for file_path in file_paths:
            try:
                content = Path(file_path).read_text(encoding='utf-8')
                documents.append(content)
                valid_paths.append(file_path)
            except Exception as e:
                print(f"Erro ao carregar {file_path}: {e}")
        
        if not documents:
            return {'error': 'Nenhum documento válido encontrado'}
        
        # Calcular métricas de coerência
        coherence_score = self.calculate_coherence_score(documents)
        audience_analysis = self.analyze_audience_similarity(documents)
        purpose_analysis = self.analyze_purpose_similarity(documents)
        maintenance_burden = self.calculate_maintenance_burden(valid_paths)
        
        # Calcular score geral de coerência
        overall_coherence = (
            coherence_score * 0.4 +
            audience_analysis['audience_coherence'] * 0.3 +
            purpose_analysis['purpose_coherence'] * 0.3
        )
        
        return {
            'overall_coherence': overall_coherence,
            'topic_coherence': coherence_score,
            'audience_analysis': audience_analysis,
            'purpose_analysis': purpose_analysis,
            'maintenance_burden': maintenance_burden,
            'total_documents': len(documents),
            'consolidation_potential': 1.0 - overall_coherence,  # Quanto menor coerência, maior potencial
            'recommendations': self._generate_coherence_recommendations(
                overall_coherence, audience_analysis, purpose_analysis, maintenance_burden
            )
        }
    
    def _generate_coherence_recommendations(self, coherence: float, audience: Dict, purpose: Dict, burden: Dict) -> List[str]:
        """Gerar recomendações baseadas na análise de coerência."""
        recommendations = []
        
        if coherence < 0.3:
            recommendations.append("Baixa coerência detectada - considere consolidação urgente")
        elif coherence < 0.6:
            recommendations.append("Coerência moderada - avalie oportunidades de consolidação")
        
        if audience['audience_coherence'] < 0.7:
            recommendations.append(f"Múltiplas audiências detectadas - considere separar por audiência")
        
        if purpose['purpose_coherence'] < 0.7:
            recommendations.append("Múltiplos propósitos detectados - considere reorganização por propósito")
        
        if burden['fragmentation_score'] > 10:
            recommendations.append("Alta fragmentação detectada - consolidação pode reduzir burden de manutenção")
        
        if not recommendations:
            recommendations.append("Boa coerência informacional - manter estrutura atual")
        
        return recommendations