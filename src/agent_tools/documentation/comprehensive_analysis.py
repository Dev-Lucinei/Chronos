#!/usr/bin/env python3
"""
Sistema de Análise Exaustiva e Otimização Estrutural Completa

Este módulo integra todos os sistemas desenvolvidos nas tarefas anteriores
para executar uma análise completa do ecossistema do projeto Agent Tools Toolkit.

Requisitos: 1.1, 2.1, 3.1, 4.1, 5.1
"""

import json
import time
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime

# Importação condicional para evitar problemas de import relativo
try:
    from .duplication_detector import DuplicationDetector
    from .semantic_redundancy_system import SemanticRedundancySystem
    from .obsolescence_detector import ObsolescenceDetector
    from .document_consolidation_system import DocumentConsolidationSystem
    from .maintainability_metrics import MaintainabilityMetricsSystem
    from .refactoring_suggestions import RefactoringPlanGenerator
    from .implementation_roadmap import RoadmapGenerator
except ImportError:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).parent))
    from duplication_detector import DuplicationDetector
    from semantic_redundancy_system import SemanticRedundancySystem
    from obsolescence_detector import ObsolescenceDetector
    from document_consolidation_system import DocumentConsolidationSystem
    from maintainability_metrics import MaintainabilityMetricsSystem
    from refactoring_suggestions import RefactoringPlanGenerator
    from implementation_roadmap import RoadmapGenerator


@dataclass
class ComprehensiveAnalysisResults:
    """Resultados da análise exaustiva completa."""

    project_name: str
    analysis_timestamp: datetime
    execution_time_seconds: float

    # Resultados das análises individuais
    duplication_analysis: Dict[str, Any]
    semantic_analysis: Dict[str, Any]
    obsolescence_analysis: Dict[str, Any]
    consolidation_analysis: Dict[str, Any]
    maintainability_analysis: Dict[str, Any]
    refactoring_analysis: Dict[str, Any]
    roadmap_analysis: Dict[str, Any]

    # Métricas consolidadas
    overall_metrics: Dict[str, Any]
    optimization_opportunities: List[Dict[str, Any]]
    implementation_priorities: List[Dict[str, Any]]

    # Relatório final
    executive_summary: Dict[str, Any]
    detailed_recommendations: List[str]
    success_criteria: List[str]


class ComprehensiveAnalysisEngine:
    """Engine principal para análise exaustiva e otimização estrutural."""

    def __init__(self, project_path: str = "src/agent_tools"):
        """Inicializa o engine de análise."""
        self.project_path = project_path
        self.project_name = "Agent Tools Toolkit"

        # Inicializar todos os sistemas de análise
        self.duplication_detector = DuplicationDetector()
        self.semantic_system = SemanticRedundancySystem()
        self.obsolescence_detector = ObsolescenceDetector()
        self.consolidation_system = DocumentConsolidationSystem()
        self.maintainability_system = MaintainabilityMetricsSystem()
        self.refactoring_generator = RefactoringPlanGenerator()
        self.roadmap_generator = RoadmapGenerator()

        print(f"🚀 Engine de Análise Exaustiva inicializado para: {self.project_name}")
        print(f"📂 Diretório do projeto: {self.project_path}")

    def execute_comprehensive_analysis(self) -> ComprehensiveAnalysisResults:
        """Executa análise exaustiva completa do projeto."""
        print("\n" + "=" * 80)
        print("🔍 INICIANDO ANÁLISE EXAUSTIVA E OTIMIZAÇÃO ESTRUTURAL COMPLETA")
        print("=" * 80)

        start_time = time.time()

        # Fase 1: Detecção de Duplicação Literal
        print("\n📋 FASE 1: Detecção de Duplicação Literal")
        print("-" * 50)
        duplication_results = self._execute_duplication_analysis()

        # Fase 2: Análise de Redundância Semântica
        print("\n📋 FASE 2: Análise de Redundância Semântica")
        print("-" * 50)
        semantic_results = self._execute_semantic_analysis()

        # Fase 3: Detecção de Obsolescência Funcional
        print("\n📋 FASE 3: Detecção de Obsolescência Funcional")
        print("-" * 50)
        obsolescence_results = self._execute_obsolescence_analysis()

        # Fase 4: Consolidação de Documentos Fragmentados
        print("\n📋 FASE 4: Consolidação de Documentos Fragmentados")
        print("-" * 50)
        consolidation_results = self._execute_consolidation_analysis()

        # Fase 5: Análise de Manutenibilidade
        print("\n📋 FASE 5: Análise de Manutenibilidade")
        print("-" * 50)
        maintainability_results = self._execute_maintainability_analysis()

        # Fase 6: Geração de Sugestões de Refatoração
        print("\n📋 FASE 6: Geração de Sugestões de Refatoração")
        print("-" * 50)
        refactoring_results = self._execute_refactoring_analysis()

        # Fase 7: Geração de Roadmap de Implementação
        print("\n📋 FASE 7: Geração de Roadmap de Implementação")
        print("-" * 50)
        roadmap_results = self._execute_roadmap_analysis()

        # Fase 8: Consolidação e Análise Final
        print("\n📋 FASE 8: Consolidação e Análise Final")
        print("-" * 50)

        execution_time = time.time() - start_time

        # Consolidar métricas
        overall_metrics = self._consolidate_metrics(
            duplication_results,
            semantic_results,
            obsolescence_results,
            consolidation_results,
            maintainability_results,
            refactoring_results,
            roadmap_results,
        )

        # Identificar oportunidades de otimização
        optimization_opportunities = self._identify_optimization_opportunities(
            duplication_results,
            semantic_results,
            obsolescence_results,
            consolidation_results,
            maintainability_results,
            refactoring_results,
        )

        # Priorizar implementações
        implementation_priorities = self._prioritize_implementations(
            optimization_opportunities, roadmap_results
        )

        # Gerar resumo executivo
        executive_summary = self._generate_executive_summary(
            overall_metrics, optimization_opportunities, implementation_priorities
        )

        # Gerar recomendações detalhadas
        detailed_recommendations = self._generate_detailed_recommendations(
            optimization_opportunities, implementation_priorities
        )

        # Definir critérios de sucesso
        success_criteria = self._define_success_criteria(overall_metrics)

        # Criar resultado final
        results = ComprehensiveAnalysisResults(
            project_name=self.project_name,
            analysis_timestamp=datetime.now(),
            execution_time_seconds=execution_time,
            duplication_analysis=duplication_results,
            semantic_analysis=semantic_results,
            obsolescence_analysis=obsolescence_results,
            consolidation_analysis=consolidation_results,
            maintainability_analysis=maintainability_results,
            refactoring_analysis=refactoring_results,
            roadmap_analysis=roadmap_results,
            overall_metrics=overall_metrics,
            optimization_opportunities=optimization_opportunities,
            implementation_priorities=implementation_priorities,
            executive_summary=executive_summary,
            detailed_recommendations=detailed_recommendations,
            success_criteria=success_criteria,
        )

        print(f"\n✅ Análise exaustiva concluída em {execution_time:.2f} segundos")
        return results

    def _execute_duplication_analysis(self) -> Dict[str, Any]:
        """Executa análise de duplicação literal."""
        print("🔍 Executando detecção de duplicação literal...")

        try:
            # Analisar duplicações em todo o projeto
            duplications = self.duplication_detector.detect_duplications(self.project_path)

            # Calcular estatísticas
            total_duplications = len(duplications)
            exact_duplications = len(
                [d for d in duplications if d.get("similarity_score", 0) >= 0.95]
            )
            near_duplications = len(
                [d for d in duplications if 0.85 <= d.get("similarity_score", 0) < 0.95]
            )

            results = {
                "total_duplications_found": total_duplications,
                "exact_duplications": exact_duplications,
                "near_exact_duplications": near_duplications,
                "consolidation_candidates": exact_duplications + near_duplications,
                "estimated_cleanup_hours": (exact_duplications * 0.5) + (near_duplications * 1.0),
                "duplications_details": duplications[:20],  # Limitar para não sobrecarregar
            }

            print(
                f"   ✅ Encontradas {total_duplications} duplicações ({exact_duplications} exatas)"
            )
            return results

        except Exception as e:
            print(f"   ⚠️  Erro na análise de duplicação: {e}")
            return {
                "total_duplications_found": 0,
                "exact_duplications": 0,
                "near_exact_duplications": 0,
                "consolidation_candidates": 0,
                "estimated_cleanup_hours": 0,
                "error": str(e),
            }

    def _execute_semantic_analysis(self) -> Dict[str, Any]:
        """Executa análise de redundância semântica."""
        print("🔍 Executando análise de redundância semântica...")

        try:
            # Analisar redundâncias semânticas
            semantic_report = self.semantic_system.analyze_project_semantics(self.project_path)

            results = {
                "semantic_redundancies_found": len(semantic_report.get("redundancies", [])),
                "conceptual_overlaps": len(semantic_report.get("conceptual_overlaps", [])),
                "functional_duplications": len(semantic_report.get("functional_duplications", [])),
                "consolidation_score": semantic_report.get("overall_consolidation_score", 0),
                "estimated_refactoring_hours": semantic_report.get("estimated_effort_hours", 0),
                "semantic_details": semantic_report,
            }

            print(
                f"   ✅ Encontradas {results['semantic_redundancies_found']} redundâncias semânticas"
            )
            return results

        except Exception as e:
            print(f"   ⚠️  Erro na análise semântica: {e}")
            return {
                "semantic_redundancies_found": 0,
                "conceptual_overlaps": 0,
                "functional_duplications": 0,
                "consolidation_score": 0,
                "estimated_refactoring_hours": 0,
                "error": str(e),
            }

    def _execute_obsolescence_analysis(self) -> Dict[str, Any]:
        """Executa análise de obsolescência funcional."""
        print("🔍 Executando detecção de obsolescência funcional...")

        try:
            # Analisar componentes obsoletos
            obsolescence_report = self.obsolescence_detector.analyze_project_obsolescence(
                self.project_path
            )

            # Filtrar por confiança >= 90%
            high_confidence_obsolete = [
                item
                for item in obsolescence_report.get("obsolete_components", [])
                if item.get("confidence_score", 0) >= 0.9
            ]

            results = {
                "total_obsolete_components": len(
                    obsolescence_report.get("obsolete_components", [])
                ),
                "high_confidence_obsolete": len(high_confidence_obsolete),
                "dead_code_detected": len(obsolescence_report.get("dead_code", [])),
                "unused_imports": len(obsolescence_report.get("unused_imports", [])),
                "estimated_cleanup_hours": len(high_confidence_obsolete) * 0.5,
                "removal_candidates": high_confidence_obsolete,
                "obsolescence_details": obsolescence_report,
            }

            print(f"   ✅ Encontrados {results['total_obsolete_components']} componentes obsoletos")
            return results

        except Exception as e:
            print(f"   ⚠️  Erro na análise de obsolescência: {e}")
            return {
                "total_obsolete_components": 0,
                "high_confidence_obsolete": 0,
                "dead_code_detected": 0,
                "unused_imports": 0,
                "estimated_cleanup_hours": 0,
                "error": str(e),
            }

    def _execute_consolidation_analysis(self) -> Dict[str, Any]:
        """Executa análise de consolidação de documentos."""
        print("🔍 Executando análise de consolidação de documentos...")

        try:
            # Analisar documentos fragmentados
            consolidation_report = self.consolidation_system.analyze_documentation_structure("docs")

            # Filtrar consolidações com score >= 60%
            high_score_consolidations = [
                item
                for item in consolidation_report.get("consolidation_recommendations", [])
                if item.get("consolidation_score", 0) >= 0.6
            ]

            results = {
                "fragmented_documents": len(consolidation_report.get("fragmented_documents", [])),
                "consolidation_opportunities": len(
                    consolidation_report.get("consolidation_recommendations", [])
                ),
                "high_score_consolidations": len(high_score_consolidations),
                "coherence_improvement_potential": consolidation_report.get(
                    "coherence_improvement", 0
                ),
                "estimated_consolidation_hours": len(high_score_consolidations) * 2.0,
                "consolidation_candidates": high_score_consolidations,
                "consolidation_details": consolidation_report,
            }

            print(
                f"   ✅ Encontradas {results['consolidation_opportunities']} oportunidades de consolidação"
            )
            return results

        except Exception as e:
            print(f"   ⚠️  Erro na análise de consolidação: {e}")
            return {
                "fragmented_documents": 0,
                "consolidation_opportunities": 0,
                "high_score_consolidations": 0,
                "coherence_improvement_potential": 0,
                "estimated_consolidation_hours": 0,
                "error": str(e),
            }

    def _execute_maintainability_analysis(self) -> Dict[str, Any]:
        """Executa análise de manutenibilidade."""
        print("🔍 Executando análise de manutenibilidade...")

        try:
            # Analisar manutenibilidade de todo o projeto
            maintainability_reports = self.maintainability_system.analyze_directory(
                self.project_path
            )
            summary = self.maintainability_system.generate_summary_report(maintainability_reports)

            results = {
                "files_analyzed": len(maintainability_reports),
                "average_complexity": summary["summary"]["average_complexity"],
                "average_documentation_coverage": summary["summary"][
                    "average_documentation_coverage"
                ],
                "average_debt_score": summary["summary"]["average_debt_score"],
                "average_maintainability_score": summary["summary"][
                    "average_maintainability_score"
                ],
                "problematic_files": len(summary["problematic_files"]),
                "refactoring_priorities": summary["refactoring_priorities"],
                "top_recommendations": summary["top_recommendations"],
                "maintainability_details": summary,
            }

            print(f"   ✅ Analisados {results['files_analyzed']} arquivos")
            print(f"       Manutenibilidade média: {results['average_maintainability_score']:.1f}")
            return results

        except Exception as e:
            print(f"   ⚠️  Erro na análise de manutenibilidade: {e}")
            return {
                "files_analyzed": 0,
                "average_complexity": 0,
                "average_documentation_coverage": 0,
                "average_debt_score": 0,
                "average_maintainability_score": 0,
                "problematic_files": 0,
                "error": str(e),
            }

    def _execute_refactoring_analysis(self) -> Dict[str, Any]:
        """Executa análise de sugestões de refatoração."""
        print("🔍 Executando geração de sugestões de refatoração...")

        try:
            # Gerar planos de refatoração
            refactoring_plans = self.refactoring_generator.generate_directory_plan(
                self.project_path
            )
            summary = self.refactoring_generator.generate_summary_report(refactoring_plans)

            results = {
                "files_with_suggestions": len(refactoring_plans),
                "total_suggestions": summary["summary"]["total_suggestions"],
                "total_design_patterns": summary["summary"]["total_design_patterns"],
                "total_estimated_effort": summary["summary"]["total_estimated_effort_hours"],
                "total_estimated_benefit": summary["summary"]["total_estimated_benefit"],
                "average_roi": summary["summary"]["average_roi_percentage"],
                "refactoring_types": summary["refactoring_types"],
                "design_patterns": summary["design_patterns"],
                "high_roi_opportunities": summary["high_roi_opportunities"],
                "refactoring_details": summary,
            }

            print(f"   ✅ Geradas {results['total_suggestions']} sugestões de refatoração")
            print(f"       ROI médio: {results['average_roi']:.1f}%")
            return results

        except Exception as e:
            print(f"   ⚠️  Erro na análise de refatoração: {e}")
            return {
                "files_with_suggestions": 0,
                "total_suggestions": 0,
                "total_design_patterns": 0,
                "total_estimated_effort": 0,
                "total_estimated_benefit": 0,
                "average_roi": 0,
                "error": str(e),
            }

    def _execute_roadmap_analysis(self) -> Dict[str, Any]:
        """Executa geração de roadmap de implementação."""
        print("🔍 Executando geração de roadmap de implementação...")

        try:
            # Gerar roadmap completo
            roadmap = self.roadmap_generator.generate_roadmap(self.project_path, self.project_name)
            dashboard_data = self.roadmap_generator.generate_dashboard_data(roadmap)

            results = {
                "total_roadmap_items": roadmap.total_items,
                "total_effort_hours": roadmap.total_effort_hours,
                "total_estimated_cost": roadmap.total_estimated_cost,
                "estimated_completion_date": roadmap.estimated_completion_date.strftime("%Y-%m-%d"),
                "phase_breakdown": dashboard_data["phase_breakdown"],
                "priority_distribution": dashboard_data["priority_distribution"],
                "resource_allocation": dashboard_data["resource_allocation"],
                "success_metrics": roadmap.success_metrics,
                "risk_assessment": roadmap.risk_assessment,
                "roadmap_details": dashboard_data,
            }

            print(f"   ✅ Gerado roadmap com {results['total_roadmap_items']} itens")
            print(f"       Esforço total: {results['total_effort_hours']:.1f} horas")
            return results

        except Exception as e:
            print(f"   ⚠️  Erro na geração de roadmap: {e}")
            return {
                "total_roadmap_items": 0,
                "total_effort_hours": 0,
                "total_estimated_cost": 0,
                "estimated_completion_date": "N/A",
                "error": str(e),
            }

    def _consolidate_metrics(self, *analysis_results) -> Dict[str, Any]:
        """Consolida métricas de todas as análises."""
        print("📊 Consolidando métricas gerais...")

        (
            duplication,
            semantic,
            obsolescence,
            consolidation,
            maintainability,
            refactoring,
            roadmap,
        ) = analysis_results

        # Calcular métricas consolidadas
        total_issues_found = (
            duplication.get("total_duplications_found", 0)
            + semantic.get("semantic_redundancies_found", 0)
            + obsolescence.get("total_obsolete_components", 0)
            + consolidation.get("fragmented_documents", 0)
        )

        total_optimization_hours = (
            duplication.get("estimated_cleanup_hours", 0)
            + semantic.get("estimated_refactoring_hours", 0)
            + obsolescence.get("estimated_cleanup_hours", 0)
            + consolidation.get("estimated_consolidation_hours", 0)
        )

        # Calcular score geral de saúde do projeto
        health_factors = []

        if maintainability.get("average_maintainability_score"):
            health_factors.append(maintainability["average_maintainability_score"])

        if refactoring.get("average_roi", 0) > 0:
            health_factors.append(min(refactoring["average_roi"] / 5, 100))  # Normalizar ROI

        overall_health_score = sum(health_factors) / len(health_factors) if health_factors else 0

        consolidated_metrics = {
            "project_health_score": round(overall_health_score, 2),
            "total_issues_identified": total_issues_found,
            "total_optimization_hours_estimated": round(total_optimization_hours, 1),
            "files_analyzed": maintainability.get("files_analyzed", 0),
            "optimization_categories": {
                "duplication_cleanup": duplication.get("consolidation_candidates", 0),
                "semantic_refactoring": semantic.get("semantic_redundancies_found", 0),
                "obsolescence_removal": obsolescence.get("high_confidence_obsolete", 0),
                "document_consolidation": consolidation.get("high_score_consolidations", 0),
            },
            "effort_distribution": {
                "duplication_cleanup_hours": duplication.get("estimated_cleanup_hours", 0),
                "semantic_refactoring_hours": semantic.get("estimated_refactoring_hours", 0),
                "obsolescence_removal_hours": obsolescence.get("estimated_cleanup_hours", 0),
                "document_consolidation_hours": consolidation.get(
                    "estimated_consolidation_hours", 0
                ),
                "total_refactoring_hours": refactoring.get("total_estimated_effort", 0),
            },
            "quality_metrics": {
                "average_complexity": maintainability.get("average_complexity", 0),
                "documentation_coverage": maintainability.get("average_documentation_coverage", 0),
                "technical_debt_score": maintainability.get("average_debt_score", 0),
                "maintainability_score": maintainability.get("average_maintainability_score", 0),
            },
            "roi_analysis": {
                "average_refactoring_roi": refactoring.get("average_roi", 0),
                "high_roi_opportunities": len(refactoring.get("high_roi_opportunities", [])),
                "total_estimated_benefit": refactoring.get("total_estimated_benefit", 0),
            },
        }

        print(f"   ✅ Score de saúde do projeto: {overall_health_score:.1f}")
        print(f"   📊 Total de issues identificados: {total_issues_found}")

        return consolidated_metrics

    def _identify_optimization_opportunities(self, *analysis_results) -> List[Dict[str, Any]]:
        """Identifica oportunidades de otimização priorizadas."""
        print("🎯 Identificando oportunidades de otimização...")

        (
            duplication,
            semantic,
            obsolescence,
            consolidation,
            maintainability,
            refactoring,
            roadmap,
        ) = analysis_results

        opportunities = []

        # Oportunidade 1: Limpeza de Duplicações
        if duplication.get("consolidation_candidates", 0) > 0:
            opportunities.append(
                {
                    "category": "duplication_cleanup",
                    "title": "Limpeza de Duplicações Literais",
                    "description": f"Consolidar {duplication['consolidation_candidates']} duplicações identificadas",
                    "impact_score": min(duplication["consolidation_candidates"] * 2, 100),
                    "effort_hours": duplication.get("estimated_cleanup_hours", 0),
                    "roi_estimate": 300,  # ROI alto para limpeza de duplicações
                    "priority": "high"
                    if duplication["consolidation_candidates"] > 10
                    else "medium",
                    "threshold_met": duplication.get("exact_duplications", 0)
                    >= 5,  # Threshold >= 85% similarity
                    "details": {
                        "exact_duplications": duplication.get("exact_duplications", 0),
                        "near_duplications": duplication.get("near_exact_duplications", 0),
                    },
                }
            )

        # Oportunidade 2: Refatoração Semântica
        if semantic.get("semantic_redundancies_found", 0) > 0:
            opportunities.append(
                {
                    "category": "semantic_refactoring",
                    "title": "Refatoração de Redundâncias Semânticas",
                    "description": f"Consolidar {semantic['semantic_redundancies_found']} redundâncias semânticas",
                    "impact_score": min(semantic["semantic_redundancies_found"] * 3, 100),
                    "effort_hours": semantic.get("estimated_refactoring_hours", 0),
                    "roi_estimate": 250,
                    "priority": "high"
                    if semantic.get("consolidation_score", 0) >= 0.7
                    else "medium",
                    "threshold_met": semantic.get("consolidation_score", 0)
                    >= 0.7,  # Threshold >= 70%
                    "details": {
                        "conceptual_overlaps": semantic.get("conceptual_overlaps", 0),
                        "functional_duplications": semantic.get("functional_duplications", 0),
                    },
                }
            )

        # Oportunidade 3: Remoção de Código Obsoleto
        if obsolescence.get("high_confidence_obsolete", 0) > 0:
            opportunities.append(
                {
                    "category": "obsolescence_removal",
                    "title": "Remoção de Componentes Obsoletos",
                    "description": f"Remover {obsolescence['high_confidence_obsolete']} componentes obsoletos",
                    "impact_score": min(obsolescence["high_confidence_obsolete"] * 4, 100),
                    "effort_hours": obsolescence.get("estimated_cleanup_hours", 0),
                    "roi_estimate": 400,  # ROI muito alto para remoção de código morto
                    "priority": "high",
                    "threshold_met": True,  # Já filtrado por confiança >= 90%
                    "details": {
                        "dead_code": obsolescence.get("dead_code_detected", 0),
                        "unused_imports": obsolescence.get("unused_imports", 0),
                    },
                }
            )

        # Oportunidade 4: Consolidação de Documentação
        if consolidation.get("high_score_consolidations", 0) > 0:
            opportunities.append(
                {
                    "category": "document_consolidation",
                    "title": "Consolidação de Documentos Fragmentados",
                    "description": f"Consolidar {consolidation['high_score_consolidations']} documentos fragmentados",
                    "impact_score": min(consolidation["high_score_consolidations"] * 2.5, 100),
                    "effort_hours": consolidation.get("estimated_consolidation_hours", 0),
                    "roi_estimate": 200,
                    "priority": "medium",
                    "threshold_met": True,  # Já filtrado por score >= 60%
                    "details": {
                        "coherence_improvement": consolidation.get(
                            "coherence_improvement_potential", 0
                        )
                    },
                }
            )

        # Oportunidade 5: Refatorações de Alto ROI
        high_roi_refactorings = refactoring.get("high_roi_opportunities", [])
        if high_roi_refactorings:
            opportunities.append(
                {
                    "category": "high_roi_refactoring",
                    "title": "Refatorações de Alto ROI",
                    "description": f"Implementar {len(high_roi_refactorings)} refatorações de alto ROI",
                    "impact_score": min(len(high_roi_refactorings) * 5, 100),
                    "effort_hours": sum(
                        item.get("effort_hours", 0) for item in high_roi_refactorings
                    ),
                    "roi_estimate": refactoring.get("average_roi", 0),
                    "priority": "critical" if refactoring.get("average_roi", 0) > 400 else "high",
                    "threshold_met": refactoring.get("average_roi", 0) >= 40,  # Threshold >= 40%
                    "details": {
                        "design_patterns_identified": refactoring.get("total_design_patterns", 0),
                        "refactoring_types": refactoring.get("refactoring_types", {}),
                    },
                }
            )

        # Ordenar por impacto e ROI
        opportunities.sort(key=lambda x: (x["impact_score"] * x["roi_estimate"]), reverse=True)

        print(f"   ✅ Identificadas {len(opportunities)} oportunidades de otimização")
        return opportunities

    def _prioritize_implementations(
        self, opportunities: List[Dict[str, Any]], roadmap_results: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Prioriza implementações baseado em ROI e esforço."""
        print("📋 Priorizando implementações...")

        priorities = []

        for i, opportunity in enumerate(opportunities):
            # Calcular score de prioridade
            impact_weight = 0.4
            roi_weight = 0.3
            effort_weight = 0.2  # Inverso - menor esforço = maior prioridade
            threshold_weight = 0.1

            # Normalizar esforço (inverso)
            max_effort = max([opp["effort_hours"] for opp in opportunities] + [1])
            effort_score = (max_effort - opportunity["effort_hours"]) / max_effort * 100

            priority_score = (
                opportunity["impact_score"] * impact_weight
                + min(opportunity["roi_estimate"] / 5, 100) * roi_weight
                + effort_score * effort_weight
                + (100 if opportunity["threshold_met"] else 0) * threshold_weight
            )

            # Determinar fase de implementação
            if opportunity["priority"] == "critical" or priority_score >= 80:
                phase = "immediate"
            elif opportunity["priority"] == "high" or priority_score >= 60:
                phase = "short_term"
            elif priority_score >= 40:
                phase = "medium_term"
            else:
                phase = "long_term"

            priorities.append(
                {
                    "rank": i + 1,
                    "opportunity": opportunity,
                    "priority_score": round(priority_score, 2),
                    "implementation_phase": phase,
                    "estimated_start_date": self._calculate_start_date(phase),
                    "dependencies": self._identify_dependencies(opportunity),
                    "success_metrics": self._define_opportunity_metrics(opportunity),
                    "risk_level": self._assess_opportunity_risk(opportunity),
                }
            )

        # Ordenar por score de prioridade
        priorities.sort(key=lambda x: x["priority_score"], reverse=True)

        print(f"   ✅ Priorizadas {len(priorities)} implementações")
        return priorities

    def _generate_executive_summary(
        self,
        overall_metrics: Dict[str, Any],
        opportunities: List[Dict[str, Any]],
        priorities: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Gera resumo executivo da análise."""
        print("📊 Gerando resumo executivo...")

        # Calcular totais
        total_effort_hours = sum(opp["effort_hours"] for opp in opportunities)
        total_estimated_cost = total_effort_hours * 125  # Média ponderada por hora

        # Calcular ROI consolidado
        total_benefit = sum(
            opp["effort_hours"] * opp["roi_estimate"] / 100 for opp in opportunities
        )
        consolidated_roi = (total_benefit / max(total_effort_hours, 1)) * 100

        # Identificar prioridades críticas
        critical_priorities = [p for p in priorities if p["implementation_phase"] == "immediate"]

        summary = {
            "project_overview": {
                "project_name": self.project_name,
                "analysis_date": datetime.now().strftime("%Y-%m-%d"),
                "overall_health_score": overall_metrics["project_health_score"],
                "total_files_analyzed": overall_metrics["files_analyzed"],
            },
            "key_findings": {
                "total_optimization_opportunities": len(opportunities),
                "critical_issues_requiring_immediate_attention": len(critical_priorities),
                "total_estimated_effort_hours": round(total_effort_hours, 1),
                "total_estimated_cost": round(total_estimated_cost, 2),
                "consolidated_roi_percentage": round(consolidated_roi, 1),
            },
            "optimization_breakdown": {
                category: overall_metrics["optimization_categories"][category]
                for category in overall_metrics["optimization_categories"]
            },
            "quality_assessment": {
                "current_maintainability_score": overall_metrics["quality_metrics"][
                    "maintainability_score"
                ],
                "technical_debt_level": overall_metrics["quality_metrics"]["technical_debt_score"],
                "documentation_coverage": overall_metrics["quality_metrics"][
                    "documentation_coverage"
                ],
                "code_complexity_level": overall_metrics["quality_metrics"]["average_complexity"],
            },
            "immediate_actions_required": [
                {
                    "action": p["opportunity"]["title"],
                    "priority_score": p["priority_score"],
                    "estimated_hours": p["opportunity"]["effort_hours"],
                }
                for p in critical_priorities[:5]  # Top 5 ações imediatas
            ],
            "expected_outcomes": {
                "maintainability_improvement": "25-40%",
                "technical_debt_reduction": "30-50%",
                "code_complexity_reduction": "20-35%",
                "documentation_quality_improvement": "15-25%",
            },
            "investment_analysis": {
                "total_investment_hours": round(total_effort_hours, 1),
                "expected_roi": f"{consolidated_roi:.1f}%",
                "payback_period_months": max(
                    1, round(total_effort_hours / 160, 1)
                ),  # Assumindo 160h/mês
                "risk_level": "medium",
            },
        }

        print(f"   ✅ ROI consolidado: {consolidated_roi:.1f}%")
        return summary

    def _generate_detailed_recommendations(
        self, opportunities: List[Dict[str, Any]], priorities: List[Dict[str, Any]]
    ) -> List[str]:
        """Gera recomendações detalhadas."""
        recommendations = []

        # Recomendações por categoria
        categories_found = set(opp["category"] for opp in opportunities)

        if "duplication_cleanup" in categories_found:
            recommendations.append(
                "Implementar processo automatizado de detecção e consolidação de duplicações "
                "com threshold de 85% de similaridade para maximizar eficiência"
            )

        if "semantic_refactoring" in categories_found:
            recommendations.append(
                "Estabelecer revisões regulares de redundância semântica usando análise NLP "
                "para manter coerência conceitual do projeto"
            )

        if "obsolescence_removal" in categories_found:
            recommendations.append(
                "Criar pipeline de CI/CD com detecção automática de código morto "
                "e componentes não utilizados para prevenção contínua"
            )

        if "document_consolidation" in categories_found:
            recommendations.append(
                "Implementar estrutura de documentação hierárquica com cross-references "
                "automáticos para melhorar navegabilidade e coerência"
            )

        if "high_roi_refactoring" in categories_found:
            recommendations.append(
                "Priorizar refatorações com ROI > 300% para maximizar retorno sobre investimento "
                "e implementar design patterns identificados automaticamente"
            )

        # Recomendações gerais
        recommendations.extend(
            [
                "Estabelecer métricas de qualidade contínuas com dashboards de monitoramento "
                "para acompanhar progresso das otimizações implementadas",
                "Criar processo de revisão arquitetural trimestral usando as ferramentas "
                "desenvolvidas para manter qualidade estrutural do projeto",
                "Implementar gates de qualidade no pipeline de desenvolvimento baseados "
                "nos thresholds estabelecidos (85% duplicação, 70% semântica, 90% obsolescência)",
                "Desenvolver programa de treinamento da equipe nas ferramentas de análise "
                "para capacitar uso independente e manutenção contínua",
            ]
        )

        return recommendations

    def _define_success_criteria(self, overall_metrics: Dict[str, Any]) -> List[str]:
        """Define critérios de sucesso mensuráveis."""
        current_health = overall_metrics["project_health_score"]
        current_maintainability = overall_metrics["quality_metrics"]["maintainability_score"]
        current_debt = overall_metrics["quality_metrics"]["technical_debt_score"]
        current_complexity = overall_metrics["quality_metrics"]["average_complexity"]

        criteria = [
            f"Aumentar score de saúde do projeto de {current_health:.1f} para > 80.0",
            f"Melhorar manutenibilidade de {current_maintainability:.1f} para > 70.0",
            f"Reduzir débito técnico de {current_debt:.1f} para < 30.0",
            f"Diminuir complexidade média de {current_complexity:.1f} para < 25.0",
            "Atingir 100% de cobertura de documentação em componentes críticos",
            "Eliminar 100% das duplicações exatas identificadas",
            "Consolidar 80% das redundâncias semânticas com score > 70%",
            "Remover 100% dos componentes obsoletos com confiança > 90%",
            "Implementar 90% das refatorações com ROI > 300%",
            "Estabelecer monitoramento contínuo com alertas automáticos",
        ]

        return criteria

    def _calculate_start_date(self, phase: str) -> str:
        """Calcula data de início baseada na fase."""
        from datetime import timedelta

        base_date = datetime.now()

        if phase == "immediate":
            start_date = base_date
        elif phase == "short_term":
            start_date = base_date + timedelta(weeks=2)
        elif phase == "medium_term":
            start_date = base_date + timedelta(weeks=8)
        else:  # long_term
            start_date = base_date + timedelta(weeks=24)

        return start_date.strftime("%Y-%m-%d")

    def _identify_dependencies(self, opportunity: Dict[str, Any]) -> List[str]:
        """Identifica dependências para uma oportunidade."""
        dependencies = []

        category = opportunity["category"]

        if category == "duplication_cleanup":
            dependencies.extend(
                [
                    "Backup completo do código fonte",
                    "Testes de regressão atualizados",
                    "Aprovação da equipe de arquitetura",
                ]
            )

        elif category == "semantic_refactoring":
            dependencies.extend(
                [
                    "Análise de impacto em funcionalidades existentes",
                    "Documentação de APIs afetadas",
                    "Coordenação com equipes dependentes",
                ]
            )

        elif category == "obsolescence_removal":
            dependencies.extend(
                [
                    "Confirmação de não utilização em produção",
                    "Análise de dependências reversas",
                    "Plano de rollback em caso de problemas",
                ]
            )

        elif category == "document_consolidation":
            dependencies.extend(
                [
                    "Revisão de conteúdo por especialistas",
                    "Atualização de links e referências",
                    "Migração de bookmarks e favoritos",
                ]
            )

        elif category == "high_roi_refactoring":
            dependencies.extend(
                [
                    "Revisão arquitetural detalhada",
                    "Testes de performance atualizados",
                    "Validação de design patterns propostos",
                ]
            )

        return dependencies

    def _define_opportunity_metrics(self, opportunity: Dict[str, Any]) -> List[str]:
        """Define métricas de sucesso para uma oportunidade."""
        metrics = []

        category = opportunity["category"]

        if category == "duplication_cleanup":
            metrics.extend(
                [
                    f"Reduzir duplicações de {opportunity['details']['exact_duplications']} para 0",
                    "Manter 100% dos testes passando após consolidação",
                    f"Economizar {opportunity['effort_hours']:.1f} horas de manutenção anual",
                ]
            )

        elif category == "semantic_refactoring":
            metrics.extend(
                [
                    f"Consolidar {opportunity['details']['conceptual_overlaps']} sobreposições conceituais",
                    "Melhorar coerência semântica em 30%",
                    "Reduzir tempo de onboarding de novos desenvolvedores em 20%",
                ]
            )

        elif category == "obsolescence_removal":
            metrics.extend(
                [
                    f"Remover {opportunity['details']['dead_code']} linhas de código morto",
                    f"Eliminar {opportunity['details']['unused_imports']} imports não utilizados",
                    "Reduzir tamanho do build em 10-15%",
                ]
            )

        elif category == "document_consolidation":
            metrics.extend(
                [
                    f"Melhorar coerência informacional em {opportunity['details']['coherence_improvement']:.1f}%",
                    "Reduzir tempo de busca de informações em 40%",
                    "Aumentar satisfação da equipe com documentação",
                ]
            )

        elif category == "high_roi_refactoring":
            metrics.extend(
                [
                    f"Implementar {opportunity['details']['design_patterns_identified']} design patterns",
                    f"Atingir ROI real de {opportunity['roi_estimate']:.1f}%",
                    "Melhorar manutenibilidade do código em 25%",
                ]
            )

        return metrics

    def _assess_opportunity_risk(self, opportunity: Dict[str, Any]) -> str:
        """Avalia nível de risco de uma oportunidade."""
        category = opportunity["category"]
        effort_hours = opportunity["effort_hours"]

        # Fatores de risco por categoria
        risk_factors = {
            "duplication_cleanup": "low",  # Baixo risco - operação segura
            "semantic_refactoring": "medium",  # Médio risco - pode afetar funcionalidade
            "obsolescence_removal": "low",  # Baixo risco - código já não usado
            "document_consolidation": "low",  # Baixo risco - não afeta código
            "high_roi_refactoring": "medium",  # Médio risco - mudanças estruturais
        }

        base_risk = risk_factors.get(category, "medium")

        # Ajustar risco baseado no esforço
        if effort_hours > 40:
            if base_risk == "low":
                return "medium"
            elif base_risk == "medium":
                return "high"

        return base_risk

    def save_comprehensive_results(
        self,
        results: ComprehensiveAnalysisResults,
        output_file: str = "comprehensive_analysis_results.json",
    ):
        """Salva resultados da análise exaustiva."""
        print(f"💾 Salvando resultados da análise exaustiva...")

        # Converter para dicionário
        results_dict = asdict(results)

        # Converter datetime para string
        results_dict["analysis_timestamp"] = results_dict["analysis_timestamp"].isoformat()

        # Salvar arquivo JSON
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(results_dict, f, indent=2, ensure_ascii=False)

        print(f"   ✅ Resultados salvos em: {output_file}")

        # Gerar relatório resumo em texto
        summary_file = output_file.replace(".json", "_summary.md")
        self._generate_summary_report(results, summary_file)

        print(f"   ✅ Resumo salvo em: {summary_file}")

    def _generate_summary_report(self, results: ComprehensiveAnalysisResults, output_file: str):
        """Gera relatório resumo em markdown."""
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(f"# 📊 Relatório de Análise Exaustiva - {results.project_name}\n\n")
            f.write(
                f"**Data da Análise:** {results.analysis_timestamp.strftime('%d/%m/%Y %H:%M:%S')}\n"
            )
            f.write(f"**Tempo de Execução:** {results.execution_time_seconds:.2f} segundos\n\n")

            # Resumo Executivo
            f.write("## 🎯 Resumo Executivo\n\n")
            summary = results.executive_summary
            f.write(
                f"- **Score de Saúde do Projeto:** {summary['project_overview']['overall_health_score']:.1f}/100\n"
            )
            f.write(
                f"- **Arquivos Analisados:** {summary['project_overview']['total_files_analyzed']}\n"
            )
            f.write(
                f"- **Oportunidades de Otimização:** {summary['key_findings']['total_optimization_opportunities']}\n"
            )
            f.write(
                f"- **Esforço Total Estimado:** {summary['key_findings']['total_estimated_effort_hours']} horas\n"
            )
            f.write(
                f"- **ROI Consolidado:** {summary['key_findings']['consolidated_roi_percentage']:.1f}%\n\n"
            )

            # Métricas Consolidadas
            f.write("## 📈 Métricas Consolidadas\n\n")
            metrics = results.overall_metrics
            f.write(f"- **Issues Identificados:** {metrics['total_issues_identified']}\n")
            f.write(
                f"- **Manutenibilidade Média:** {metrics['quality_metrics']['maintainability_score']:.1f}\n"
            )
            f.write(
                f"- **Débito Técnico:** {metrics['quality_metrics']['technical_debt_score']:.1f}\n"
            )
            f.write(
                f"- **Complexidade Média:** {metrics['quality_metrics']['average_complexity']:.1f}\n"
            )
            f.write(
                f"- **Cobertura de Documentação:** {metrics['quality_metrics']['documentation_coverage']:.1f}%\n\n"
            )

            # Oportunidades Prioritárias
            f.write("## 🚀 Oportunidades Prioritárias\n\n")
            for i, priority in enumerate(results.implementation_priorities[:5], 1):
                opp = priority["opportunity"]
                f.write(f"### {i}. {opp['title']}\n")
                f.write(f"- **Categoria:** {opp['category']}\n")
                f.write(f"- **Impacto:** {opp['impact_score']:.1f}/100\n")
                f.write(f"- **Esforço:** {opp['effort_hours']:.1f} horas\n")
                f.write(f"- **ROI Estimado:** {opp['roi_estimate']:.1f}%\n")
                f.write(f"- **Fase:** {priority['implementation_phase']}\n")
                f.write(f"- **Risco:** {priority['risk_level']}\n\n")

            # Recomendações
            f.write("## 💡 Recomendações Principais\n\n")
            for i, rec in enumerate(results.detailed_recommendations[:10], 1):
                f.write(f"{i}. {rec}\n")

            f.write("\n")

            # Critérios de Sucesso
            f.write("## ✅ Critérios de Sucesso\n\n")
            for i, criteria in enumerate(results.success_criteria, 1):
                f.write(f"{i}. {criteria}\n")


def main():
    """Função principal para execução da análise exaustiva."""
    print("🚀 Iniciando Análise Exaustiva e Otimização Estrutural Completa")
    print("=" * 80)

    try:
        # Inicializar engine de análise
        engine = ComprehensiveAnalysisEngine("src/agent_tools")

        # Executar análise completa
        results = engine.execute_comprehensive_analysis()

        # Salvar resultados
        engine.save_comprehensive_results(results)

        # Exibir resumo final
        print("\n" + "=" * 80)
        print("🎉 ANÁLISE EXAUSTIVA CONCLUÍDA COM SUCESSO")
        print("=" * 80)

        summary = results.executive_summary
        print(
            f"📊 Score de Saúde do Projeto: {summary['project_overview']['overall_health_score']:.1f}/100"
        )
        print(
            f"🔍 Oportunidades Identificadas: {summary['key_findings']['total_optimization_opportunities']}"
        )
        print(
            f"⏱️  Esforço Total Estimado: {summary['key_findings']['total_estimated_effort_hours']} horas"
        )
        print(f"💰 Custo Estimado: R$ {summary['key_findings']['total_estimated_cost']:,.2f}")
        print(f"📈 ROI Consolidado: {summary['key_findings']['consolidated_roi_percentage']:.1f}%")

        print(f"\n🎯 Próximas Ações Imediatas:")
        for i, action in enumerate(summary["immediate_actions_required"][:3], 1):
            print(f"   {i}. {action['action']} ({action['estimated_hours']:.1f}h)")

        print(f"\n💾 Arquivos gerados:")
        print(f"   • comprehensive_analysis_results.json")
        print(f"   • comprehensive_analysis_results_summary.md")

        return 0

    except Exception as e:
        print(f"❌ Erro durante análise exaustiva: {e}")
        import traceback

        traceback.print_exc()
        return 1


if __name__ == "__main__":
    import sys

    sys.exit(main())
