"""Gerador de roadmaps de implementação priorizados."""

from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import json


class Priority(Enum):
    """Níveis de prioridade."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ImplementationPhase(Enum):
    """Fases de implementação."""
    IMMEDIATE = "immediate"  # 0-2 semanas
    SHORT_TERM = "short_term"  # 2-8 semanas
    MEDIUM_TERM = "medium_term"  # 2-6 meses
    LONG_TERM = "long_term"  # 6+ meses


@dataclass
class RoadmapItem:
    """Item do roadmap de implementação."""
    id: str
    title: str
    description: str
    category: str
    priority: Priority
    phase: ImplementationPhase
    estimated_hours: float
    expected_benefit: float
    dependencies: List[str]
    resources_required: List[str]
    success_metrics: List[str]
    risks: List[str]
    start_date: datetime = None
    end_date: datetime = None


class ImplementationRoadmapGenerator:
    """Gerador de roadmaps de implementação com priorização automática."""
    
    def __init__(self):
        self.team_capacity = 40  # Horas por semana
        self.risk_tolerance = 0.7  # 70% de tolerância a risco
        
    def generate_roadmap(self, opportunities: List[Dict[str, Any]], 
                        constraints: Dict[str, Any] = None) -> Dict[str, Any]:
        """Gerar roadmap completo de implementação."""
        if constraints is None:
            constraints = {}
        
        # Converter oportunidades para RoadmapItems
        roadmap_items = self._convert_opportunities_to_items(opportunities)
        
        # Calcular scores de prioridade
        prioritized_items = self._calculate_priority_scores(roadmap_items)
        
        # Resolver dependências
        ordered_items = self._resolve_dependencies(prioritized_items)
        
        # Alocar recursos e cronograma
        scheduled_roadmap = self._schedule_implementation(ordered_items, constraints)
        
        # Gerar métricas e dashboard
        metrics = self._generate_roadmap_metrics(scheduled_roadmap)
        
        return {
            'roadmap': scheduled_roadmap,
            'metrics': metrics,
            'phases': self._organize_by_phases(scheduled_roadmap),
            'timeline': self._generate_timeline(scheduled_roadmap),
            'resource_allocation': self._calculate_resource_allocation(scheduled_roadmap),
            'risk_analysis': self._analyze_roadmap_risks(scheduled_roadmap)
        }
    
    def _convert_opportunities_to_items(self, opportunities: List[Dict[str, Any]]) -> List[RoadmapItem]:
        """Converter oportunidades em itens de roadmap."""
        items = []
        
        for i, opp in enumerate(opportunities):
            # Determinar prioridade
            priority = self._map_priority(opp.get('priority', 'medium'))
            
            # Determinar fase baseada no esforço
            phase = self._determine_phase(opp.get('estimated_effort', 'Médio'))
            
            # Extrair informações
            estimated_hours = self._extract_estimated_hours(opp)
            expected_benefit = opp.get('expected_improvement', 0)
            
            item = RoadmapItem(
                id=f"item_{i+1}",
                title=opp.get('title', f'Oportunidade {i+1}'),
                description=opp.get('description', ''),
                category=opp.get('type', 'general'),
                priority=priority,
                phase=phase,
                estimated_hours=estimated_hours,
                expected_benefit=expected_benefit,
                dependencies=self._extract_dependencies(opp),
                resources_required=self._determine_resources(opp),
                success_metrics=self._define_success_metrics(opp),
                risks=self._identify_risks(opp)
            )
            
            items.append(item)
        
        return items
    
    def _map_priority(self, priority_str: str) -> Priority:
        """Mapear string de prioridade para enum."""
        mapping = {
            'critical': Priority.CRITICAL,
            'high': Priority.HIGH,
            'medium': Priority.MEDIUM,
            'low': Priority.LOW
        }
        return mapping.get(priority_str.lower(), Priority.MEDIUM)
    
    def _determine_phase(self, effort: str) -> ImplementationPhase:
        """Determinar fase baseada no esforço."""
        if effort == 'Baixo':
            return ImplementationPhase.IMMEDIATE
        elif effort == 'Médio':
            return ImplementationPhase.SHORT_TERM
        elif effort == 'Alto':
            return ImplementationPhase.MEDIUM_TERM
        else:
            return ImplementationPhase.LONG_TERM
    
    def _extract_estimated_hours(self, opportunity: Dict[str, Any]) -> float:
        """Extrair horas estimadas da oportunidade."""
        if 'roi_analysis' in opportunity:
            return opportunity['roi_analysis'].get('estimated_hours', 8.0)
        
        effort_mapping = {
            'Baixo': 4.0,
            'Médio': 16.0,
            'Alto': 40.0
        }
        
        effort = opportunity.get('estimated_effort', 'Médio')
        return effort_mapping.get(effort, 16.0)
    
    def _extract_dependencies(self, opportunity: Dict[str, Any]) -> List[str]:
        """Extrair dependências da oportunidade."""
        # Heurística baseada no tipo de oportunidade
        deps = []
        
        if opportunity.get('type') == 'design_pattern':
            deps.append('code_smell_refactoring')
        
        if 'optimization' in opportunity.get('type', ''):
            deps.append('code_quality_improvement')
        
        return deps
    
    def _determine_resources(self, opportunity: Dict[str, Any]) -> List[str]:
        """Determinar recursos necessários."""
        resources = ['developer']
        
        if opportunity.get('type') == 'design_pattern':
            resources.append('senior_developer')
        
        if 'documentation' in opportunity.get('description', '').lower():
            resources.append('technical_writer')
        
        return resources
    
    def _define_success_metrics(self, opportunity: Dict[str, Any]) -> List[str]:
        """Definir métricas de sucesso."""
        metrics = []
        
        if 'complexity' in opportunity.get('description', '').lower():
            metrics.append('Redução da complexidade ciclomática')
        
        if 'maintainability' in opportunity.get('description', '').lower():
            metrics.append('Aumento do índice de manutenibilidade')
        
        if 'documentation' in opportunity.get('description', '').lower():
            metrics.append('Aumento da cobertura de documentação')
        
        if not metrics:
            metrics.append('Melhoria geral da qualidade do código')
        
        return metrics
    
    def _identify_risks(self, opportunity: Dict[str, Any]) -> List[str]:
        """Identificar riscos da implementação."""
        risks = []
        
        effort = opportunity.get('estimated_effort', 'Médio')
        if effort == 'Alto':
            risks.append('Alto esforço pode impactar cronograma')
        
        if opportunity.get('type') == 'design_pattern':
            risks.append('Mudanças arquiteturais podem introduzir bugs')
        
        if 'refactoring' in opportunity.get('title', '').lower():
            risks.append('Refatoração pode quebrar funcionalidade existente')
        
        return risks
    
    def _calculate_priority_scores(self, items: List[RoadmapItem]) -> List[RoadmapItem]:
        """Calcular scores de prioridade para ordenação."""
        priority_weights = {
            Priority.CRITICAL: 100,
            Priority.HIGH: 75,
            Priority.MEDIUM: 50,
            Priority.LOW: 25
        }
        
        for item in items:
            # Score base da prioridade
            priority_score = priority_weights[item.priority]
            
            # Ajustar por benefício esperado
            benefit_factor = min(item.expected_benefit / 100, 1.0)
            
            # Ajustar por esforço (menor esforço = maior score)
            effort_factor = max(0.1, 1.0 - (item.estimated_hours / 100))
            
            # Score final
            item.priority_score = priority_score * (1 + benefit_factor) * effort_factor
        
        return sorted(items, key=lambda x: x.priority_score, reverse=True)
    
    def _resolve_dependencies(self, items: List[RoadmapItem]) -> List[RoadmapItem]:
        """Resolver dependências e reordenar itens."""
        resolved = []
        remaining = items.copy()
        
        while remaining:
            # Encontrar itens sem dependências não resolvidas
            ready_items = []
            
            for item in remaining:
                resolved_ids = [r.id for r in resolved]
                if all(dep in resolved_ids or dep not in [i.id for i in items] 
                      for dep in item.dependencies):
                    ready_items.append(item)
            
            if not ready_items:
                # Se não há itens prontos, pegar o de maior prioridade
                ready_items = [max(remaining, key=lambda x: x.priority_score)]
            
            # Adicionar itens prontos à lista resolvida
            for item in ready_items:
                resolved.append(item)
                remaining.remove(item)
        
        return resolved
    
    def _schedule_implementation(self, items: List[RoadmapItem], 
                               constraints: Dict[str, Any]) -> List[RoadmapItem]:
        """Agendar implementação considerando capacidade e restrições."""
        team_capacity = constraints.get('team_capacity', self.team_capacity)
        start_date = constraints.get('start_date', datetime.now())
        
        current_date = start_date
        weekly_hours_used = 0
        
        for item in items:
            # Se não há capacidade na semana atual, mover para próxima
            if weekly_hours_used + item.estimated_hours > team_capacity:
                current_date += timedelta(weeks=1)
                weekly_hours_used = 0
            
            # Definir datas de início e fim
            item.start_date = current_date
            
            # Calcular duração em dias (assumindo 8h/dia)
            duration_days = max(1, item.estimated_hours / 8)
            item.end_date = current_date + timedelta(days=duration_days)
            
            # Atualizar data atual e horas usadas
            weekly_hours_used += item.estimated_hours
            current_date = item.end_date
        
        return items
    
    def _organize_by_phases(self, items: List[RoadmapItem]) -> Dict[str, List[RoadmapItem]]:
        """Organizar itens por fases de implementação."""
        phases = {phase.value: [] for phase in ImplementationPhase}
        
        for item in items:
            phases[item.phase.value].append(item)
        
        return phases
    
    def _generate_timeline(self, items: List[RoadmapItem]) -> Dict[str, Any]:
        """Gerar timeline do roadmap."""
        if not items:
            return {}
        
        start_date = min(item.start_date for item in items if item.start_date)
        end_date = max(item.end_date for item in items if item.end_date)
        
        # Organizar por mês
        monthly_items = {}
        for item in items:
            if item.start_date:
                month_key = item.start_date.strftime('%Y-%m')
                if month_key not in monthly_items:
                    monthly_items[month_key] = []
                monthly_items[month_key].append(item)
        
        return {
            'start_date': start_date.isoformat() if start_date else None,
            'end_date': end_date.isoformat() if end_date else None,
            'duration_weeks': ((end_date - start_date).days // 7) if start_date and end_date else 0,
            'monthly_breakdown': {
                month: {
                    'items': len(items_list),
                    'total_hours': sum(item.estimated_hours for item in items_list),
                    'priorities': {
                        priority.value: len([i for i in items_list if i.priority == priority])
                        for priority in Priority
                    }
                }
                for month, items_list in monthly_items.items()
            }
        }
    
    def _calculate_resource_allocation(self, items: List[RoadmapItem]) -> Dict[str, Any]:
        """Calcular alocação de recursos."""
        resource_usage = {}
        
        for item in items:
            for resource in item.resources_required:
                if resource not in resource_usage:
                    resource_usage[resource] = {
                        'total_hours': 0,
                        'items': 0,
                        'phases': {phase.value: 0 for phase in ImplementationPhase}
                    }
                
                resource_usage[resource]['total_hours'] += item.estimated_hours
                resource_usage[resource]['items'] += 1
                resource_usage[resource]['phases'][item.phase.value] += item.estimated_hours
        
        return {
            'resource_breakdown': resource_usage,
            'total_hours': sum(item.estimated_hours for item in items),
            'peak_utilization': self._calculate_peak_utilization(items)
        }
    
    def _calculate_peak_utilization(self, items: List[RoadmapItem]) -> Dict[str, float]:
        """Calcular pico de utilização por semana."""
        weekly_hours = {}
        
        for item in items:
            if item.start_date and item.end_date:
                # Distribuir horas ao longo das semanas
                weeks = max(1, (item.end_date - item.start_date).days // 7)
                hours_per_week = item.estimated_hours / weeks
                
                current_week = item.start_date
                for _ in range(weeks):
                    week_key = current_week.strftime('%Y-W%U')
                    weekly_hours[week_key] = weekly_hours.get(week_key, 0) + hours_per_week
                    current_week += timedelta(weeks=1)
        
        peak_week = max(weekly_hours.items(), key=lambda x: x[1]) if weekly_hours else ('', 0)
        
        return {
            'peak_week': peak_week[0],
            'peak_hours': peak_week[1],
            'average_weekly_hours': sum(weekly_hours.values()) / len(weekly_hours) if weekly_hours else 0
        }
    
    def _analyze_roadmap_risks(self, items: List[RoadmapItem]) -> Dict[str, Any]:
        """Analisar riscos do roadmap."""
        risk_categories = {}
        high_risk_items = []
        
        for item in items:
            # Categorizar riscos
            for risk in item.risks:
                category = self._categorize_risk(risk)
                if category not in risk_categories:
                    risk_categories[category] = []
                risk_categories[category].append(risk)
            
            # Identificar itens de alto risco
            risk_score = len(item.risks) * (item.estimated_hours / 10)
            if risk_score > 20:
                high_risk_items.append({
                    'item': item,
                    'risk_score': risk_score,
                    'mitigation_needed': True
                })
        
        return {
            'risk_categories': risk_categories,
            'high_risk_items': high_risk_items,
            'overall_risk_level': self._calculate_overall_risk(items),
            'mitigation_strategies': self._suggest_mitigation_strategies(risk_categories)
        }
    
    def _categorize_risk(self, risk: str) -> str:
        """Categorizar tipo de risco."""
        risk_lower = risk.lower()
        
        if 'cronograma' in risk_lower or 'tempo' in risk_lower:
            return 'schedule'
        elif 'bug' in risk_lower or 'funcionalidade' in risk_lower:
            return 'technical'
        elif 'recurso' in risk_lower or 'capacidade' in risk_lower:
            return 'resource'
        else:
            return 'general'
    
    def _calculate_overall_risk(self, items: List[RoadmapItem]) -> str:
        """Calcular nível geral de risco."""
        total_risk_score = sum(len(item.risks) * item.estimated_hours for item in items)
        total_hours = sum(item.estimated_hours for item in items)
        
        if total_hours == 0:
            return 'low'
        
        risk_ratio = total_risk_score / total_hours
        
        if risk_ratio > 50:
            return 'high'
        elif risk_ratio > 20:
            return 'medium'
        else:
            return 'low'
    
    def _suggest_mitigation_strategies(self, risk_categories: Dict[str, List[str]]) -> Dict[str, List[str]]:
        """Sugerir estratégias de mitigação."""
        strategies = {
            'schedule': [
                'Adicionar buffer de tempo para itens críticos',
                'Implementar checkpoints regulares',
                'Priorizar itens de menor risco primeiro'
            ],
            'technical': [
                'Implementar testes abrangentes',
                'Fazer code review rigoroso',
                'Criar ambiente de staging para validação'
            ],
            'resource': [
                'Treinar equipe em novas tecnologias',
                'Contratar consultores especializados',
                'Redistribuir carga de trabalho'
            ],
            'general': [
                'Monitorar progresso semanalmente',
                'Manter comunicação clara com stakeholders',
                'Documentar decisões e mudanças'
            ]
        }
        
        applicable_strategies = {}
        for category in risk_categories.keys():
            applicable_strategies[category] = strategies.get(category, strategies['general'])
        
        return applicable_strategies
    
    def _generate_roadmap_metrics(self, items: List[RoadmapItem]) -> Dict[str, Any]:
        """Gerar métricas do roadmap."""
        return {
            'total_items': len(items),
            'total_estimated_hours': sum(item.estimated_hours for item in items),
            'expected_total_benefit': sum(item.expected_benefit for item in items),
            'priority_distribution': {
                priority.value: len([i for i in items if i.priority == priority])
                for priority in Priority
            },
            'phase_distribution': {
                phase.value: len([i for i in items if i.phase == phase])
                for phase in ImplementationPhase
            },
            'average_item_hours': sum(item.estimated_hours for item in items) / len(items) if items else 0,
            'roi_projection': self._calculate_roadmap_roi(items)
        }
    
    def _calculate_roadmap_roi(self, items: List[RoadmapItem]) -> Dict[str, float]:
        """Calcular ROI projetado do roadmap."""
        total_investment = sum(item.estimated_hours for item in items)
        total_benefit = sum(item.expected_benefit for item in items)
        
        # Assumir valor monetário por hora (exemplo: $100/hora)
        hourly_rate = 100
        investment_cost = total_investment * hourly_rate
        
        # Assumir que benefício se traduz em economia de horas
        annual_savings = total_benefit * 10  # Heurística: 10h economizadas por ponto de benefício
        savings_value = annual_savings * hourly_rate
        
        roi_percentage = ((savings_value - investment_cost) / investment_cost * 100) if investment_cost > 0 else 0
        payback_months = (investment_cost / (savings_value / 12)) if savings_value > 0 else float('inf')
        
        return {
            'investment_hours': total_investment,
            'investment_cost': investment_cost,
            'annual_savings_hours': annual_savings,
            'annual_savings_value': savings_value,
            'roi_percentage': roi_percentage,
            'payback_months': payback_months
        }