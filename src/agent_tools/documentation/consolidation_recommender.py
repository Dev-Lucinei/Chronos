"""
Sistema de Recomendações de Consolidação Semântica.

Este módulo implementa um sistema de scoring para priorizar consolidações,
sugestões automáticas de refatoração baseadas em padrões e análise de impacto
para mudanças propostas.
"""

import json
import logging
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional, Any, Union

from .semantic_analyzer import SemanticSimilarity, RedundancyReport, SemanticAnalyzer
from .functional_analyzer import FunctionalDuplicate, FunctionalAnalysisReport, FunctionalAnalyzer
from .models import DocumentInfo, DocumentType, CategoryType


@dataclass
class ConsolidationScore:
    """Score de priorização para consolidação."""
    similarity_score: float
    impact_score: float
    effort_score: float
    confidence_score: float
    final_score: float
    priority_level: str  # 'critical', 'high', 'medium', 'low'


@dataclass
class RefactoringPattern:
    """Padrão de refatoração identificado."""
    pattern_type: str  # 'extract_common', 'merge_similar', 'eliminate_duplicate'
    description: str
    applicable_files: List[str]
    estimated_benefit: str
    implementation_steps: List[str]
    risk_level: str  # 'low', 'medium', 'high'


@dataclass
class ImpactAnalysis:
    """Análise de impacto para uma mudança proposta."""
    affected_files: List[str]
    breaking_changes: List[str]
    dependencies_impact: List[str]
    testing_requirements: List[str]
    rollback_complexity: str
    estimated_time_hours: int


@dataclass
class ConsolidationRecommendation:
    """Recomendação completa de consolidação."""
    recommendation_id: str
    title: str
    description: str
    consolidation_type: str  # 'semantic', 'functional', 'structural'
    target_files: List[str]
    score: ConsolidationScore
    refactoring_pattern: RefactoringPattern
    impact_analysis: ImpactAnalysis
    implementation_plan: List[Dict[str, Any]]
    created_timestamp: str


@dataclass
class ConsolidationPlan:
    """Plano completo de consolidação com recomendações priorizadas."""
    recommendations: List[ConsolidationRecommendation] = field(default_factory=list)
    execution_phases: List[Dict[str, Any]] = field(default_factory=list)
    total_estimated_time: int = 0
    expected_benefits: List[str] = field(default_factory=list)
    risks_and_mitigations: List[Dict[str, str]] = field(default_factory=list)
    success_metrics: List[str] = field(default_factory=list)
    created_timestamp: str = ""


class ConsolidationRecommender:
    """Sistema principal para gerar recomendações de consolidação semântica."""
    
    def __init__(self, scoring_weights: Optional[Dict[str, float]] = None):
        """Inicializa o sistema de recomendações.
        
        Args:
            scoring_weights: Pesos para cálculo de score (similarity, impact, effort, confidence)
        """
        self.scoring_weights = scoring_weights or {
            'similarity': 0.4,
            'impact': 0.3,
            'effort': 0.2,
            'confidence': 0.1
        }
        
        self.refactoring_patterns = self._initialize_refactoring_patterns()
        self.impact_analyzer = ImpactAnalyzer()
    
    def _initialize_refactoring_patterns(self) -> Dict[str, RefactoringPattern]:
        """Inicializa padrões de refatoração conhecidos."""
        patterns = {}
        
        patterns['extract_common'] = RefactoringPattern(
            pattern_type='extract_common',
            description='Extrair funcionalidade comum em módulo compartilhado',
            applicable_files=[],
            estimated_benefit='Redução de duplicação e melhoria na manutenibilidade',
            implementation_steps=[
                'Identificar código comum entre arquivos',
                'Criar módulo utilitário compartilhado',
                'Refatorar arquivos para usar o módulo comum',
                'Atualizar testes e documentação'
            ],
            risk_level='medium'
        )
        
        patterns['merge_similar'] = RefactoringPattern(
            pattern_type='merge_similar',
            description='Mesclar arquivos com conteúdo similar',
            applicable_files=[],
            estimated_benefit='Simplificação da estrutura e redução de overhead',
            implementation_steps=[
                'Analisar compatibilidade de conteúdo',
                'Criar estrutura unificada',
                'Migrar conteúdo preservando informações únicas',
                'Atualizar referências e links'
            ],
            risk_level='low'
        )
        
        patterns['eliminate_duplicate'] = RefactoringPattern(
            pattern_type='eliminate_duplicate',
            description='Eliminar duplicatas exatas',
            applicable_files=[],
            estimated_benefit='Redução imediata de redundância',
            implementation_steps=[
                'Verificar se arquivos são idênticos',
                'Escolher versão canônica',
                'Remover duplicatas',
                'Atualizar referências'
            ],
            risk_level='low'
        )
        
        return patterns
    
    def generate_recommendations(self, 
                               semantic_report: RedundancyReport,
                               functional_report: FunctionalAnalysisReport,
                               documents: List[DocumentInfo]) -> ConsolidationPlan:
        """Gera plano completo de recomendações de consolidação.
        
        Args:
            semantic_report: Relatório de análise semântica
            functional_report: Relatório de análise funcional
            documents: Lista de documentos analisados
            
        Returns:
            ConsolidationPlan com recomendações priorizadas
        """
        plan = ConsolidationPlan()
        plan.created_timestamp = datetime.now().isoformat()
        
        recommendations = []
        
        # Processar similaridades semânticas
        for similarity in semantic_report.similarities:
            recommendation = self._create_semantic_recommendation(similarity, documents)
            if recommendation:
                recommendations.append(recommendation)
        
        # Processar duplicatas funcionais
        for duplicate in functional_report.function_duplicates:
            recommendation = self._create_functional_recommendation(duplicate, documents)
            if recommendation:
                recommendations.append(recommendation)
        
        # Processar duplicatas de API
        for duplicate in functional_report.api_duplicates:
            recommendation = self._create_api_recommendation(duplicate, documents)
            if recommendation:
                recommendations.append(recommendation)
        
        # Ordenar por score final
        recommendations.sort(key=lambda r: r.score.final_score, reverse=True)
        plan.recommendations = recommendations
        
        # Gerar fases de execução
        plan.execution_phases = self._create_execution_phases(recommendations)
        
        # Calcular métricas do plano
        plan.total_estimated_time = sum(r.impact_analysis.estimated_time_hours for r in recommendations)
        plan.expected_benefits = self._calculate_expected_benefits(recommendations)
        plan.risks_and_mitigations = self._identify_risks_and_mitigations(recommendations)
        plan.success_metrics = self._define_success_metrics(recommendations)
        
        return plan
    
    def _create_semantic_recommendation(self, similarity: SemanticSimilarity, 
                                      documents: List[DocumentInfo]) -> Optional[ConsolidationRecommendation]:
        """Cria recomendação baseada em similaridade semântica."""
        try:
            # Encontrar documentos correspondentes
            doc1 = next((d for d in documents if d.path == similarity.doc1_path), None)
            doc2 = next((d for d in documents if d.path == similarity.doc2_path), None)
            
            if not doc1 or not doc2:
                return None
            
            # Calcular score de consolidação
            score = self._calculate_consolidation_score(
                similarity_score=similarity.similarity_score,
                doc1=doc1,
                doc2=doc2,
                consolidation_type='semantic'
            )
            
            # Determinar padrão de refatoração
            pattern = self._determine_refactoring_pattern(similarity, doc1, doc2)
            
            # Análise de impacto
            impact = self.impact_analyzer.analyze_semantic_consolidation(doc1, doc2, similarity)
            
            # Criar plano de implementação
            implementation_plan = self._create_implementation_plan(pattern, impact)
            
            recommendation = ConsolidationRecommendation(
                recommendation_id=f"semantic_{hash((doc1.path, doc2.path))}",
                title=f"Consolidar conteúdo semântico similar: {Path(doc1.path).name} e {Path(doc2.path).name}",
                description=f"Documentos com {similarity.similarity_score:.1%} de similaridade semântica podem ser consolidados",
                consolidation_type='semantic',
                target_files=[doc1.path, doc2.path],
                score=score,
                refactoring_pattern=pattern,
                impact_analysis=impact,
                implementation_plan=implementation_plan,
                created_timestamp=datetime.now().isoformat()
            )
            
            return recommendation
            
        except Exception as e:
            logging.error(f"Erro ao criar recomendação semântica: {e}")
            return None
    
    def _create_functional_recommendation(self, duplicate: FunctionalDuplicate,
                                        documents: List[DocumentInfo]) -> Optional[ConsolidationRecommendation]:
        """Cria recomendação baseada em duplicata funcional."""
        try:
            # Extrair informações dos elementos
            if hasattr(duplicate.element1, 'file_path'):
                file1 = duplicate.element1.file_path
                file2 = duplicate.element2.file_path
                name1 = getattr(duplicate.element1, 'name', 'unknown')
                name2 = getattr(duplicate.element2, 'name', 'unknown')
            else:
                return None
            
            # Calcular score
            score = self._calculate_functional_score(duplicate)
            
            # Determinar padrão
            pattern = self._determine_functional_pattern(duplicate)
            
            # Análise de impacto
            impact = self.impact_analyzer.analyze_functional_consolidation(duplicate)
            
            # Plano de implementação
            implementation_plan = self._create_functional_implementation_plan(duplicate, pattern)
            
            recommendation = ConsolidationRecommendation(
                recommendation_id=f"functional_{hash((file1, file2, name1, name2))}",
                title=f"Consolidar funções similares: {name1} e {name2}",
                description=f"Funções com {duplicate.similarity_score:.1%} de similaridade funcional",
                consolidation_type='functional',
                target_files=[file1, file2],
                score=score,
                refactoring_pattern=pattern,
                impact_analysis=impact,
                implementation_plan=implementation_plan,
                created_timestamp=datetime.now().isoformat()
            )
            
            return recommendation
            
        except Exception as e:
            logging.error(f"Erro ao criar recomendação funcional: {e}")
            return None
    
    def _create_api_recommendation(self, duplicate: FunctionalDuplicate,
                                 documents: List[DocumentInfo]) -> Optional[ConsolidationRecommendation]:
        """Cria recomendação baseada em duplicata de API."""
        try:
            api1 = duplicate.element1
            api2 = duplicate.element2
            
            # Calcular score
            score = self._calculate_api_score(duplicate)
            
            # Determinar padrão
            pattern = self._determine_api_pattern(duplicate)
            
            # Análise de impacto
            impact = self.impact_analyzer.analyze_api_consolidation(duplicate)
            
            # Plano de implementação
            implementation_plan = self._create_api_implementation_plan(duplicate, pattern)
            
            recommendation = ConsolidationRecommendation(
                recommendation_id=f"api_{hash((api1.path, api2.path, api1.method, api2.method))}",
                title=f"Consolidar APIs similares: {api1.method} {api1.path} e {api2.method} {api2.path}",
                description=f"Endpoints com {duplicate.similarity_score:.1%} de similaridade",
                consolidation_type='api',
                target_files=[api1.file_path, api2.file_path],
                score=score,
                refactoring_pattern=pattern,
                impact_analysis=impact,
                implementation_plan=implementation_plan,
                created_timestamp=datetime.now().isoformat()
            )
            
            return recommendation
            
        except Exception as e:
            logging.error(f"Erro ao criar recomendação de API: {e}")
            return None
    
    def _calculate_consolidation_score(self, similarity_score: float, doc1: DocumentInfo, 
                                     doc2: DocumentInfo, consolidation_type: str) -> ConsolidationScore:
        """Calcula score de consolidação para documentos."""
        # Score de similaridade (já fornecido)
        sim_score = similarity_score
        
        # Score de impacto (baseado em tamanho e tipo de documento)
        impact_score = self._calculate_impact_score(doc1, doc2)
        
        # Score de esforço (baseado na complexidade da consolidação)
        effort_score = self._calculate_effort_score(doc1, doc2, consolidation_type)
        
        # Score de confiança (baseado na qualidade dos documentos)
        confidence_score = (doc1.quality_score + doc2.quality_score) / 2
        
        # Score final ponderado
        final_score = (
            sim_score * self.scoring_weights['similarity'] +
            impact_score * self.scoring_weights['impact'] +
            effort_score * self.scoring_weights['effort'] +
            confidence_score * self.scoring_weights['confidence']
        )
        
        # Determinar nível de prioridade
        if final_score >= 0.8:
            priority = 'critical'
        elif final_score >= 0.6:
            priority = 'high'
        elif final_score >= 0.4:
            priority = 'medium'
        else:
            priority = 'low'
        
        return ConsolidationScore(
            similarity_score=sim_score,
            impact_score=impact_score,
            effort_score=effort_score,
            confidence_score=confidence_score,
            final_score=final_score,
            priority_level=priority
        )
    
    def _calculate_impact_score(self, doc1: DocumentInfo, doc2: DocumentInfo) -> float:
        """Calcula score de impacto baseado nas características dos documentos."""
        # Documentos maiores têm maior impacto quando consolidados
        size_factor = min((doc1.size + doc2.size) / 10000, 1.0)
        
        # Documentos do mesmo tipo têm maior impacto
        type_factor = 1.0 if doc1.doc_type == doc2.doc_type else 0.7
        
        # Documentos com mais dependências têm maior impacto
        dep_factor = min((len(doc1.dependencies) + len(doc2.dependencies)) / 10, 1.0)
        
        return (size_factor + type_factor + dep_factor) / 3
    
    def _calculate_effort_score(self, doc1: DocumentInfo, doc2: DocumentInfo, 
                              consolidation_type: str) -> float:
        """Calcula score de esforço (inverso - menor esforço = maior score)."""
        base_effort = 0.5
        
        # Documentos do mesmo tipo requerem menos esforço
        if doc1.doc_type == doc2.doc_type:
            base_effort += 0.2
        
        # Documentos na mesma categoria requerem menos esforço
        if doc1.category == doc2.category:
            base_effort += 0.1
        
        # Consolidação semântica geralmente requer menos esforço que funcional
        if consolidation_type == 'semantic':
            base_effort += 0.1
        
        # Documentos menores requerem menos esforço
        if doc1.size < 5000 and doc2.size < 5000:
            base_effort += 0.1
        
        return min(base_effort, 1.0)
    
    def _calculate_functional_score(self, duplicate: FunctionalDuplicate) -> ConsolidationScore:
        """Calcula score para duplicata funcional."""
        sim_score = duplicate.similarity_score
        impact_score = 0.8 if duplicate.duplicate_type == 'function' else 0.6
        effort_score = 0.7  # Refatoração funcional geralmente requer esforço médio
        confidence_score = duplicate.confidence
        
        final_score = (
            sim_score * self.scoring_weights['similarity'] +
            impact_score * self.scoring_weights['impact'] +
            effort_score * self.scoring_weights['effort'] +
            confidence_score * self.scoring_weights['confidence']
        )
        
        priority = 'high' if final_score >= 0.7 else 'medium' if final_score >= 0.5 else 'low'
        
        return ConsolidationScore(
            similarity_score=sim_score,
            impact_score=impact_score,
            effort_score=effort_score,
            confidence_score=confidence_score,
            final_score=final_score,
            priority_level=priority
        )
    
    def _calculate_api_score(self, duplicate: FunctionalDuplicate) -> ConsolidationScore:
        """Calcula score para duplicata de API."""
        sim_score = duplicate.similarity_score
        impact_score = 0.9  # APIs têm alto impacto
        effort_score = 0.5  # APIs podem ser complexas de consolidar
        confidence_score = duplicate.confidence
        
        final_score = (
            sim_score * self.scoring_weights['similarity'] +
            impact_score * self.scoring_weights['impact'] +
            effort_score * self.scoring_weights['effort'] +
            confidence_score * self.scoring_weights['confidence']
        )
        
        priority = 'critical' if final_score >= 0.8 else 'high' if final_score >= 0.6 else 'medium'
        
        return ConsolidationScore(
            similarity_score=sim_score,
            impact_score=impact_score,
            effort_score=effort_score,
            confidence_score=confidence_score,
            final_score=final_score,
            priority_level=priority
        )
    
    def _determine_refactoring_pattern(self, similarity: SemanticSimilarity,
                                     doc1: DocumentInfo, doc2: DocumentInfo) -> RefactoringPattern:
        """Determina o padrão de refatoração apropriado."""
        if similarity.similarity_score >= 0.95:
            pattern = self.refactoring_patterns['eliminate_duplicate'].copy()
            pattern.applicable_files = [doc1.path, doc2.path]
            return pattern
        elif similarity.similarity_score >= 0.8:
            pattern = self.refactoring_patterns['merge_similar'].copy()
            pattern.applicable_files = [doc1.path, doc2.path]
            return pattern
        else:
            pattern = self.refactoring_patterns['extract_common'].copy()
            pattern.applicable_files = [doc1.path, doc2.path]
            return pattern
    
    def _determine_functional_pattern(self, duplicate: FunctionalDuplicate) -> RefactoringPattern:
        """Determina padrão para duplicata funcional."""
        pattern = self.refactoring_patterns['extract_common'].copy()
        pattern.description = 'Extrair lógica comum em função utilitária'
        pattern.implementation_steps = [
            'Analisar diferenças entre as funções',
            'Identificar parâmetros comuns',
            'Criar função genérica',
            'Refatorar chamadas existentes',
            'Atualizar testes'
        ]
        return pattern
    
    def _determine_api_pattern(self, duplicate: FunctionalDuplicate) -> RefactoringPattern:
        """Determina padrão para duplicata de API."""
        pattern = RefactoringPattern(
            pattern_type='consolidate_api',
            description='Consolidar endpoints de API similares',
            applicable_files=[],
            estimated_benefit='Simplificação da API e melhor experiência do usuário',
            implementation_steps=[
                'Analisar compatibilidade de parâmetros',
                'Definir endpoint unificado',
                'Implementar versionamento se necessário',
                'Atualizar documentação da API',
                'Migrar clientes gradualmente'
            ],
            risk_level='high'
        )
        return pattern
    
    def _create_implementation_plan(self, pattern: RefactoringPattern, 
                                  impact: ImpactAnalysis) -> List[Dict[str, Any]]:
        """Cria plano de implementação detalhado."""
        plan = []
        
        for i, step in enumerate(pattern.implementation_steps, 1):
            plan.append({
                'step': i,
                'description': step,
                'estimated_hours': impact.estimated_time_hours // len(pattern.implementation_steps),
                'dependencies': [],
                'deliverables': [f"Entrega da etapa {i}"],
                'validation_criteria': [f"Critério de validação para {step}"]
            })
        
        return plan
    
    def _create_functional_implementation_plan(self, duplicate: FunctionalDuplicate,
                                             pattern: RefactoringPattern) -> List[Dict[str, Any]]:
        """Cria plano específico para consolidação funcional."""
        return [
            {
                'step': 1,
                'description': 'Analisar funções similares e identificar diferenças',
                'estimated_hours': 2,
                'dependencies': [],
                'deliverables': ['Relatório de análise de diferenças'],
                'validation_criteria': ['Todas as diferenças documentadas']
            },
            {
                'step': 2,
                'description': 'Criar função genérica unificada',
                'estimated_hours': 4,
                'dependencies': ['step_1'],
                'deliverables': ['Função unificada implementada'],
                'validation_criteria': ['Função passa em todos os testes']
            },
            {
                'step': 3,
                'description': 'Refatorar chamadas existentes',
                'estimated_hours': 3,
                'dependencies': ['step_2'],
                'deliverables': ['Código refatorado'],
                'validation_criteria': ['Todos os testes passam']
            }
        ]
    
    def _create_api_implementation_plan(self, duplicate: FunctionalDuplicate,
                                      pattern: RefactoringPattern) -> List[Dict[str, Any]]:
        """Cria plano específico para consolidação de API."""
        return [
            {
                'step': 1,
                'description': 'Analisar compatibilidade de endpoints',
                'estimated_hours': 3,
                'dependencies': [],
                'deliverables': ['Análise de compatibilidade'],
                'validation_criteria': ['Compatibilidade verificada']
            },
            {
                'step': 2,
                'description': 'Projetar endpoint unificado',
                'estimated_hours': 4,
                'dependencies': ['step_1'],
                'deliverables': ['Especificação do endpoint unificado'],
                'validation_criteria': ['Especificação aprovada']
            },
            {
                'step': 3,
                'description': 'Implementar endpoint unificado',
                'estimated_hours': 6,
                'dependencies': ['step_2'],
                'deliverables': ['Endpoint implementado'],
                'validation_criteria': ['Testes de API passam']
            },
            {
                'step': 4,
                'description': 'Migrar clientes gradualmente',
                'estimated_hours': 8,
                'dependencies': ['step_3'],
                'deliverables': ['Clientes migrados'],
                'validation_criteria': ['Migração sem quebras']
            }
        ]
    
    def _create_execution_phases(self, recommendations: List[ConsolidationRecommendation]) -> List[Dict[str, Any]]:
        """Cria fases de execução baseadas em prioridades."""
        phases = []
        
        # Fase 1: Crítica
        critical_recs = [r for r in recommendations if r.score.priority_level == 'critical']
        if critical_recs:
            phases.append({
                'phase': 1,
                'name': 'Consolidações Críticas',
                'description': 'Consolidações de alta prioridade com maior impacto',
                'recommendations': [r.recommendation_id for r in critical_recs],
                'estimated_time': sum(r.impact_analysis.estimated_time_hours for r in critical_recs),
                'success_criteria': ['Todas as consolidações críticas concluídas']
            })
        
        # Fase 2: Alta prioridade
        high_recs = [r for r in recommendations if r.score.priority_level == 'high']
        if high_recs:
            phases.append({
                'phase': 2,
                'name': 'Consolidações de Alta Prioridade',
                'description': 'Consolidações importantes com bom retorno sobre investimento',
                'recommendations': [r.recommendation_id for r in high_recs],
                'estimated_time': sum(r.impact_analysis.estimated_time_hours for r in high_recs),
                'success_criteria': ['Consolidações de alta prioridade concluídas']
            })
        
        # Fase 3: Média prioridade
        medium_recs = [r for r in recommendations if r.score.priority_level == 'medium']
        if medium_recs:
            phases.append({
                'phase': 3,
                'name': 'Consolidações de Média Prioridade',
                'description': 'Melhorias incrementais na estrutura',
                'recommendations': [r.recommendation_id for r in medium_recs],
                'estimated_time': sum(r.impact_analysis.estimated_time_hours for r in medium_recs),
                'success_criteria': ['Melhorias incrementais implementadas']
            })
        
        return phases
    
    def _calculate_expected_benefits(self, recommendations: List[ConsolidationRecommendation]) -> List[str]:
        """Calcula benefícios esperados do plano."""
        benefits = []
        
        total_files = len(set(file for r in recommendations for file in r.target_files))
        semantic_count = len([r for r in recommendations if r.consolidation_type == 'semantic'])
        functional_count = len([r for r in recommendations if r.consolidation_type == 'functional'])
        
        benefits.append(f"Redução de {total_files} arquivos redundantes")
        benefits.append(f"Eliminação de {semantic_count} duplicações semânticas")
        benefits.append(f"Consolidação de {functional_count} duplicações funcionais")
        benefits.append("Melhoria na manutenibilidade do código")
        benefits.append("Redução da complexidade estrutural")
        benefits.append("Padronização de padrões de desenvolvimento")
        
        return benefits
    
    def _identify_risks_and_mitigations(self, recommendations: List[ConsolidationRecommendation]) -> List[Dict[str, str]]:
        """Identifica riscos e mitigações."""
        risks = []
        
        high_risk_count = len([r for r in recommendations if r.refactoring_pattern.risk_level == 'high'])
        if high_risk_count > 0:
            risks.append({
                'risk': f'{high_risk_count} consolidações de alto risco identificadas',
                'mitigation': 'Implementar testes abrangentes e rollback automático'
            })
        
        api_count = len([r for r in recommendations if r.consolidation_type == 'api'])
        if api_count > 0:
            risks.append({
                'risk': 'Mudanças em APIs podem quebrar clientes existentes',
                'mitigation': 'Implementar versionamento e migração gradual'
            })
        
        risks.append({
            'risk': 'Perda de funcionalidade durante consolidação',
            'mitigation': 'Backup completo e testes de regressão'
        })
        
        return risks
    
    def _define_success_metrics(self, recommendations: List[ConsolidationRecommendation]) -> List[str]:
        """Define métricas de sucesso."""
        return [
            "Redução de pelo menos 40% na duplicação de código",
            "Melhoria de 30% nas métricas de manutenibilidade",
            "Zero quebras em funcionalidade existente",
            "Redução do tempo de build em 20%",
            "Melhoria na cobertura de testes",
            "Feedback positivo da equipe de desenvolvimento"
        ]


class ImpactAnalyzer:
    """Analisador de impacto para mudanças propostas."""
    
    def analyze_semantic_consolidation(self, doc1: DocumentInfo, doc2: DocumentInfo,
                                     similarity: SemanticSimilarity) -> ImpactAnalysis:
        """Analisa impacto de consolidação semântica."""
        affected_files = [doc1.path, doc2.path]
        
        # Adicionar arquivos que referenciam estes documentos
        affected_files.extend(doc1.dependencies)
        affected_files.extend(doc2.dependencies)
        
        breaking_changes = []
        if doc1.doc_type != doc2.doc_type:
            breaking_changes.append("Mudança de tipo de documento pode afetar processamento")
        
        dependencies_impact = list(set(doc1.dependencies + doc2.dependencies))
        
        testing_requirements = [
            "Validar que todo conteúdo foi preservado",
            "Testar links internos e referências",
            "Verificar formatação e estrutura"
        ]
        
        # Estimar tempo baseado no tamanho dos documentos
        estimated_time = max(2, (doc1.size + doc2.size) // 1000)
        
        return ImpactAnalysis(
            affected_files=list(set(affected_files)),
            breaking_changes=breaking_changes,
            dependencies_impact=dependencies_impact,
            testing_requirements=testing_requirements,
            rollback_complexity='low',
            estimated_time_hours=estimated_time
        )
    
    def analyze_functional_consolidation(self, duplicate: FunctionalDuplicate) -> ImpactAnalysis:
        """Analisa impacto de consolidação funcional."""
        if hasattr(duplicate.element1, 'file_path'):
            affected_files = [duplicate.element1.file_path, duplicate.element2.file_path]
        else:
            affected_files = []
        
        breaking_changes = [
            "Mudança na assinatura de função pode quebrar chamadas existentes"
        ]
        
        testing_requirements = [
            "Testes unitários para nova função unificada",
            "Testes de integração para verificar compatibilidade",
            "Testes de regressão para funcionalidade existente"
        ]
        
        return ImpactAnalysis(
            affected_files=affected_files,
            breaking_changes=breaking_changes,
            dependencies_impact=[],
            testing_requirements=testing_requirements,
            rollback_complexity='medium',
            estimated_time_hours=8
        )
    
    def analyze_api_consolidation(self, duplicate: FunctionalDuplicate) -> ImpactAnalysis:
        """Analisa impacto de consolidação de API."""
        api1 = duplicate.element1
        api2 = duplicate.element2
        
        affected_files = [api1.file_path, api2.file_path]
        
        breaking_changes = [
            f"Endpoint {api1.method} {api1.path} será modificado ou removido",
            f"Endpoint {api2.method} {api2.path} será modificado ou removido",
            "Clientes existentes podem ser afetados"
        ]
        
        testing_requirements = [
            "Testes de API para novo endpoint unificado",
            "Testes de compatibilidade com clientes existentes",
            "Testes de carga e performance"
        ]
        
        return ImpactAnalysis(
            affected_files=affected_files,
            breaking_changes=breaking_changes,
            dependencies_impact=["Clientes da API", "Documentação da API"],
            testing_requirements=testing_requirements,
            rollback_complexity='high',
            estimated_time_hours=20
        )