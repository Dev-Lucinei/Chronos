#!/usr/bin/env python3
"""
Sistema de Análise Estrutural para Detecção de Duplicações e Redundâncias.

Este módulo implementa algoritmos para identificar:
- Duplicação literal de conteúdo
- Redundância semântica entre documentos
- Obsolescência funcional de artefatos
- Fragmentação de documentação

Conforme especificado nos requisitos de otimização estrutural.
"""

import os
import re
import hashlib
import difflib
from pathlib import Path
from typing import Dict, List, Tuple, Set, Optional
from dataclasses import dataclass, field
from collections import defaultdict, Counter
import json
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

@dataclass
class DuplicationResult:
    """Resultado de análise de duplicação literal."""
    file1: str
    file2: str
    similarity_score: float
    duplicate_lines: List[Tuple[int, int, str]]
    hash_matches: List[str]
    severity: str  # 'exact', 'near-exact', 'partial'

@dataclass
class SemanticRedundancy:
    """Resultado de análise de redundância semântica."""
    file1: str
    file2: str
    semantic_score: float
    overlapping_concepts: List[str]
    redundant_sections: List[Tuple[str, str]]
    consolidation_recommendation: str

@dataclass
class ObsolescenceResult:
    """Resultado de análise de obsolescência funcional."""
    file_path: str
    obsolescence_score: float
    last_modified: datetime
    usage_indicators: Dict[str, int]
    replacement_candidates: List[str]
    confidence_level: str

@dataclass
class FragmentationAnalysis:
    """Resultado de análise de fragmentação."""
    topic_cluster: str
    fragmented_files: List[str]
    coherence_score: float
    consolidation_target: str
    merge_recommendations: List[Dict[str, str]]

class StructuralAnalyzer:
    """Sistema principal de análise estrutural."""
    
    def __init__(self, project_root: str = "."):
        """
        Inicializa o analisador estrutural.
        
        Args:
            project_root: Diretório raiz do projeto
        """
        self.project_root = Path(project_root)
        self.file_hashes: Dict[str, str] = {}
        self.content_cache: Dict[str, str] = {}
        self.analysis_results = {
            'duplications': [],
            'semantic_redundancies': [],
            'obsolescence': [],
            'fragmentations': []
        }
        
        # Configurações de threshold
        self.similarity_threshold_exact = 0.95
        self.similarity_threshold_near = 0.85
        self.semantic_threshold = 0.70
        self.coherence_threshold = 0.60
        self.obsolescence_days = 90
        
    def analyze_project(self) -> Dict[str, List]:
        """
        Executa análise estrutural completa do projeto.
        
        Returns:
            Dicionário com todos os resultados de análise
        """
        logger.info("Iniciando análise estrutural do projeto")
        
        # 1. Escaneia todos os arquivos relevantes
        files = self._scan_project_files()
        logger.info(f"Encontrados {len(files)} arquivos para análise")
        
        # 2. Calcula hashes e carrega conteúdo
        self._calculate_file_hashes(files)
        
        # 3. Detecta duplicações literais
        self._detect_literal_duplications(files)
        
        # 4. Analisa redundância semântica
        self._analyze_semantic_redundancy(files)
        
        # 5. Identifica obsolescência funcional
        self._detect_functional_obsolescence(files)
        
        # 6. Analisa fragmentação de documentos
        self._analyze_document_fragmentation(files)
        
        logger.info("Análise estrutural concluída")
        return self.analysis_results
    
    def _scan_project_files(self) -> List[Path]:
        """
        Escaneia arquivos do projeto para análise.
        
        Returns:
            Lista de caminhos de arquivos relevantes
        """
        files = []
        
        # Padrões de arquivos para incluir
        include_patterns = [
            "*.md", "*.py", "*.txt", "*.rst", "*.json", "*.yaml", "*.yml"
        ]
        
        # Diretórios para excluir
        exclude_dirs = {
            ".git", ".venv", "venv", "__pycache__", ".pytest_cache",
            "node_modules", ".optimization_cache", "agent_tools_toolkit.egg-info"
        }
        
        for pattern in include_patterns:
            for file_path in self.project_root.rglob(pattern):
                # Verifica se não está em diretório excluído
                if not any(excluded in file_path.parts for excluded in exclude_dirs):
                    files.append(file_path)
        
        return files
    
    def _calculate_file_hashes(self, files: List[Path]) -> None:
        """
        Calcula hashes MD5 para todos os arquivos.
        
        Args:
            files: Lista de arquivos para processar
        """
        for file_path in files:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    self.content_cache[str(file_path)] = content
                    
                    # Hash do conteúdo completo
                    file_hash = hashlib.md5(content.encode('utf-8')).hexdigest()
                    self.file_hashes[str(file_path)] = file_hash
                    
            except (OSError, UnicodeDecodeError) as e:
                logger.warning(f"Erro ao processar arquivo {file_path}: {e}")
    
    def _detect_literal_duplications(self, files: List[Path]) -> None:
        """
        Detecta duplicações literais usando algoritmos de hash e similaridade.
        
        Args:
            files: Lista de arquivos para analisar
        """
        logger.info("Detectando duplicações literais")
        
        # Agrupa arquivos por hash (duplicatas exatas)
        hash_groups = defaultdict(list)
        for file_path, file_hash in self.file_hashes.items():
            hash_groups[file_hash].append(file_path)
        
        # Processa grupos com múltiplos arquivos (duplicatas exatas)
        for file_hash, file_list in hash_groups.items():
            if len(file_list) > 1:
                for i in range(len(file_list)):
                    for j in range(i + 1, len(file_list)):
                        duplication = DuplicationResult(
                            file1=file_list[i],
                            file2=file_list[j],
                            similarity_score=1.0,
                            duplicate_lines=[],
                            hash_matches=[file_hash],
                            severity='exact'
                        )
                        self.analysis_results['duplications'].append(duplication)
        
        # Analisa similaridade entre arquivos diferentes
        file_paths = list(files)
        for i in range(len(file_paths)):
            for j in range(i + 1, len(file_paths)):
                file1, file2 = str(file_paths[i]), str(file_paths[j])
                
                # Pula se já são duplicatas exatas
                if self.file_hashes[file1] == self.file_hashes[file2]:
                    continue
                
                similarity = self._calculate_text_similarity(file1, file2)
                
                if similarity >= self.similarity_threshold_near:
                    severity = 'near-exact' if similarity >= self.similarity_threshold_exact else 'partial'
                    
                    duplicate_lines = self._find_duplicate_lines(file1, file2)
                    
                    duplication = DuplicationResult(
                        file1=file1,
                        file2=file2,
                        similarity_score=similarity,
                        duplicate_lines=duplicate_lines,
                        hash_matches=[],
                        severity=severity
                    )
                    self.analysis_results['duplications'].append(duplication)
    
    def _calculate_text_similarity(self, file1: str, file2: str) -> float:
        """
        Calcula similaridade textual usando algoritmo de Levenshtein.
        
        Args:
            file1: Caminho do primeiro arquivo
            file2: Caminho do segundo arquivo
            
        Returns:
            Score de similaridade (0.0 a 1.0)
        """
        content1 = self.content_cache.get(file1, "")
        content2 = self.content_cache.get(file2, "")
        
        if not content1 or not content2:
            return 0.0
        
        # Normaliza conteúdo (remove espaços extras, quebras de linha)
        normalized1 = re.sub(r'\s+', ' ', content1.strip().lower())
        normalized2 = re.sub(r'\s+', ' ', content2.strip().lower())
        
        # Calcula similaridade usando difflib
        similarity = difflib.SequenceMatcher(None, normalized1, normalized2).ratio()
        
        return similarity
    
    def _find_duplicate_lines(self, file1: str, file2: str) -> List[Tuple[int, int, str]]:
        """
        Encontra linhas duplicadas entre dois arquivos.
        
        Args:
            file1: Caminho do primeiro arquivo
            file2: Caminho do segundo arquivo
            
        Returns:
            Lista de tuplas (linha_file1, linha_file2, conteúdo)
        """
        content1 = self.content_cache.get(file1, "").splitlines()
        content2 = self.content_cache.get(file2, "").splitlines()
        
        duplicate_lines = []
        
        for i, line1 in enumerate(content1):
            line1_clean = line1.strip()
            if len(line1_clean) < 10:  # Ignora linhas muito curtas
                continue
                
            for j, line2 in enumerate(content2):
                line2_clean = line2.strip()
                if line1_clean == line2_clean:
                    duplicate_lines.append((i + 1, j + 1, line1_clean))
        
        return duplicate_lines
    
    def _analyze_semantic_redundancy(self, files: List[Path]) -> None:
        """
        Analisa redundância semântica entre documentos.
        
        Args:
            files: Lista de arquivos para analisar
        """
        logger.info("Analisando redundância semântica")
        
        # Foca em arquivos de documentação
        doc_files = [f for f in files if f.suffix in ['.md', '.rst', '.txt']]
        
        for i in range(len(doc_files)):
            for j in range(i + 1, len(doc_files)):
                file1, file2 = str(doc_files[i]), str(doc_files[j])
                
                semantic_score = self._calculate_semantic_similarity(file1, file2)
                
                if semantic_score >= self.semantic_threshold:
                    overlapping_concepts = self._extract_overlapping_concepts(file1, file2)
                    redundant_sections = self._find_redundant_sections(file1, file2)
                    
                    recommendation = self._generate_consolidation_recommendation(
                        file1, file2, semantic_score
                    )
                    
                    redundancy = SemanticRedundancy(
                        file1=file1,
                        file2=file2,
                        semantic_score=semantic_score,
                        overlapping_concepts=overlapping_concepts,
                        redundant_sections=redundant_sections,
                        consolidation_recommendation=recommendation
                    )
                    self.analysis_results['semantic_redundancies'].append(redundancy)
    
    def _calculate_semantic_similarity(self, file1: str, file2: str) -> float:
        """
        Calcula similaridade semântica entre dois documentos.
        
        Args:
            file1: Caminho do primeiro arquivo
            file2: Caminho do segundo arquivo
            
        Returns:
            Score de similaridade semântica (0.0 a 1.0)
        """
        content1 = self.content_cache.get(file1, "")
        content2 = self.content_cache.get(file2, "")
        
        # Extrai conceitos-chave (títulos, palavras importantes)
        concepts1 = self._extract_key_concepts(content1)
        concepts2 = self._extract_key_concepts(content2)
        
        if not concepts1 or not concepts2:
            return 0.0
        
        # Calcula interseção de conceitos
        common_concepts = set(concepts1) & set(concepts2)
        total_concepts = set(concepts1) | set(concepts2)
        
        if not total_concepts:
            return 0.0
        
        # Score baseado na proporção de conceitos comuns
        semantic_score = len(common_concepts) / len(total_concepts)
        
        return semantic_score
    
    def _extract_key_concepts(self, content: str) -> List[str]:
        """
        Extrai conceitos-chave de um documento.
        
        Args:
            content: Conteúdo do documento
            
        Returns:
            Lista de conceitos identificados
        """
        concepts = []
        
        # Extrai títulos markdown
        title_pattern = r'^#+\s+(.+)$'
        titles = re.findall(title_pattern, content, re.MULTILINE)
        concepts.extend([title.lower().strip() for title in titles])
        
        # Extrai palavras em negrito/itálico
        emphasis_pattern = r'\*\*([^*]+)\*\*|\*([^*]+)\*'
        emphasized = re.findall(emphasis_pattern, content)
        for match in emphasized:
            word = match[0] or match[1]
            concepts.append(word.lower().strip())
        
        # Extrai termos técnicos (palavras com underscore ou camelCase)
        technical_pattern = r'\b[a-z]+_[a-z_]+\b|\b[a-z]+[A-Z][a-zA-Z]*\b'
        technical_terms = re.findall(technical_pattern, content)
        concepts.extend([term.lower() for term in technical_terms])
        
        return list(set(concepts))  # Remove duplicatas
    
    def _extract_overlapping_concepts(self, file1: str, file2: str) -> List[str]:
        """
        Extrai conceitos que se sobrepõem entre dois arquivos.
        
        Args:
            file1: Caminho do primeiro arquivo
            file2: Caminho do segundo arquivo
            
        Returns:
            Lista de conceitos sobrepostos
        """
        content1 = self.content_cache.get(file1, "")
        content2 = self.content_cache.get(file2, "")
        
        concepts1 = set(self._extract_key_concepts(content1))
        concepts2 = set(self._extract_key_concepts(content2))
        
        return list(concepts1 & concepts2)
    
    def _find_redundant_sections(self, file1: str, file2: str) -> List[Tuple[str, str]]:
        """
        Encontra seções redundantes entre dois arquivos.
        
        Args:
            file1: Caminho do primeiro arquivo
            file2: Caminho do segundo arquivo
            
        Returns:
            Lista de tuplas (seção_file1, seção_file2)
        """
        content1 = self.content_cache.get(file1, "")
        content2 = self.content_cache.get(file2, "")
        
        # Extrai seções por títulos
        sections1 = self._extract_sections(content1)
        sections2 = self._extract_sections(content2)
        
        redundant_sections = []
        
        for title1, content_sec1 in sections1.items():
            for title2, content_sec2 in sections2.items():
                # Verifica similaridade entre seções
                similarity = difflib.SequenceMatcher(
                    None, content_sec1.lower(), content_sec2.lower()
                ).ratio()
                
                if similarity > 0.7:  # Threshold para seções similares
                    redundant_sections.append((title1, title2))
        
        return redundant_sections
    
    def _extract_sections(self, content: str) -> Dict[str, str]:
        """
        Extrai seções de um documento markdown.
        
        Args:
            content: Conteúdo do documento
            
        Returns:
            Dicionário título -> conteúdo da seção
        """
        sections = {}
        lines = content.split('\n')
        current_title = None
        current_content = []
        
        for line in lines:
            # Detecta título
            title_match = re.match(r'^#+\s+(.+)$', line)
            if title_match:
                # Salva seção anterior
                if current_title:
                    sections[current_title] = '\n'.join(current_content)
                
                # Inicia nova seção
                current_title = title_match.group(1).strip()
                current_content = []
            else:
                if current_title:
                    current_content.append(line)
        
        # Salva última seção
        if current_title:
            sections[current_title] = '\n'.join(current_content)
        
        return sections
    
    def _generate_consolidation_recommendation(self, file1: str, file2: str, 
                                             semantic_score: float) -> str:
        """
        Gera recomendação de consolidação para arquivos redundantes.
        
        Args:
            file1: Caminho do primeiro arquivo
            file2: Caminho do segundo arquivo
            semantic_score: Score de similaridade semântica
            
        Returns:
            Recomendação de consolidação
        """
        if semantic_score > 0.9:
            return f"MERGE: Consolidar {file1} e {file2} em documento único"
        elif semantic_score > 0.8:
            return f"RESTRUCTURE: Reorganizar conteúdo comum entre {file1} e {file2}"
        else:
            return f"CROSS_REFERENCE: Adicionar referências cruzadas entre {file1} e {file2}"
    
    def _detect_functional_obsolescence(self, files: List[Path]) -> None:
        """
        Detecta obsolescência funcional de artefatos.
        
        Args:
            files: Lista de arquivos para analisar
        """
        logger.info("Detectando obsolescência funcional")
        
        current_time = datetime.now()
        obsolescence_threshold = current_time - timedelta(days=self.obsolescence_days)
        
        for file_path in files:
            try:
                # Verifica timestamp de modificação
                stat = file_path.stat()
                last_modified = datetime.fromtimestamp(stat.st_mtime)
                
                # Analisa indicadores de uso
                usage_indicators = self._analyze_usage_indicators(str(file_path))
                
                # Calcula score de obsolescência
                obsolescence_score = self._calculate_obsolescence_score(
                    last_modified, usage_indicators, current_time
                )
                
                # Encontra candidatos de substituição
                replacement_candidates = self._find_replacement_candidates(str(file_path))
                
                # Determina nível de confiança
                confidence_level = self._determine_confidence_level(
                    obsolescence_score, usage_indicators
                )
                
                if obsolescence_score > 0.5:  # Threshold para obsolescência
                    obsolescence = ObsolescenceResult(
                        file_path=str(file_path),
                        obsolescence_score=obsolescence_score,
                        last_modified=last_modified,
                        usage_indicators=usage_indicators,
                        replacement_candidates=replacement_candidates,
                        confidence_level=confidence_level
                    )
                    self.analysis_results['obsolescence'].append(obsolescence)
                    
            except (OSError, ValueError) as e:
                logger.warning(f"Erro ao analisar obsolescência de {file_path}: {e}")
    
    def _analyze_usage_indicators(self, file_path: str) -> Dict[str, int]:
        """
        Analisa indicadores de uso de um arquivo.
        
        Args:
            file_path: Caminho do arquivo
            
        Returns:
            Dicionário com indicadores de uso
        """
        indicators = {
            'references_in_code': 0,
            'references_in_docs': 0,
            'imports': 0,
            'function_calls': 0
        }
        
        filename = Path(file_path).name
        stem = Path(file_path).stem
        
        # Procura referências em outros arquivos
        for cached_path, content in self.content_cache.items():
            if cached_path == file_path:
                continue
            
            # Conta referências ao nome do arquivo
            indicators['references_in_code'] += content.count(filename)
            indicators['references_in_code'] += content.count(stem)
            
            # Conta imports (para arquivos Python)
            if file_path.endswith('.py'):
                import_pattern = rf'from\s+.*{stem}|import\s+.*{stem}'
                indicators['imports'] += len(re.findall(import_pattern, content))
            
            # Conta referências em documentação
            if cached_path.endswith(('.md', '.rst', '.txt')):
                indicators['references_in_docs'] += content.count(filename)
        
        return indicators
    
    def _calculate_obsolescence_score(self, last_modified: datetime, 
                                    usage_indicators: Dict[str, int],
                                    current_time: datetime) -> float:
        """
        Calcula score de obsolescência de um arquivo.
        
        Args:
            last_modified: Data da última modificação
            usage_indicators: Indicadores de uso
            current_time: Tempo atual
            
        Returns:
            Score de obsolescência (0.0 a 1.0)
        """
        # Fator temporal (quanto mais antigo, maior o score)
        days_since_modified = (current_time - last_modified).days
        temporal_factor = min(days_since_modified / self.obsolescence_days, 1.0)
        
        # Fator de uso (quanto menos usado, maior o score)
        total_usage = sum(usage_indicators.values())
        usage_factor = 1.0 - min(total_usage / 10.0, 1.0)  # Normaliza para 0-1
        
        # Score combinado (média ponderada)
        obsolescence_score = (temporal_factor * 0.6) + (usage_factor * 0.4)
        
        return obsolescence_score
    
    def _find_replacement_candidates(self, file_path: str) -> List[str]:
        """
        Encontra candidatos de substituição para um arquivo obsoleto.
        
        Args:
            file_path: Caminho do arquivo
            
        Returns:
            Lista de candidatos de substituição
        """
        candidates = []
        
        filename = Path(file_path).name
        stem = Path(file_path).stem
        
        # Procura arquivos com nomes similares mais recentes
        for cached_path in self.content_cache.keys():
            if cached_path == file_path:
                continue
            
            cached_stem = Path(cached_path).stem
            
            # Verifica similaridade de nomes
            similarity = difflib.SequenceMatcher(None, stem, cached_stem).ratio()
            
            if similarity > 0.6:  # Threshold para similaridade de nomes
                candidates.append(cached_path)
        
        return candidates
    
    def _determine_confidence_level(self, obsolescence_score: float, 
                                  usage_indicators: Dict[str, int]) -> str:
        """
        Determina nível de confiança na análise de obsolescência.
        
        Args:
            obsolescence_score: Score de obsolescência
            usage_indicators: Indicadores de uso
            
        Returns:
            Nível de confiança ('high', 'medium', 'low')
        """
        total_usage = sum(usage_indicators.values())
        
        if obsolescence_score > 0.8 and total_usage == 0:
            return 'high'
        elif obsolescence_score > 0.6 and total_usage < 3:
            return 'medium'
        else:
            return 'low'
    
    def _analyze_document_fragmentation(self, files: List[Path]) -> None:
        """
        Analisa fragmentação de documentos por tópicos.
        
        Args:
            files: Lista de arquivos para analisar
        """
        logger.info("Analisando fragmentação de documentos")
        
        # Foca em arquivos de documentação
        doc_files = [f for f in files if f.suffix in ['.md', '.rst', '.txt']]
        
        # Agrupa documentos por tópicos
        topic_clusters = self._cluster_documents_by_topic(doc_files)
        
        for topic, clustered_files in topic_clusters.items():
            if len(clustered_files) > 1:  # Só analisa se há múltiplos arquivos
                coherence_score = self._calculate_coherence_score(clustered_files)
                
                if coherence_score < self.coherence_threshold:
                    consolidation_target = self._suggest_consolidation_target(
                        topic, clustered_files
                    )
                    
                    merge_recommendations = self._generate_merge_recommendations(
                        clustered_files, consolidation_target
                    )
                    
                    fragmentation = FragmentationAnalysis(
                        topic_cluster=topic,
                        fragmented_files=[str(f) for f in clustered_files],
                        coherence_score=coherence_score,
                        consolidation_target=consolidation_target,
                        merge_recommendations=merge_recommendations
                    )
                    self.analysis_results['fragmentations'].append(fragmentation)
    
    def _cluster_documents_by_topic(self, doc_files: List[Path]) -> Dict[str, List[Path]]:
        """
        Agrupa documentos por tópicos baseado em palavras-chave.
        
        Args:
            doc_files: Lista de arquivos de documentação
            
        Returns:
            Dicionário tópico -> lista de arquivos
        """
        topic_clusters = defaultdict(list)
        
        # Define palavras-chave para tópicos comuns
        topic_keywords = {
            'mcp': ['mcp', 'model context protocol', 'servidor', 'server'],
            'implementacao': ['implementa', 'implementation', 'desenvolv', 'develop'],
            'teste': ['test', 'teste', 'testing', 'validação', 'validation'],
            'documentacao': ['doc', 'documentation', 'readme', 'guide', 'guia'],
            'otimizacao': ['otimiz', 'optimiz', 'performance', 'cache', 'batch'],
            'ferramenta': ['tool', 'ferramenta', 'agent', 'methodology'],
            'status': ['status', 'resumo', 'summary', 'final', 'conclusao'],
            'changelog': ['changelog', 'change', 'mudança', 'alteração'],
            'solucao': ['solução', 'solution', 'problema', 'problem', 'fix']
        }
        
        for doc_file in doc_files:
            content = self.content_cache.get(str(doc_file), "").lower()
            filename = doc_file.name.lower()
            
            # Determina tópico baseado em palavras-chave
            best_topic = 'geral'
            best_score = 0
            
            for topic, keywords in topic_keywords.items():
                score = 0
                for keyword in keywords:
                    score += content.count(keyword)
                    score += filename.count(keyword) * 2  # Peso maior para nome do arquivo
                
                if score > best_score:
                    best_score = score
                    best_topic = topic
            
            topic_clusters[best_topic].append(doc_file)
        
        return dict(topic_clusters)
    
    def _calculate_coherence_score(self, clustered_files: List[Path]) -> float:
        """
        Calcula score de coerência para um cluster de documentos.
        
        Args:
            clustered_files: Lista de arquivos no cluster
            
        Returns:
            Score de coerência (0.0 a 1.0)
        """
        if len(clustered_files) < 2:
            return 1.0
        
        # Calcula similaridade média entre todos os pares
        similarities = []
        
        for i in range(len(clustered_files)):
            for j in range(i + 1, len(clustered_files)):
                file1 = str(clustered_files[i])
                file2 = str(clustered_files[j])
                
                similarity = self._calculate_text_similarity(file1, file2)
                similarities.append(similarity)
        
        # Coerência é a média das similaridades
        coherence_score = sum(similarities) / len(similarities) if similarities else 0.0
        
        return coherence_score
    
    def _suggest_consolidation_target(self, topic: str, 
                                    clustered_files: List[Path]) -> str:
        """
        Sugere arquivo alvo para consolidação.
        
        Args:
            topic: Tópico do cluster
            clustered_files: Arquivos no cluster
            
        Returns:
            Nome sugerido para arquivo consolidado
        """
        # Sugere nome baseado no tópico e padrões existentes
        if topic == 'mcp':
            return f"docs/{topic}/mcp_complete_guide.md"
        elif topic == 'implementacao':
            return f"docs/{topic}/implementation_summary.md"
        elif topic == 'status':
            return f"STATUS_PROJETO_COMPLETO.md"
        else:
            return f"docs/{topic}/{topic}_consolidated.md"
    
    def _generate_merge_recommendations(self, clustered_files: List[Path], 
                                      consolidation_target: str) -> List[Dict[str, str]]:
        """
        Gera recomendações de merge para arquivos fragmentados.
        
        Args:
            clustered_files: Arquivos a serem consolidados
            consolidation_target: Arquivo alvo da consolidação
            
        Returns:
            Lista de recomendações de merge
        """
        recommendations = []
        
        for file_path in clustered_files:
            content = self.content_cache.get(str(file_path), "")
            
            # Extrai seções principais
            sections = self._extract_sections(content)
            
            recommendation = {
                'source_file': str(file_path),
                'target_file': consolidation_target,
                'action': 'merge_sections',
                'sections_to_merge': list(sections.keys())[:3],  # Top 3 seções
                'estimated_effort': 'medium' if len(sections) > 5 else 'low'
            }
            
            recommendations.append(recommendation)
        
        return recommendations
    
    def generate_report(self) -> str:
        """
        Gera relatório completo da análise estrutural.
        
        Returns:
            Relatório em formato markdown
        """
        report = []
        report.append("# Relatório de Análise Estrutural")
        report.append(f"\n**Data da Análise:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"**Projeto:** {self.project_root}")
        
        # Resumo executivo
        report.append("\n## 📊 Resumo Executivo")
        report.append(f"- **Duplicações Literais:** {len(self.analysis_results['duplications'])}")
        report.append(f"- **Redundâncias Semânticas:** {len(self.analysis_results['semantic_redundancies'])}")
        report.append(f"- **Artefatos Obsoletos:** {len(self.analysis_results['obsolescence'])}")
        report.append(f"- **Fragmentações:** {len(self.analysis_results['fragmentations'])}")
        
        # Duplicações literais
        if self.analysis_results['duplications']:
            report.append("\n## 🔍 Duplicações Literais Detectadas")
            for i, dup in enumerate(self.analysis_results['duplications'], 1):
                report.append(f"\n### {i}. {dup.severity.upper()} - Similaridade: {dup.similarity_score:.2%}")
                report.append(f"- **Arquivo 1:** `{dup.file1}`")
                report.append(f"- **Arquivo 2:** `{dup.file2}`")
                if dup.duplicate_lines:
                    report.append(f"- **Linhas Duplicadas:** {len(dup.duplicate_lines)}")
        
        # Redundâncias semânticas
        if self.analysis_results['semantic_redundancies']:
            report.append("\n## 🧠 Redundâncias Semânticas")
            for i, red in enumerate(self.analysis_results['semantic_redundancies'], 1):
                report.append(f"\n### {i}. Similaridade Semântica: {red.semantic_score:.2%}")
                report.append(f"- **Arquivo 1:** `{red.file1}`")
                report.append(f"- **Arquivo 2:** `{red.file2}`")
                report.append(f"- **Conceitos Sobrepostos:** {', '.join(red.overlapping_concepts[:5])}")
                report.append(f"- **Recomendação:** {red.consolidation_recommendation}")
        
        # Obsolescência funcional
        if self.analysis_results['obsolescence']:
            report.append("\n## ⚰️ Artefatos Obsoletos")
            for i, obs in enumerate(self.analysis_results['obsolescence'], 1):
                report.append(f"\n### {i}. {Path(obs.file_path).name}")
                report.append(f"- **Caminho:** `{obs.file_path}`")
                report.append(f"- **Score de Obsolescência:** {obs.obsolescence_score:.2%}")
                report.append(f"- **Última Modificação:** {obs.last_modified.strftime('%Y-%m-%d')}")
                report.append(f"- **Confiança:** {obs.confidence_level}")
                if obs.replacement_candidates:
                    report.append(f"- **Candidatos de Substituição:** {', '.join(obs.replacement_candidates[:3])}")
        
        # Fragmentações
        if self.analysis_results['fragmentations']:
            report.append("\n## 📄 Fragmentações de Documentação")
            for i, frag in enumerate(self.analysis_results['fragmentations'], 1):
                report.append(f"\n### {i}. Tópico: {frag.topic_cluster}")
                report.append(f"- **Coerência:** {frag.coherence_score:.2%}")
                report.append(f"- **Arquivos Fragmentados:** {len(frag.fragmented_files)}")
                report.append(f"- **Alvo de Consolidação:** `{frag.consolidation_target}`")
        
        # Recomendações de ação
        report.append("\n## 🎯 Recomendações de Ação")
        report.append("\n### Prioridade Alta")
        
        # Duplicações exatas
        exact_dups = [d for d in self.analysis_results['duplications'] if d.severity == 'exact']
        if exact_dups:
            report.append(f"- **Remover {len(exact_dups)} duplicações exatas** - Economia imediata de espaço")
        
        # Obsolescência alta confiança
        high_conf_obs = [o for o in self.analysis_results['obsolescence'] if o.confidence_level == 'high']
        if high_conf_obs:
            report.append(f"- **Remover {len(high_conf_obs)} artefatos obsoletos** - Redução de complexidade")
        
        report.append("\n### Prioridade Média")
        
        # Redundâncias semânticas
        if self.analysis_results['semantic_redundancies']:
            report.append(f"- **Consolidar {len(self.analysis_results['semantic_redundancies'])} redundâncias semânticas**")
        
        # Fragmentações
        if self.analysis_results['fragmentations']:
            report.append(f"- **Unificar {len(self.analysis_results['fragmentations'])} documentações fragmentadas**")
        
        return '\n'.join(report)
    
    def save_results(self, output_file: str = "structural_analysis_results.json") -> None:
        """
        Salva resultados da análise em arquivo JSON.
        
        Args:
            output_file: Nome do arquivo de saída
        """
        # Converte dataclasses para dicionários
        serializable_results = {}
        
        for key, results in self.analysis_results.items():
            serializable_results[key] = []
            for result in results:
                if hasattr(result, '__dict__'):
                    result_dict = result.__dict__.copy()
                    # Converte datetime para string
                    for k, v in result_dict.items():
                        if isinstance(v, datetime):
                            result_dict[k] = v.isoformat()
                    serializable_results[key].append(result_dict)
                else:
                    serializable_results[key].append(result)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(serializable_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Resultados salvos em {output_file}")


def main():
    """Função principal para execução standalone."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Análise Estrutural de Projeto")
    parser.add_argument("--project-root", default=".", help="Diretório raiz do projeto")
    parser.add_argument("--output", default="structural_analysis_report.md", 
                       help="Arquivo de saída do relatório")
    parser.add_argument("--json-output", default="structural_analysis_results.json",
                       help="Arquivo JSON com resultados detalhados")
    
    args = parser.parse_args()
    
    # Configura logging
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    
    # Executa análise
    analyzer = StructuralAnalyzer(args.project_root)
    results = analyzer.analyze_project()
    
    # Gera relatório
    report = analyzer.generate_report()
    
    # Salva arquivos
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(report)
    
    analyzer.save_results(args.json_output)
    
    print(f"✅ Análise concluída!")
    print(f"📄 Relatório: {args.output}")
    print(f"📊 Dados JSON: {args.json_output}")


if __name__ == "__main__":
    main()