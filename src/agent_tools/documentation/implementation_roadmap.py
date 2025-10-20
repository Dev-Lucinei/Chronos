#!/usr/bin/env python3
"""
Sistema de Roadmaps de Implementação Priorizados

Este módulo desenvolve sistema de priority scoring baseado em impacto e esforço,
cria estimativas de recursos e timeline para implementações e implementa
dashboard de métricas de progresso e eficiência.

Requisitos: 5.4, 5.5
"""

import json
import math
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from enum import Enum

# Importação condicional para evitar problemas de import relativo
try:
    from .maintainability_metrics import MaintainabilityReport, MaintainabilityMetricsSystem
    from .refactoring_suggestions import RefactoringPlan, RefactoringPlanGenerator, RefactoringSuggestion, Priority
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent))
    from maintainability_metrics import MaintainabilityReport, MaintainabilityMetricsSystem
    from refactoring_suggestions import RefactoringPlan, RefactoringPlanGenerator, RefactoringSuggestion, Priority


class ImpactLevel(Enum):
    """Níveis de impacto para priorização."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RoadmapPhase(Enum):
    """Fases do roadmap de implementação."""
    IMMEDIATE = "immediate"     # 0-2 semanas
    SHORT_TERM = "short_term"   # 2-8 semanas
    MEDIUM_TERM = "medium_term" # 2-6 meses
    LONG_TERM = "long_term"     # 6+ meses


@dataclass
class ResourceEstimate:
    """Estimativa de recursos necessários."""
    developer_hours: float
    senior_developer_hours: float
    architect_hours: float
    qa_hours: float
    total_hours: float
    estimated_cost: float
    team_size: int


@dataclass
class TimelineEstimate:
    """Estimativa de timeline de implementação."""
    start_date: datetime
    end_date: datetime
    duration_days: int
    duration_weeks: float
    phase: RoadmapPhase
    dependencies: List[str]
    milestones: List[str]


@dataclass
class PriorityScore:
    """Score de priorização detalhado."""
    impact_score: float
    effort_score: float
    roi_score: float
    risk_score: float
    business_value_score: float
    technical_debt_score: float
    final_priority_score: float
    priority_level: ImpactLevel


@dataclass
class RoadmapItem:
    """Item individual do roadmap."""
    id: str
    title: str
    description: str
    file_path: str
    priority_score: PriorityScore
    resource_estimate: ResourceEstimate
    timeline_estimate: TimelineEstimate
    dependencies: List[str]
    success_criteria: List[str]
    risks: List[str]
    benefits: List[str]


@dataclass
class ImplementationRoadmap:
    """Roadmap completo de implementação."""
    project_name: str
    created_date: datetime
    total_items: int
    phases: Dict[str, List[RoadmapItem]]
    total_effort_hours: float
    total_estimated_cost: float
    estimated_completion_date: datetime
    success_metrics: Dict[str, float]
    risk_assessment: Dict[str, Any]
    resource_allocation: Dict[str, float]


class PriorityScorer:
    """Sistema de scoring de prioridade baseado em múltiplos fatores."""
    
    def __init__(self):
        self.weights = {
            'impact': 0.3,
            'effort': 0.2,
            'roi': 0.25,
            'risk': 0.1,
            'business_value': 0.1,
            'technical_debt': 0.05
        }
    
    def calculate_priority_score(self, refactoring_plan: RefactoringPlan, 
                                maintainability_report: MaintainabilityReport) -> PriorityScore:
        """Calcula score de prioridade para um plano de refatoração."""
        
        # Score de impacto (baseado no número e tipo de sugestões)
        impact_score = self._calculate_impact_score(refactoring_plan)
        
        # Score de esforço (inverso - menor esforço = maior score)
        effort_score = self._calculate_effort_score(refactoring_plan)
        
        # Score de ROI
        roi_score = self._calculate_roi_score(refactoring_plan)
        
        # Score de risco (baseado na complexidade atual)
        risk_score = self._calculate_risk_score(maintainability_report)
        
        # Score de valor de negócio
        business_value_score = self._calculate_business_value_score(refactoring_plan)
        
        # Score de débito técnico
        technical_debt_score = self._calculate_technical_debt_score(maintainability_report)
        
        # Score final ponderado
        final_score = (
            impact_score * self.weights['impact'] +
            effort_score * self.weights['effort'] +
            roi_score * self.weights['roi'] +
            risk_score * self.weights['risk'] +
            business_value_score * self.weights['business_value'] +
            technical_debt_score * self.weights['technical_debt']
        )
        
        # Determinar nível de prioridade
        priority_level = self._determine_priority_level(final_score)
        
        return PriorityScore(
            impact_score=impact_score,
            effort_score=effort_score,
            roi_score=roi_score,
            risk_score=risk_score,
            business_value_score=business_value_score,
            technical_debt_score=technical_debt_score,
            final_priority_score=final_score,
            priority_level=priority_level
        )
    
    def _calculate_impact_score(self, plan: RefactoringPlan) -> float:
        """Calcula score de impacto baseado nas sugestões."""
        if not plan.suggestions:
            return 0.0
        
        # Pesos por prioridade de sugestão
        priority_weights = {
            'critical': 10,
            'high': 7,
            'medium': 4,
            'low': 1
        }
        
        total_impact = 0
        for suggestion in plan.suggestions:
            priority_str = suggestion.priority.value if hasattr(suggestion.priority, 'value') else str(suggestion.priority)
            weight = priority_weights.get(priority_str, 1)
            total_impact += weight * suggestion.estimated_benefit_score
        
        # Normalizar para 0-100
        max_possible = len(plan.suggestions) * 10 * 10  # max suggestions * max weight * max benefit
        normalized_score = min((total_impact / max(max_possible, 1)) * 100, 100)
        
        return normalized_score
    
    def _calculate_effort_score(self, plan: RefactoringPlan) -> float:
        """Calcula score de esforço (inverso - menor esforço = maior score)."""
        if plan.total_estimated_effort == 0:
            return 100.0
        
        # Esforço máximo considerado "normal" (40 horas)
        max_normal_effort = 40.0
        
        # Score inverso - quanto menor o esforço, maior o score
        effort_ratio = min(plan.total_estimated_effort / max_normal_effort, 2.0)  # Cap em 2x
        effort_score = max(0, 100 - (effort_ratio * 50))
        
        return effort_score
    
    def _calculate_roi_score(self, plan: RefactoringPlan) -> float:
        """Calcula score de ROI."""
        if plan.overall_roi <= 0:
            return 0.0
        
        # ROI de 200% = score 50, ROI de 500% = score 100
        roi_score = min((plan.overall_roi / 500) * 100, 100)
        
        return roi_score
    
    def _calculate_risk_score(self, report: MaintainabilityReport) -> float:
        """Calcula score de risco (baseado na complexidade atual)."""
        # Risco baseado na complexidade e débito técnico
        complexity_risk = min(report.complexity_metrics.cyclomatic_complexity / 20 * 50, 50)
        debt_risk = min(report.technical_debt_metrics.debt_score / 2, 50)
        
        # Score total de risco (inverso - maior risco = menor score)
        total_risk = complexity_risk + debt_risk
        risk_score = max(0, 100 - total_risk)
        
        return risk_score
    
    def _calculate_business_value_score(self, plan: RefactoringPlan) -> float:
        """Calcula score de valor de negócio."""
        # Valor baseado no número de design patterns e tipo de refatorações
        pattern_value = len(plan.design_patterns) * 10  # Cada pattern vale 10 pontos
        
        # Valor baseado em tipos de refatoração importantes
        important_refactorings = 0
        for suggestion in plan.suggestions:
            ref_type = suggestion.refactoring_type.value if hasattr(suggestion.refactoring_type, 'value') else str(suggestion.refactoring_type)
            if ref_type in ['extract_method', 'extract_class', 'apply_design_pattern']:
                important_refactorings += 1
        
        refactoring_value = important_refactorings * 5
        
        total_value = pattern_value + refactoring_value
        business_score = min(total_value, 100)
        
        return business_score
    
    def _calculate_technical_debt_score(self, report: MaintainabilityReport) -> float:
        """Calcula score baseado no débito técnico atual."""
        # Quanto maior o débito técnico, maior a necessidade de refatoração
        debt_score = report.technical_debt_metrics.debt_score
        
        # Normalizar para 0-100 (debt_score já está em 0-100)
        return debt_score
    
    def _determine_priority_level(self, final_score: float) -> ImpactLevel:
        """Determina nível de prioridade baseado no score final."""
        if final_score >= 80:
            return ImpactLevel.CRITICAL
        elif final_score >= 60:
            return ImpactLevel.HIGH
        elif final_score >= 40:
            return ImpactLevel.MEDIUM
        else:
            return ImpactLevel.LOW


class ResourceEstimator:
    """Estimador de recursos necessários para implementação."""
    
    def __init__(self):
        self.hourly_rates = {
            'developer': 100,
            'senior_developer': 150,
            'architect': 200,
            'qa': 80
        }
    
    def estimate_resources(self, plan: RefactoringPlan, priority_score: PriorityScore) -> ResourceEstimate:
        """Estima recursos necessários para implementar um plano."""
        
        total_hours = plan.total_estimated_effort
        
        # Distribuição de horas por tipo de profissional
        if priority_score.priority_level == ImpactLevel.CRITICAL:
            # Projetos críticos precisam de mais seniores
            senior_ratio = 0.6
            architect_ratio = 0.2
            developer_ratio = 0.2
        elif priority_score.priority_level == ImpactLevel.HIGH:
            senior_ratio = 0.4
            architect_ratio = 0.1
            developer_ratio = 0.5
        else:
            senior_ratio = 0.2
            architect_ratio = 0.05
            developer_ratio = 0.75
        
        senior_hours = total_hours * senior_ratio
        architect_hours = total_hours * architect_ratio
        developer_hours = total_hours * developer_ratio
        qa_hours = total_hours * 0.3  # 30% do tempo total para QA
        
        # Calcular custo total
        total_cost = (
            developer_hours * self.hourly_rates['developer'] +
            senior_hours * self.hourly_rates['senior_developer'] +
            architect_hours * self.hourly_rates['architect'] +
            qa_hours * self.hourly_rates['qa']
        )
        
        # Determinar tamanho da equipe
        team_size = self._calculate_team_size(total_hours, priority_score)
        
        return ResourceEstimate(
            developer_hours=developer_hours,
            senior_developer_hours=senior_hours,
            architect_hours=architect_hours,
            qa_hours=qa_hours,
            total_hours=total_hours + qa_hours,
            estimated_cost=total_cost,
            team_size=team_size
        )
    
    def _calculate_team_size(self, total_hours: float, priority_score: PriorityScore) -> int:
        """Calcula tamanho ideal da equipe."""
        if priority_score.priority_level == ImpactLevel.CRITICAL:
            # Projetos críticos: 1 pessoa para cada 20 horas
            return max(1, min(int(total_hours / 20), 5))
        elif priority_score.priority_level == ImpactLevel.HIGH:
            # Projetos altos: 1 pessoa para cada 30 horas
            return max(1, min(int(total_hours / 30), 3))
        else:
            # Projetos médios/baixos: 1 pessoa para cada 40 horas
            return max(1, min(int(total_hours / 40), 2))


class TimelineEstimator:
    """Estimador de timeline de implementação."""
    
    def __init__(self):
        self.working_hours_per_day = 8
        self.working_days_per_week = 5
    
    def estimate_timeline(self, resource_estimate: ResourceEstimate, 
                         priority_score: PriorityScore, 
                         start_date: datetime = None) -> TimelineEstimate:
        """Estima timeline de implementação."""
        
        if start_date is None:
            start_date = datetime.now()
        
        # Calcular duração baseada na equipe
        effective_hours_per_day = self.working_hours_per_day * resource_estimate.team_size * 0.8  # 80% de eficiência
        
        # Calcular dias necessários
        duration_days = math.ceil(resource_estimate.total_hours / effective_hours_per_day)
        
        # Ajustar para dias úteis
        duration_weeks = duration_days / self.working_days_per_week
        
        # Calcular data de fim
        end_date = start_date + timedelta(days=duration_days * 1.4)  # Buffer de 40%
        
        # Determinar fase do roadmap
        phase = self._determine_phase(duration_weeks, priority_score)
        
        # Gerar dependências e milestones
        dependencies = self._generate_dependencies(priority_score)
        milestones = self._generate_milestones(duration_weeks)
        
        return TimelineEstimate(
            start_date=start_date,
            end_date=end_date,
            duration_days=duration_days,
            duration_weeks=duration_weeks,
            phase=phase,
            dependencies=dependencies,
            milestones=milestones
        )
    
    def _determine_phase(self, duration_weeks: float, priority_score: PriorityScore) -> RoadmapPhase:
        """Determina fase do roadmap baseada na duração e prioridade."""
        if priority_score.priority_level == ImpactLevel.CRITICAL:
            return RoadmapPhase.IMMEDIATE
        elif duration_weeks <= 2:
            return RoadmapPhase.IMMEDIATE
        elif duration_weeks <= 8:
            return RoadmapPhase.SHORT_TERM
        elif duration_weeks <= 24:
            return RoadmapPhase.MEDIUM_TERM
        else:
            return RoadmapPhase.LONG_TERM
    
    def _generate_dependencies(self, priority_score: PriorityScore) -> List[str]:
        """Gera lista de dependências típicas."""
        dependencies = []
        
        if priority_score.priority_level in [ImpactLevel.CRITICAL, ImpactLevel.HIGH]:
            dependencies.extend([
                "Aprovação da arquitetura",
                "Revisão de código obrigatória",
                "Testes de regressão completos"
            ])
        
        dependencies.extend([
            "Backup do código atual",
            "Ambiente de desenvolvimento configurado",
            "Documentação atualizada"
        ])
        
        return dependencies
    
    def _generate_milestones(self, duration_weeks: float) -> List[str]:
        """Gera milestones baseados na duração."""
        milestones = ["Início do projeto"]
        
        if duration_weeks > 2:
            milestones.append("Análise e planejamento concluídos")
        
        if duration_weeks > 4:
            milestones.append("Implementação 50% concluída")
        
        if duration_weeks > 8:
            milestones.append("Testes iniciais concluídos")
        
        milestones.extend([
            "Implementação concluída",
            "Testes finais aprovados",
            "Deploy em produção"
        ])
        
        return milestones


class RoadmapGenerator:
    """Gerador de roadmaps de implementação priorizados."""
    
    def __init__(self):
        self.priority_scorer = PriorityScorer()
        self.resource_estimator = ResourceEstimator()
        self.timeline_estimator = TimelineEstimator()
        self.metrics_system = MaintainabilityMetricsSystem()
        self.plan_generator = RefactoringPlanGenerator()
    
    def generate_roadmap(self, directory_path: str, project_name: str = "Agent Tools Toolkit") -> ImplementationRoadmap:
        """Gera roadmap completo de implementação para um projeto."""
        print(f"🗺️  Gerando roadmap de implementação para: {project_name}")
        
        # Gerar planos de refatoração
        refactoring_plans = self.plan_generator.generate_directory_plan(directory_path)
        
        # Gerar relatórios de manutenibilidade
        maintainability_reports = self.metrics_system.analyze_directory(directory_path)
        
        # Criar mapeamento de relatórios por arquivo
        reports_by_file = {report.file_path: report for report in maintainability_reports}
        
        # Gerar itens do roadmap
        roadmap_items = []
        total_effort = 0
        total_cost = 0
        
        for i, plan in enumerate(refactoring_plans):
            # Obter relatório de manutenibilidade correspondente
            maintainability_report = reports_by_file.get(plan.file_path)
            if not maintainability_report:
                continue
            
            # Calcular scores de prioridade
            priority_score = self.priority_scorer.calculate_priority_score(plan, maintainability_report)
            
            # Estimar recursos
            resource_estimate = self.resource_estimator.estimate_resources(plan, priority_score)
            
            # Estimar timeline
            timeline_estimate = self.timeline_estimator.estimate_timeline(resource_estimate, priority_score)
            
            # Criar item do roadmap
            roadmap_item = RoadmapItem(
                id=f"ITEM_{i+1:03d}",
                title=f"Refatoração de {Path(plan.file_path).name}",
                description=f"Implementar {len(plan.suggestions)} sugestões de refatoração e {len(plan.design_patterns)} design patterns",
                file_path=plan.file_path,
                priority_score=priority_score,
                resource_estimate=resource_estimate,
                timeline_estimate=timeline_estimate,
                dependencies=timeline_estimate.dependencies,
                success_criteria=self._generate_success_criteria(plan, maintainability_report),
                risks=self._generate_risks(plan, priority_score),
                benefits=self._generate_benefits(plan, maintainability_report)
            )
            
            roadmap_items.append(roadmap_item)
            total_effort += resource_estimate.total_hours
            total_cost += resource_estimate.estimated_cost
        
        # Organizar por fases
        phases = self._organize_by_phases(roadmap_items)
        
        # Calcular métricas de sucesso
        success_metrics = self._calculate_success_metrics(roadmap_items, maintainability_reports)
        
        # Avaliar riscos
        risk_assessment = self._assess_risks(roadmap_items)
        
        # Calcular alocação de recursos
        resource_allocation = self._calculate_resource_allocation(roadmap_items)
        
        # Estimar data de conclusão
        completion_date = self._estimate_completion_date(phases)
        
        roadmap = ImplementationRoadmap(
            project_name=project_name,
            created_date=datetime.now(),
            total_items=len(roadmap_items),
            phases=phases,
            total_effort_hours=total_effort,
            total_estimated_cost=total_cost,
            estimated_completion_date=completion_date,
            success_metrics=success_metrics,
            risk_assessment=risk_assessment,
            resource_allocation=resource_allocation
        )
        
        print(f"✅ Roadmap gerado: {len(roadmap_items)} itens em {len(phases)} fases")
        return roadmap 
   
    def _generate_success_criteria(self, plan: RefactoringPlan, report: MaintainabilityReport) -> List[str]:
        """Gera critérios de sucesso para um item do roadmap."""
        criteria = []
        
        # Critérios baseados em complexidade
        if report.complexity_metrics.cyclomatic_complexity > 10:
            target_complexity = max(5, report.complexity_metrics.cyclomatic_complexity - 5)
            criteria.append(f"Reduzir complexidade ciclomática para < {target_complexity}")
        
        # Critérios baseados em documentação
        if report.documentation_metrics.coverage_percentage < 80:
            criteria.append("Atingir cobertura de documentação > 80%")
        
        # Critérios baseados em débito técnico
        if report.technical_debt_metrics.debt_score > 50:
            criteria.append("Reduzir score de débito técnico em 30%")
        
        # Critérios baseados em ROI
        if plan.overall_roi > 200:
            criteria.append(f"Confirmar ROI de {plan.overall_roi:.1f}% através de métricas")
        
        # Critérios gerais
        criteria.extend([
            "Todos os testes passando",
            "Code review aprovado",
            "Documentação atualizada"
        ])
        
        return criteria
    
    def _generate_risks(self, plan: RefactoringPlan, priority_score: PriorityScore) -> List[str]:
        """Gera lista de riscos para um item do roadmap."""
        risks = []
        
        # Riscos baseados na prioridade
        if priority_score.priority_level == ImpactLevel.CRITICAL:
            risks.extend([
                "Alto impacto em caso de falha",
                "Pressão de tempo pode comprometer qualidade",
                "Dependências críticas podem causar atrasos"
            ])
        
        # Riscos baseados no esforço
        if plan.total_estimated_effort > 40:
            risks.extend([
                "Projeto complexo pode exceder estimativas",
                "Necessidade de coordenação entre múltiplos desenvolvedores"
            ])
        
        # Riscos baseados no número de sugestões
        if len(plan.suggestions) > 10:
            risks.append("Muitas mudanças simultâneas podem introduzir bugs")
        
        # Riscos gerais
        risks.extend([
            "Mudanças podem afetar funcionalidade existente",
            "Estimativas podem ser imprecisas",
            "Recursos podem não estar disponíveis quando necessário"
        ])
        
        return risks
    
    def _generate_benefits(self, plan: RefactoringPlan, report: MaintainabilityReport) -> List[str]:
        """Gera lista de benefícios para um item do roadmap."""
        benefits = []
        
        # Benefícios baseados em ROI
        if plan.overall_roi > 300:
            benefits.append(f"Alto ROI de {plan.overall_roi:.1f}%")
        
        # Benefícios baseados em complexidade
        if report.complexity_metrics.cyclomatic_complexity > 15:
            benefits.append("Significativa redução de complexidade")
        
        # Benefícios baseados em débito técnico
        if report.technical_debt_metrics.debt_score > 60:
            benefits.append("Redução substancial de débito técnico")
        
        # Benefícios baseados em design patterns
        if len(plan.design_patterns) > 0:
            benefits.append(f"Implementação de {len(plan.design_patterns)} design patterns")
        
        # Benefícios gerais
        benefits.extend([
            "Melhoria na manutenibilidade do código",
            "Redução de bugs futuros",
            "Facilita desenvolvimento de novas funcionalidades",
            "Melhora experiência do desenvolvedor"
        ])
        
        return benefits
    
    def _organize_by_phases(self, roadmap_items: List[RoadmapItem]) -> Dict[str, List[RoadmapItem]]:
        """Organiza itens do roadmap por fases."""
        phases = {
            RoadmapPhase.IMMEDIATE.value: [],
            RoadmapPhase.SHORT_TERM.value: [],
            RoadmapPhase.MEDIUM_TERM.value: [],
            RoadmapPhase.LONG_TERM.value: []
        }
        
        # Ordenar por prioridade
        sorted_items = sorted(roadmap_items, key=lambda x: x.priority_score.final_priority_score, reverse=True)
        
        for item in sorted_items:
            phase = item.timeline_estimate.phase.value
            phases[phase].append(item)
        
        return phases
    
    def _calculate_success_metrics(self, roadmap_items: List[RoadmapItem], 
                                 maintainability_reports: List[MaintainabilityReport]) -> Dict[str, float]:
        """Calcula métricas de sucesso esperadas."""
        if not maintainability_reports:
            return {}
        
        # Métricas atuais
        current_avg_complexity = sum(r.complexity_metrics.cyclomatic_complexity for r in maintainability_reports) / len(maintainability_reports)
        current_avg_doc_coverage = sum(r.documentation_metrics.coverage_percentage for r in maintainability_reports) / len(maintainability_reports)
        current_avg_debt = sum(r.technical_debt_metrics.debt_score for r in maintainability_reports) / len(maintainability_reports)
        current_avg_maintainability = sum(r.overall_maintainability_score for r in maintainability_reports) / len(maintainability_reports)
        
        # Metas de melhoria
        target_complexity_reduction = 30  # 30% de redução
        target_doc_coverage_increase = 20  # 20% de aumento
        target_debt_reduction = 40  # 40% de redução
        target_maintainability_increase = 25  # 25% de aumento
        
        return {
            'current_avg_complexity': round(current_avg_complexity, 2),
            'target_avg_complexity': round(current_avg_complexity * (1 - target_complexity_reduction/100), 2),
            'current_avg_doc_coverage': round(current_avg_doc_coverage, 2),
            'target_avg_doc_coverage': round(min(current_avg_doc_coverage * (1 + target_doc_coverage_increase/100), 100), 2),
            'current_avg_debt_score': round(current_avg_debt, 2),
            'target_avg_debt_score': round(current_avg_debt * (1 - target_debt_reduction/100), 2),
            'current_avg_maintainability': round(current_avg_maintainability, 2),
            'target_avg_maintainability': round(min(current_avg_maintainability * (1 + target_maintainability_increase/100), 100), 2),
            'expected_roi': round(sum(item.priority_score.roi_score for item in roadmap_items) / max(len(roadmap_items), 1), 2)
        }
    
    def _assess_risks(self, roadmap_items: List[RoadmapItem]) -> Dict[str, Any]:
        """Avalia riscos gerais do roadmap."""
        total_items = len(roadmap_items)
        critical_items = len([item for item in roadmap_items if item.priority_score.priority_level == ImpactLevel.CRITICAL])
        high_effort_items = len([item for item in roadmap_items if item.resource_estimate.total_hours > 40])
        
        # Calcular score de risco geral
        risk_factors = {
            'high_complexity_ratio': critical_items / max(total_items, 1),
            'high_effort_ratio': high_effort_items / max(total_items, 1),
            'resource_contention': min(sum(item.resource_estimate.team_size for item in roadmap_items) / 10, 1),
            'timeline_pressure': len([item for item in roadmap_items if item.timeline_estimate.phase == RoadmapPhase.IMMEDIATE]) / max(total_items, 1)
        }
        
        overall_risk_score = sum(risk_factors.values()) / len(risk_factors) * 100
        
        return {
            'overall_risk_score': round(overall_risk_score, 2),
            'risk_factors': risk_factors,
            'mitigation_strategies': [
                "Implementar revisões de código obrigatórias",
                "Criar ambiente de testes robusto",
                "Estabelecer checkpoints regulares",
                "Manter documentação atualizada",
                "Planejar recursos com buffer de 20%"
            ]
        }
    
    def _calculate_resource_allocation(self, roadmap_items: List[RoadmapItem]) -> Dict[str, float]:
        """Calcula alocação de recursos por tipo."""
        total_dev_hours = sum(item.resource_estimate.developer_hours for item in roadmap_items)
        total_senior_hours = sum(item.resource_estimate.senior_developer_hours for item in roadmap_items)
        total_architect_hours = sum(item.resource_estimate.architect_hours for item in roadmap_items)
        total_qa_hours = sum(item.resource_estimate.qa_hours for item in roadmap_items)
        
        total_hours = total_dev_hours + total_senior_hours + total_architect_hours + total_qa_hours
        
        if total_hours == 0:
            return {}
        
        return {
            'developer_percentage': round((total_dev_hours / total_hours) * 100, 1),
            'senior_developer_percentage': round((total_senior_hours / total_hours) * 100, 1),
            'architect_percentage': round((total_architect_hours / total_hours) * 100, 1),
            'qa_percentage': round((total_qa_hours / total_hours) * 100, 1),
            'total_developer_hours': round(total_dev_hours, 1),
            'total_senior_hours': round(total_senior_hours, 1),
            'total_architect_hours': round(total_architect_hours, 1),
            'total_qa_hours': round(total_qa_hours, 1)
        }
    
    def _estimate_completion_date(self, phases: Dict[str, List[RoadmapItem]]) -> datetime:
        """Estima data de conclusão do roadmap completo."""
        latest_date = datetime.now()
        
        for phase_items in phases.values():
            for item in phase_items:
                if item.timeline_estimate.end_date > latest_date:
                    latest_date = item.timeline_estimate.end_date
        
        return latest_date
    
    def save_roadmap(self, roadmap: ImplementationRoadmap, output_file: str):
        """Salva roadmap em arquivo JSON."""
        roadmap_dict = asdict(roadmap)
        
        # Converter datetime para string
        roadmap_dict['created_date'] = roadmap_dict['created_date'].isoformat()
        roadmap_dict['estimated_completion_date'] = roadmap_dict['estimated_completion_date'].isoformat()
        
        # Converter enums e datetime em itens
        for phase_name, items in roadmap_dict['phases'].items():
            for item in items:
                # Converter datetime
                item['timeline_estimate']['start_date'] = datetime.fromisoformat(item['timeline_estimate']['start_date']).isoformat() if isinstance(item['timeline_estimate']['start_date'], str) else item['timeline_estimate']['start_date'].isoformat()
                item['timeline_estimate']['end_date'] = datetime.fromisoformat(item['timeline_estimate']['end_date']).isoformat() if isinstance(item['timeline_estimate']['end_date'], str) else item['timeline_estimate']['end_date'].isoformat()
                
                # Converter enums
                item['priority_score']['priority_level'] = item['priority_score']['priority_level'].value if hasattr(item['priority_score']['priority_level'], 'value') else str(item['priority_score']['priority_level'])
                item['timeline_estimate']['phase'] = item['timeline_estimate']['phase'].value if hasattr(item['timeline_estimate']['phase'], 'value') else str(item['timeline_estimate']['phase'])
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(roadmap_dict, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Roadmap salvo em: {output_file}")
    
    def generate_dashboard_data(self, roadmap: ImplementationRoadmap) -> Dict[str, Any]:
        """Gera dados para dashboard de métricas de progresso."""
        dashboard_data = {
            'project_overview': {
                'name': roadmap.project_name,
                'total_items': roadmap.total_items,
                'total_effort_hours': roadmap.total_effort_hours,
                'total_cost': roadmap.total_estimated_cost,
                'completion_date': roadmap.estimated_completion_date.strftime('%Y-%m-%d'),
                'phases_count': len(roadmap.phases)
            },
            'phase_breakdown': {},
            'priority_distribution': {},
            'resource_allocation': roadmap.resource_allocation,
            'success_metrics': roadmap.success_metrics,
            'risk_assessment': roadmap.risk_assessment,
            'timeline_milestones': []
        }
        
        # Breakdown por fase
        for phase_name, items in roadmap.phases.items():
            dashboard_data['phase_breakdown'][phase_name] = {
                'item_count': len(items),
                'total_effort': sum(item.resource_estimate.total_hours for item in items),
                'total_cost': sum(item.resource_estimate.estimated_cost for item in items),
                'avg_priority_score': sum(item.priority_score.final_priority_score for item in items) / max(len(items), 1)
            }
        
        # Distribuição de prioridades
        priority_counts = {}
        for phase_items in roadmap.phases.values():
            for item in phase_items:
                priority = item.priority_score.priority_level.value
                priority_counts[priority] = priority_counts.get(priority, 0) + 1
        
        dashboard_data['priority_distribution'] = priority_counts
        
        # Milestones do timeline
        all_items = []
        for phase_items in roadmap.phases.values():
            all_items.extend(phase_items)
        
        # Ordenar por data de início
        sorted_items = sorted(all_items, key=lambda x: x.timeline_estimate.start_date)
        
        for item in sorted_items[:10]:  # Top 10 milestones
            dashboard_data['timeline_milestones'].append({
                'title': item.title,
                'start_date': item.timeline_estimate.start_date.strftime('%Y-%m-%d'),
                'end_date': item.timeline_estimate.end_date.strftime('%Y-%m-%d'),
                'priority': item.priority_score.priority_level.value,
                'effort_hours': item.resource_estimate.total_hours
            })
        
        return dashboard_data


def main():
    """Função principal para teste do sistema."""
    roadmap_generator = RoadmapGenerator()
    
    # Gerar roadmap para diretório src/agent_tools
    roadmap = roadmap_generator.generate_roadmap("src/agent_tools", "Agent Tools Toolkit Refactoring")
    
    # Salvar roadmap
    roadmap_generator.save_roadmap(roadmap, "implementation_roadmap.json")
    
    # Gerar dados do dashboard
    dashboard_data = roadmap_generator.generate_dashboard_data(roadmap)
    
    # Salvar dados do dashboard
    with open("roadmap_dashboard_data.json", 'w', encoding='utf-8') as f:
        json.dump(dashboard_data, f, indent=2, ensure_ascii=False)
    
    # Exibir resumo
    print("\n" + "="*60)
    print("ROADMAP DE IMPLEMENTAÇÃO GERADO")
    print("="*60)
    
    print(f"📋 Projeto: {roadmap.project_name}")
    print(f"📊 Total de itens: {roadmap.total_items}")
    print(f"⏱️  Esforço total: {roadmap.total_effort_hours:.1f} horas")
    print(f"💰 Custo estimado: R$ {roadmap.total_estimated_cost:,.2f}")
    print(f"📅 Conclusão estimada: {roadmap.estimated_completion_date.strftime('%d/%m/%Y')}")
    
    print(f"\n🗂️  Distribuição por fases:")
    for phase_name, items in roadmap.phases.items():
        if items:
            total_effort = sum(item.resource_estimate.total_hours for item in items)
            print(f"   {phase_name}: {len(items)} itens ({total_effort:.1f}h)")
    
    print(f"\n🎯 Métricas de sucesso esperadas:")
    metrics = roadmap.success_metrics
    if metrics:
        print(f"   Complexidade: {metrics.get('current_avg_complexity', 0):.1f} → {metrics.get('target_avg_complexity', 0):.1f}")
        print(f"   Documentação: {metrics.get('current_avg_doc_coverage', 0):.1f}% → {metrics.get('target_avg_doc_coverage', 0):.1f}%")
        print(f"   Débito técnico: {metrics.get('current_avg_debt_score', 0):.1f} → {metrics.get('target_avg_debt_score', 0):.1f}")
        print(f"   Manutenibilidade: {metrics.get('current_avg_maintainability', 0):.1f} → {metrics.get('target_avg_maintainability', 0):.1f}")
    
    print(f"\n⚠️  Avaliação de riscos:")
    risk = roadmap.risk_assessment
    print(f"   Score de risco geral: {risk.get('overall_risk_score', 0):.1f}%")
    
    print(f"\n👥 Alocação de recursos:")
    allocation = roadmap.resource_allocation
    if allocation:
        print(f"   Desenvolvedores: {allocation.get('developer_percentage', 0):.1f}% ({allocation.get('total_developer_hours', 0):.1f}h)")
        print(f"   Seniores: {allocation.get('senior_developer_percentage', 0):.1f}% ({allocation.get('total_senior_hours', 0):.1f}h)")
        print(f"   Arquitetos: {allocation.get('architect_percentage', 0):.1f}% ({allocation.get('total_architect_hours', 0):.1f}h)")
        print(f"   QA: {allocation.get('qa_percentage', 0):.1f}% ({allocation.get('total_qa_hours', 0):.1f}h)")
    
    print(f"\n💾 Arquivos gerados:")
    print(f"   • implementation_roadmap.json")
    print(f"   • roadmap_dashboard_data.json")


if __name__ == "__main__":
    main()