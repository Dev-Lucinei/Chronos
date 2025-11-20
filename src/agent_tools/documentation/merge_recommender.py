"""Sistema de recomendações de merge com análise de impacto."""

import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Tuple
import re
from datetime import datetime
from .document_clustering import DocumentClustering
from .coherence_analyzer import CoherenceAnalyzer


class MergeRecommender:
    """Sistema para gerar recomendações de merge com análise de impacto."""
    
    def __init__(self):
        self.clustering = DocumentClustering()
        self.coherence = CoherenceAnalyzer()
        self.consolidation_threshold = 60.0  # Threshold de 60% para consolidação
    
    def calculate_merge_score(self, files: List[str]) -> float:
        """Calcular score de viabilidade de merge."""
        if len(files) < 2:
            return 0.0
        
        documents = []
        for file_path in files:
            try:
                content = Path(file_path).read_text(encoding='utf-8')
                documents.append(content)
            except Exception:
                continue
        
        if len(documents) < 2:
            return 0.0
        
        # Calcular coerência
        coherence_score = self.coherence.calculate_coherence_score(documents)
        
        # Analisar audiência e propósito
        audience_analysis = self.coherence.analyze_audience_similarity(documents)
        purpose_analysis = self.coherence.analyze_purpose_similarity(documents)
        
        # Score combinado (0-100)
        merge_score = (
            coherence_score * 40 +
            audience_analysis['audience_coherence'] * 30 +
            purpose_analysis['purpose_coherence'] * 30
        ) * 100
        
        return min(merge_score, 100.0)
    
    def estimate_merge_effort(self, files: List[str]) -> Dict[str, Any]:
        """Estimar esforço necessário para merge."""
        total_lines = 0
        total_sections = 0
        total_links = 0
        conflicts = 0
        
        section_titles = []
        
        for file_path in files:
            try:
                content = Path(file_path).read_text(encoding='utf-8')
                
                lines = len(content.split('\n'))
                sections = re.findall(r'^#+\s*(.+)$', content, re.MULTILINE)
                links = len(re.findall(r'\[([^\]]+)\]\([^)]+\)', content))
                
                total_lines += lines
                total_sections += len(sections)
                total_links += links
                
                # Detectar conflitos potenciais (seções com nomes similares)
                for section in sections:
                    section_clean = section.strip().lower()
                    similar_sections = [s for s in section_titles if self._are_sections_similar(s, section_clean)]
                    if similar_sections:
                        conflicts += 1
                    section_titles.append(section_clean)
                
            except Exception as e:
                print(f"Erro ao analisar {file_path}: {e}")
        
        # Calcular complexidade do merge
        complexity_score = (
            (total_lines / 100) * 1.0 +
            (total_sections / 10) * 2.0 +
            (total_links / 5) * 1.5 +
            (conflicts * 3.0)
        )
        
        # Estimar tempo em horas
        estimated_hours = max(1, complexity_score / 10)
        
        return {
            'total_lines': total_lines,
            'total_sections': total_sections,
            'total_links': total_links,
            'potential_conflicts': conflicts,
            'complexity_score': complexity_score,
            'estimated_hours': estimated_hours,
            'difficulty': self._categorize_difficulty(complexity_score)
        }
    
    def _are_sections_similar(self, section1: str, section2: str) -> bool:
        """Verificar se duas seções são similares."""
        # Similaridade simples baseada em palavras comuns
        words1 = set(section1.split())
        words2 = set(section2.split())
        
        if not words1 or not words2:
            return False
        
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return (intersection / union) > 0.6
    
    def _categorize_difficulty(self, complexity_score: float) -> str:
        """Categorizar dificuldade do merge."""
        if complexity_score < 5:
            return "Fácil"
        elif complexity_score < 15:
            return "Moderado"
        elif complexity_score < 30:
            return "Difícil"
        else:
            return "Muito Difícil"
    
    def analyze_merge_impact(self, files: List[str]) -> Dict[str, Any]:
        """Analisar impacto do merge."""
        # Analisar referências externas
        external_refs = self._find_external_references(files)
        
        # Calcular impacto na navegação
        navigation_impact = len(external_refs) * 2  # Cada referência externa precisa ser atualizada
        
        # Analisar impacto na manutenção
        maintenance_before = self.coherence.calculate_maintenance_burden(files)
        
        # Simular impacto após merge (1 arquivo vs múltiplos)
        maintenance_after_score = maintenance_before['total_burden'] * 0.7  # Redução estimada
        maintenance_improvement = maintenance_before['total_burden'] - maintenance_after_score
        
        # Calcular benefícios
        benefits = {
            'maintenance_reduction': maintenance_improvement,
            'file_count_reduction': len(files) - 1,
            'fragmentation_reduction': maintenance_before['fragmentation_score'] * 0.8
        }
        
        # Calcular riscos
        risks = {
            'navigation_disruption': navigation_impact,
            'content_loss_risk': len(files) * 0.1,  # Risco baixo por arquivo
            'merge_conflicts': self.estimate_merge_effort(files)['potential_conflicts']
        }
        
        return {
            'benefits': benefits,
            'risks': risks,
            'external_references': external_refs,
            'net_benefit_score': self._calculate_net_benefit(benefits, risks)
        }
    
    def _find_external_references(self, files: List[str]) -> List[Dict[str, str]]:
        """Encontrar referências externas aos arquivos."""
        file_names = [Path(f).name for f in files]
        external_refs = []
        
        # Procurar em todos os arquivos do projeto por referências
        project_root = Path(files[0]).parent
        for project_file in project_root.rglob("*.md"):
            if str(project_file) in files:
                continue
            
            try:
                content = project_file.read_text(encoding='utf-8')
                
                for file_name in file_names:
                    if file_name in content:
                        external_refs.append({
                            'referencing_file': str(project_file),
                            'referenced_file': file_name,
                            'context': self._extract_reference_context(content, file_name)
                        })
            except Exception:
                continue
        
        return external_refs
    
    def _extract_reference_context(self, content: str, file_name: str) -> str:
        """Extrair contexto da referência."""
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if file_name in line:
                # Retornar linha com contexto
                start = max(0, i - 1)
                end = min(len(lines), i + 2)
                return ' '.join(lines[start:end]).strip()
        return ""
    
    def _calculate_net_benefit(self, benefits: Dict, risks: Dict) -> float:
        """Calcular benefício líquido do merge."""
        benefit_score = (
            benefits['maintenance_reduction'] * 2 +
            benefits['file_count_reduction'] * 5 +
            benefits['fragmentation_reduction'] * 1
        )
        
        risk_score = (
            risks['navigation_disruption'] * 1 +
            risks['content_loss_risk'] * 10 +
            risks['merge_conflicts'] * 3
        )
        
        return max(0, benefit_score - risk_score)
    
    def generate_unified_document_structure(self, files: List[str]) -> Dict[str, Any]:
        """Gerar estrutura otimizada para documento unificado."""
        all_sections = []
        all_content = {}
        
        for file_path in files:
            try:
                content = Path(file_path).read_text(encoding='utf-8')
                
                # Extrair seções
                sections = re.findall(r'^(#+)\s*(.+)$', content, re.MULTILINE)
                
                for level, title in sections:
                    section_info = {
                        'level': len(level),
                        'title': title.strip(),
                        'source_file': file_path,
                        'content': self._extract_section_content(content, level, title)
                    }
                    all_sections.append(section_info)
                
                all_content[file_path] = content
                
            except Exception as e:
                print(f"Erro ao processar {file_path}: {e}")
        
        # Organizar seções por hierarquia e similaridade
        organized_structure = self._organize_sections(all_sections)
        
        return {
            'proposed_structure': organized_structure,
            'original_files': files,
            'total_sections': len(all_sections),
            'merge_strategy': self._determine_merge_strategy(all_sections)
        }
    
    def _extract_section_content(self, content: str, level: str, title: str) -> str:
        """Extrair conteúdo de uma seção específica."""
        lines = content.split('\n')
        section_pattern = f"^{re.escape(level)}\\s*{re.escape(title)}"
        
        start_idx = None
        for i, line in enumerate(lines):
            if re.match(section_pattern, line):
                start_idx = i
                break
        
        if start_idx is None:
            return ""
        
        # Encontrar fim da seção
        end_idx = len(lines)
        current_level = len(level)
        
        for i in range(start_idx + 1, len(lines)):
            line = lines[i]
            if re.match(r'^#+', line):
                header_level = len(re.match(r'^(#+)', line).group(1))
                if header_level <= current_level:
                    end_idx = i
                    break
        
        return '\n'.join(lines[start_idx:end_idx])
    
    def _organize_sections(self, sections: List[Dict]) -> List[Dict]:
        """Organizar seções de forma otimizada."""
        # Agrupar por nível hierárquico
        sections_by_level = {}
        for section in sections:
            level = section['level']
            if level not in sections_by_level:
                sections_by_level[level] = []
            sections_by_level[level].append(section)
        
        # Organizar hierarquicamente
        organized = []
        
        # Começar com seções de nível 1
        if 1 in sections_by_level:
            for section in sections_by_level[1]:
                organized.append(section)
                # Adicionar subseções relacionadas
                self._add_related_subsections(organized, section, sections_by_level)
        
        return organized
    
    def _add_related_subsections(self, organized: List, parent_section: Dict, sections_by_level: Dict):
        """Adicionar subseções relacionadas a uma seção pai."""
        parent_title = parent_section['title'].lower()
        
        for level in range(2, 7):  # Níveis 2-6
            if level not in sections_by_level:
                continue
            
            for section in sections_by_level[level]:
                section_title = section['title'].lower()
                # Verificar se é relacionada (heurística simples)
                if any(word in section_title for word in parent_title.split() if len(word) > 3):
                    organized.append(section)
    
    def _determine_merge_strategy(self, sections: List[Dict]) -> str:
        """Determinar estratégia de merge baseada nas seções."""
        if len(sections) < 5:
            return "merge_simples"
        elif len(set(s['level'] for s in sections)) > 3:
            return "merge_hierarquico"
        else:
            return "merge_por_topico"
    
    def generate_merge_recommendations(self, file_groups: List[List[str]], threshold: float = None) -> List[Dict[str, Any]]:
        """Gerar recomendações de merge para grupos de arquivos."""
        if threshold is None:
            threshold = self.consolidation_threshold
        
        recommendations = []
        
        for group in file_groups:
            if len(group) < 2:
                continue
            
            merge_score = self.calculate_merge_score(group)
            
            if merge_score >= threshold:
                effort = self.estimate_merge_effort(group)
                impact = self.analyze_merge_impact(group)
                structure = self.generate_unified_document_structure(group)
                
                recommendation = {
                    'files': group,
                    'merge_score': merge_score,
                    'priority': self._calculate_priority(merge_score, effort, impact),
                    'effort_estimate': effort,
                    'impact_analysis': impact,
                    'proposed_structure': structure,
                    'justification': self._generate_justification(merge_score, effort, impact),
                    'recommended_action': self._determine_action(merge_score, effort, impact)
                }
                
                recommendations.append(recommendation)
        
        # Ordenar por prioridade
        recommendations.sort(key=lambda x: x['priority'], reverse=True)
        
        return recommendations
    
    def _calculate_priority(self, merge_score: float, effort: Dict, impact: Dict) -> float:
        """Calcular prioridade da recomendação."""
        # Prioridade baseada em score, esforço e benefício
        effort_factor = max(1, effort['complexity_score'] / 10)
        benefit_factor = impact['net_benefit_score']
        
        priority = (merge_score * benefit_factor) / effort_factor
        
        return min(priority, 100.0)
    
    def _generate_justification(self, merge_score: float, effort: Dict, impact: Dict) -> str:
        """Gerar justificativa para a recomendação."""
        justifications = []
        
        if merge_score > 80:
            justifications.append("Alta coerência temática entre documentos")
        elif merge_score > 60:
            justifications.append("Boa compatibilidade para consolidação")
        
        if effort['difficulty'] == "Fácil":
            justifications.append("Baixa complexidade de implementação")
        
        if impact['net_benefit_score'] > 10:
            justifications.append("Benefícios significativos na manutenibilidade")
        
        if impact['benefits']['file_count_reduction'] > 2:
            justifications.append("Redução substancial na fragmentação")
        
        return "; ".join(justifications) if justifications else "Consolidação recomendada"
    
    def _determine_action(self, merge_score: float, effort: Dict, impact: Dict) -> str:
        """Determinar ação recomendada."""
        if merge_score > 85 and effort['difficulty'] in ["Fácil", "Moderado"]:
            return "merge_imediato"
        elif merge_score > 70:
            return "merge_planejado"
        elif merge_score > 60:
            return "avaliar_merge"
        else:
            return "manter_separado"