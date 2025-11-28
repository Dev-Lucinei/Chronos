"""Gerador de relatório final de otimização estrutural."""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List
from dataclasses import dataclass, asdict


@dataclass
class OptimizationMetrics:
    """Métricas de otimização antes/depois."""

    before: float
    after: float
    improvement: float
    improvement_percentage: float


class OptimizationReporter:
    """Gerador de relatório final de otimização estrutural."""

    def __init__(self):
        self.report_template = {
            "metadata": {},
            "executive_summary": {},
            "detailed_metrics": {},
            "heuristics_applied": {},
            "optimization_results": {},
            "quality_monitoring": {},
            "recommendations": {},
        }

    def generate_final_report(
        self,
        before_analysis: Dict[str, Any],
        after_analysis: Dict[str, Any],
        optimizations_applied: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Gerar relatório final completo de otimização estrutural."""

        report = self.report_template.copy()

        # Metadados do relatório
        report["metadata"] = self._generate_metadata()

        # Resumo executivo
        report["executive_summary"] = self._generate_executive_summary(
            before_analysis, after_analysis, optimizations_applied
        )

        # Métricas detalhadas
        report["detailed_metrics"] = self._calculate_detailed_metrics(
            before_analysis, after_analysis
        )

        # Heurísticas aplicadas
        report["heuristics_applied"] = self._document_heuristics_applied(optimizations_applied)

        # Resultados de otimização
        report["optimization_results"] = self._analyze_optimization_results(
            before_analysis, after_analysis, optimizations_applied
        )

        # Sistema de monitoramento
        report["quality_monitoring"] = self._setup_quality_monitoring()

        # Recomendações futuras
        report["recommendations"] = self._generate_future_recommendations(after_analysis)

        return report

    def _generate_metadata(self) -> Dict[str, Any]:
        """Gerar metadados do relatório."""
        return {
            "report_version": "1.0",
            "generated_at": datetime.now().isoformat(),
            "generator": "Agent Tools Toolkit - Optimization Reporter",
            "report_type": "Structural Optimization Final Report",
            "format_version": "2024.1",
        }

    def _generate_executive_summary(
        self, before: Dict[str, Any], after: Dict[str, Any], optimizations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Gerar resumo executivo."""

        # Calcular métricas principais
        total_optimizations = len(optimizations)

        # Extrair métricas de duplicação
        before_duplicates = self._extract_duplication_count(before)
        after_duplicates = self._extract_duplication_count(after)
        duplication_reduction = before_duplicates - after_duplicates

        # Extrair métricas de obsolescência
        before_obsolete = self._extract_obsolescence_count(before)
        after_obsolete = self._extract_obsolescence_count(after)
        obsolescence_reduction = before_obsolete - after_obsolete

        # Extrair métricas de manutenibilidade
        before_maintainability = self._extract_maintainability_score(before)
        after_maintainability = self._extract_maintainability_score(after)
        maintainability_improvement = after_maintainability - before_maintainability

        return {
            "optimization_overview": {
                "total_optimizations_applied": total_optimizations,
                "optimization_categories": self._categorize_optimizations(optimizations),
                "overall_success_rate": self._calculate_success_rate(optimizations),
            },
            "key_improvements": {
                "duplication_reduction": {
                    "before": before_duplicates,
                    "after": after_duplicates,
                    "reduction": duplication_reduction,
                    "percentage": (duplication_reduction / before_duplicates * 100)
                    if before_duplicates > 0
                    else 0,
                },
                "obsolescence_reduction": {
                    "before": before_obsolete,
                    "after": after_obsolete,
                    "reduction": obsolescence_reduction,
                    "percentage": (obsolescence_reduction / before_obsolete * 100)
                    if before_obsolete > 0
                    else 0,
                },
                "maintainability_improvement": {
                    "before": before_maintainability,
                    "after": after_maintainability,
                    "improvement": maintainability_improvement,
                    "percentage": (maintainability_improvement / before_maintainability * 100)
                    if before_maintainability > 0
                    else 0,
                },
            },
            "business_impact": {
                "estimated_maintenance_savings": self._calculate_maintenance_savings(
                    duplication_reduction, obsolescence_reduction, maintainability_improvement
                ),
                "code_quality_improvement": self._calculate_quality_improvement(before, after),
                "developer_productivity_impact": self._estimate_productivity_impact(
                    duplication_reduction, maintainability_improvement
                ),
            },
        }

    def _calculate_detailed_metrics(
        self, before: Dict[str, Any], after: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calcular métricas detalhadas antes/depois."""

        metrics = {}

        # Métricas de duplicação
        metrics["duplication_metrics"] = self._calculate_duplication_metrics(before, after)

        # Métricas semânticas
        metrics["semantic_metrics"] = self._calculate_semantic_metrics(before, after)

        # Métricas de obsolescência
        metrics["obsolescence_metrics"] = self._calculate_obsolescence_metrics(before, after)

        # Métricas de manutenibilidade
        metrics["maintainability_metrics"] = self._calculate_maintainability_metrics(before, after)

        # Métricas de estrutura
        metrics["structural_metrics"] = self._calculate_structural_metrics(before, after)

        return metrics

    def _calculate_duplication_metrics(
        self, before: Dict[str, Any], after: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calcular métricas de duplicação."""

        before_dup = before.get("duplication_analysis", {})
        after_dup = after.get("duplication_analysis", {})

        before_exact = len(before_dup.get("exact_duplicates", []))
        after_exact = len(after_dup.get("exact_duplicates", []))

        before_fuzzy = len(before_dup.get("fuzzy_duplicates", []))
        after_fuzzy = len(after_dup.get("fuzzy_duplicates", []))

        return {
            "exact_duplicates": OptimizationMetrics(
                before=before_exact,
                after=after_exact,
                improvement=before_exact - after_exact,
                improvement_percentage=((before_exact - after_exact) / before_exact * 100)
                if before_exact > 0
                else 0,
            ).__dict__,
            "fuzzy_duplicates": OptimizationMetrics(
                before=before_fuzzy,
                after=after_fuzzy,
                improvement=before_fuzzy - after_fuzzy,
                improvement_percentage=((before_fuzzy - after_fuzzy) / before_fuzzy * 100)
                if before_fuzzy > 0
                else 0,
            ).__dict__,
            "consolidation_opportunities": {
                "before": len(before_dup.get("consolidation_candidates", [])),
                "after": len(after_dup.get("consolidation_candidates", [])),
                "resolved": len(before_dup.get("consolidation_candidates", []))
                - len(after_dup.get("consolidation_candidates", [])),
            },
        }

    def _calculate_semantic_metrics(
        self, before: Dict[str, Any], after: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calcular métricas semânticas."""

        before_sem = before.get("semantic_analysis", {}).get("overall_report", {})
        after_sem = after.get("semantic_analysis", {}).get("overall_report", {})

        before_redundant = len(before_sem.get("redundant_groups", []))
        after_redundant = len(after_sem.get("redundant_groups", []))

        return {
            "redundant_groups": OptimizationMetrics(
                before=before_redundant,
                after=after_redundant,
                improvement=before_redundant - after_redundant,
                improvement_percentage=(
                    (before_redundant - after_redundant) / before_redundant * 100
                )
                if before_redundant > 0
                else 0,
            ).__dict__,
            "consolidation_potential": {
                "before": before_sem.get("consolidation_potential", 0),
                "after": after_sem.get("consolidation_potential", 0),
            },
        }

    def _calculate_obsolescence_metrics(
        self, before: Dict[str, Any], after: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calcular métricas de obsolescência."""

        before_obs = before.get("obsolescence_analysis", {})
        after_obs = after.get("obsolescence_analysis", {})

        before_removals = before_obs.get("high_confidence_removals", 0)
        after_removals = after_obs.get("high_confidence_removals", 0)

        return {
            "obsolete_components": OptimizationMetrics(
                before=before_removals,
                after=after_removals,
                improvement=before_removals - after_removals,
                improvement_percentage=((before_removals - after_removals) / before_removals * 100)
                if before_removals > 0
                else 0,
            ).__dict__,
            "dead_code_reduction": {
                "before": len(before_obs.get("dead_code_analysis", {}).get("unused_imports", [])),
                "after": len(after_obs.get("dead_code_analysis", {}).get("unused_imports", [])),
            },
        }

    def _calculate_maintainability_metrics(
        self, before: Dict[str, Any], after: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calcular métricas de manutenibilidade."""

        before_maint = before.get("maintainability_analysis", {}).get("maintainability_report", {})
        after_maint = after.get("maintainability_analysis", {}).get("maintainability_report", {})

        before_score = before_maint.get("overall_maintainability_score", 0)
        after_score = after_maint.get("overall_maintainability_score", 0)

        before_complexity = before_maint.get("average_complexity", 0)
        after_complexity = after_maint.get("average_complexity", 0)

        return {
            "maintainability_score": OptimizationMetrics(
                before=before_score,
                after=after_score,
                improvement=after_score - before_score,
                improvement_percentage=((after_score - before_score) / before_score * 100)
                if before_score > 0
                else 0,
            ).__dict__,
            "complexity_reduction": OptimizationMetrics(
                before=before_complexity,
                after=after_complexity,
                improvement=before_complexity - after_complexity,
                improvement_percentage=(
                    (before_complexity - after_complexity) / before_complexity * 100
                )
                if before_complexity > 0
                else 0,
            ).__dict__,
            "technical_debt": {
                "before": before_maint.get("technical_debt", {}).get("total_debt", 0),
                "after": after_maint.get("technical_debt", {}).get("total_debt", 0),
            },
        }

    def _calculate_structural_metrics(
        self, before: Dict[str, Any], after: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calcular métricas estruturais."""

        before_info = before.get("project_info", {})
        after_info = after.get("project_info", {})

        return {
            "file_count_reduction": {
                "before": before_info.get("analyzed_files", 0),
                "after": after_info.get("analyzed_files", 0),
                "reduction": before_info.get("analyzed_files", 0)
                - after_info.get("analyzed_files", 0),
            },
            "code_organization": {
                "before_structure": before_info.get("files_by_type", {}),
                "after_structure": after_info.get("files_by_type", {}),
            },
        }

    def _document_heuristics_applied(self, optimizations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Documentar heurísticas de detecção aplicadas."""

        heuristics = {
            "duplication_detection": {
                "exact_match_threshold": "100%",
                "fuzzy_match_threshold": "85%",
                "consolidation_threshold": "85%",
                "algorithms_used": [
                    "MD5 Hash",
                    "SHA256 Hash",
                    "Levenshtein Distance",
                    "Fuzzy Matching",
                ],
            },
            "semantic_analysis": {
                "similarity_threshold": "70%",
                "nlp_techniques": ["TF-IDF Vectorization", "Cosine Similarity", "Topic Modeling"],
                "concept_extraction": ["Named Entity Recognition", "Keyword Extraction"],
            },
            "obsolescence_detection": {
                "confidence_threshold": "90%",
                "temporal_analysis": [
                    "File Age Analysis",
                    "Modification Patterns",
                    "Usage Tracking",
                ],
                "dead_code_detection": ["AST Analysis", "Import Usage", "Reference Counting"],
            },
            "maintainability_analysis": {
                "complexity_metrics": [
                    "Cyclomatic Complexity",
                    "Halstead Volume",
                    "Maintainability Index",
                ],
                "code_smell_detection": [
                    "Long Methods",
                    "Large Classes",
                    "Magic Numbers",
                    "Deep Nesting",
                ],
                "quality_thresholds": {
                    "max_cyclomatic_complexity": 10,
                    "max_method_length": 50,
                    "max_class_size": 200,
                    "min_documentation_coverage": 60,
                },
            },
        }

        # Adicionar estatísticas de aplicação
        for category in heuristics:
            category_optimizations = [
                opt for opt in optimizations if opt.get("category") == category
            ]
            heuristics[category]["applications"] = {
                "total_applied": len(category_optimizations),
                "success_rate": self._calculate_category_success_rate(category_optimizations),
                "average_improvement": self._calculate_average_improvement(category_optimizations),
            }

        return heuristics

    def _analyze_optimization_results(
        self, before: Dict[str, Any], after: Dict[str, Any], optimizations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analisar resultados das otimizações."""

        return {
            "consolidations_performed": {
                "duplicate_consolidations": len(
                    [opt for opt in optimizations if opt.get("type") == "duplicate_consolidation"]
                ),
                "semantic_merges": len(
                    [opt for opt in optimizations if opt.get("type") == "semantic_merge"]
                ),
                "obsolete_removals": len(
                    [opt for opt in optimizations if opt.get("type") == "obsolete_removal"]
                ),
            },
            "quality_improvements": {
                "code_smells_fixed": len(
                    [opt for opt in optimizations if opt.get("type") == "code_smell_fix"]
                ),
                "refactorings_applied": len(
                    [opt for opt in optimizations if opt.get("type") == "refactoring"]
                ),
                "documentation_improvements": len(
                    [opt for opt in optimizations if opt.get("type") == "documentation"]
                ),
            },
            "impact_analysis": {
                "files_modified": len(set(opt.get("file", "") for opt in optimizations)),
                "lines_of_code_reduced": sum(opt.get("lines_reduced", 0) for opt in optimizations),
                "complexity_reduction": sum(
                    opt.get("complexity_reduction", 0) for opt in optimizations
                ),
            },
            "roi_analysis": {
                "estimated_maintenance_hours_saved": self._calculate_maintenance_hours_saved(
                    optimizations
                ),
                "development_efficiency_gain": self._calculate_efficiency_gain(before, after),
                "quality_score_improvement": self._calculate_quality_score_improvement(
                    before, after
                ),
            },
        }

    def _setup_quality_monitoring(self) -> Dict[str, Any]:
        """Configurar sistema de monitoramento contínuo."""

        return {
            "monitoring_dashboard": {
                "metrics_tracked": [
                    "Duplication Rate",
                    "Semantic Redundancy",
                    "Obsolescence Index",
                    "Maintainability Score",
                    "Technical Debt Level",
                ],
                "alert_thresholds": {
                    "duplication_rate": {"warning": 5, "critical": 10},
                    "obsolescence_index": {"warning": 15, "critical": 25},
                    "maintainability_score": {"warning": 70, "critical": 50},
                    "technical_debt": {"warning": 20, "critical": 40},
                },
                "monitoring_frequency": "weekly",
            },
            "automated_checks": {
                "pre_commit_hooks": [
                    "Duplication Detection",
                    "Code Smell Analysis",
                    "Documentation Coverage Check",
                ],
                "ci_cd_integration": [
                    "Quality Gate Enforcement",
                    "Regression Detection",
                    "Metric Trend Analysis",
                ],
            },
            "reporting_schedule": {
                "daily_metrics": ["Basic Quality Indicators"],
                "weekly_reports": ["Trend Analysis", "New Issues Detection"],
                "monthly_reviews": [
                    "Comprehensive Quality Assessment",
                    "Optimization Opportunities",
                ],
            },
        }

    def _generate_future_recommendations(self, current_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Gerar recomendações para melhorias futuras."""

        recommendations = {
            "immediate_actions": [],
            "short_term_goals": [],
            "long_term_strategy": [],
            "preventive_measures": [],
        }

        # Analisar estado atual e gerar recomendações
        current_issues = self._identify_remaining_issues(current_analysis)

        for issue in current_issues:
            if issue["severity"] == "high":
                recommendations["immediate_actions"].append(
                    {
                        "action": issue["recommended_action"],
                        "priority": "high",
                        "estimated_effort": issue["effort"],
                        "expected_benefit": issue["benefit"],
                    }
                )
            elif issue["severity"] == "medium":
                recommendations["short_term_goals"].append(
                    {
                        "goal": issue["recommended_action"],
                        "timeline": "2-4 weeks",
                        "resources_needed": issue["resources"],
                    }
                )

        # Estratégia de longo prazo
        recommendations["long_term_strategy"] = [
            "Implementar cultura de qualidade contínua",
            "Estabelecer métricas de qualidade como KPIs",
            "Treinar equipe em práticas de código limpo",
            "Automatizar verificações de qualidade",
        ]

        # Medidas preventivas
        recommendations["preventive_measures"] = [
            "Code reviews obrigatórios",
            "Testes automatizados abrangentes",
            "Documentação como parte do DoD",
            "Refatoração regular agendada",
        ]

        return recommendations

    def export_report(self, report: Dict[str, Any], output_path: str, format: str = "json"):
        """Exportar relatório em diferentes formatos."""

        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        if format.lower() == "json":
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2, ensure_ascii=False, default=str)

        elif format.lower() == "html":
            html_content = self._generate_html_report(report)
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(html_content)

        elif format.lower() == "markdown":
            md_content = self._generate_markdown_report(report)
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(md_content)

        print(f"Relatório exportado para: {output_file}")

    def _generate_html_report(self, report: Dict[str, Any]) -> str:
        """Gerar relatório em formato HTML."""

        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Relatório de Otimização Estrutural</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .header { background: #f4f4f4; padding: 20px; border-radius: 5px; }
                .metric { background: #e8f5e8; padding: 10px; margin: 10px 0; border-radius: 3px; }
                .improvement { color: #28a745; font-weight: bold; }
                .warning { color: #ffc107; }
                .critical { color: #dc3545; }
                table { border-collapse: collapse; width: 100%; margin: 20px 0; }
                th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                th { background-color: #f2f2f2; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Relatório Final de Otimização Estrutural</h1>
                <p>Gerado em: {generated_at}</p>
            </div>

            <h2>Resumo Executivo</h2>
            <div class="metric">
                <h3>Melhorias Principais</h3>
                <p>Duplicações reduzidas: <span class="improvement">{duplication_reduction}%</span></p>
                <p>Obsolescência reduzida: <span class="improvement">{obsolescence_reduction}%</span></p>
                <p>Manutenibilidade melhorada: <span class="improvement">{maintainability_improvement}%</span></p>
            </div>

            <h2>Métricas Detalhadas</h2>
            <!-- Adicionar tabelas de métricas aqui -->

            <h2>Recomendações</h2>
            <!-- Adicionar recomendações aqui -->

        </body>
        </html>
        """

        # Extrair dados para template
        exec_summary = report.get("executive_summary", {})
        key_improvements = exec_summary.get("key_improvements", {})

        return html_template.format(
            generated_at=report.get("metadata", {}).get("generated_at", ""),
            duplication_reduction=key_improvements.get("duplication_reduction", {}).get(
                "percentage", 0
            ),
            obsolescence_reduction=key_improvements.get("obsolescence_reduction", {}).get(
                "percentage", 0
            ),
            maintainability_improvement=key_improvements.get("maintainability_improvement", {}).get(
                "percentage", 0
            ),
        )

    def _generate_markdown_report(self, report: Dict[str, Any]) -> str:
        """Gerar relatório em formato Markdown."""

        md_content = f"""# Relatório Final de Otimização Estrutural

**Gerado em:** {report.get('metadata', {}).get('generated_at', '')}

## Resumo Executivo

### Otimizações Aplicadas
- **Total de otimizações:** {report.get('executive_summary', {}).get('optimization_overview', {}).get('total_optimizations_applied', 0)}
- **Taxa de sucesso:** {report.get('executive_summary', {}).get('optimization_overview', {}).get('overall_success_rate', 0)}%

### Melhorias Principais

#### Redução de Duplicação
- **Antes:** {report.get('executive_summary', {}).get('key_improvements', {}).get('duplication_reduction', {}).get('before', 0)}
- **Depois:** {report.get('executive_summary', {}).get('key_improvements', {}).get('duplication_reduction', {}).get('after', 0)}
- **Melhoria:** {report.get('executive_summary', {}).get('key_improvements', {}).get('duplication_reduction', {}).get('percentage', 0)}%

#### Redução de Obsolescência
- **Antes:** {report.get('executive_summary', {}).get('key_improvements', {}).get('obsolescence_reduction', {}).get('before', 0)}
- **Depois:** {report.get('executive_summary', {}).get('key_improvements', {}).get('obsolescence_reduction', {}).get('after', 0)}
- **Melhoria:** {report.get('executive_summary', {}).get('key_improvements', {}).get('obsolescence_reduction', {}).get('percentage', 0)}%

#### Melhoria de Manutenibilidade
- **Antes:** {report.get('executive_summary', {}).get('key_improvements', {}).get('maintainability_improvement', {}).get('before', 0)}
- **Depois:** {report.get('executive_summary', {}).get('key_improvements', {}).get('maintainability_improvement', {}).get('after', 0)}
- **Melhoria:** {report.get('executive_summary', {}).get('key_improvements', {}).get('maintainability_improvement', {}).get('percentage', 0)}%

## Recomendações Futuras

### Ações Imediatas
"""

        # Adicionar recomendações
        recommendations = report.get("recommendations", {})
        for action in recommendations.get("immediate_actions", []):
            md_content += f"- {action.get('action', '')}\n"

        md_content += "\n### Metas de Curto Prazo\n"
        for goal in recommendations.get("short_term_goals", []):
            md_content += f"- {goal.get('goal', '')}\n"

        return md_content

    # Métodos auxiliares para cálculos
    def _extract_duplication_count(self, analysis: Dict[str, Any]) -> int:
        dup_analysis = analysis.get("duplication_analysis", {})
        return len(dup_analysis.get("exact_duplicates", [])) + len(
            dup_analysis.get("fuzzy_duplicates", [])
        )

    def _extract_obsolescence_count(self, analysis: Dict[str, Any]) -> int:
        return analysis.get("obsolescence_analysis", {}).get("high_confidence_removals", 0)

    def _extract_maintainability_score(self, analysis: Dict[str, Any]) -> float:
        return (
            analysis.get("maintainability_analysis", {})
            .get("maintainability_report", {})
            .get("overall_maintainability_score", 0)
        )

    def _categorize_optimizations(self, optimizations: List[Dict[str, Any]]) -> Dict[str, int]:
        categories = {}
        for opt in optimizations:
            category = opt.get("category", "other")
            categories[category] = categories.get(category, 0) + 1
        return categories

    def _calculate_success_rate(self, optimizations: List[Dict[str, Any]]) -> float:
        if not optimizations:
            return 0.0
        successful = len([opt for opt in optimizations if opt.get("success", True)])
        return (successful / len(optimizations)) * 100

    def _calculate_maintenance_savings(
        self, dup_reduction: int, obs_reduction: int, maint_improvement: float
    ) -> Dict[str, float]:
        # Heurísticas para calcular economia de manutenção
        hours_per_duplicate = 2.0  # horas/mês
        hours_per_obsolete = 1.5  # horas/mês
        hours_per_maint_point = 0.5  # horas/mês por ponto de manutenibilidade

        return {
            "monthly_hours_saved": (
                dup_reduction * hours_per_duplicate
                + obs_reduction * hours_per_obsolete
                + maint_improvement * hours_per_maint_point
            ),
            "annual_hours_saved": (
                dup_reduction * hours_per_duplicate
                + obs_reduction * hours_per_obsolete
                + maint_improvement * hours_per_maint_point
            )
            * 12,
        }

    def _calculate_quality_improvement(
        self, before: Dict[str, Any], after: Dict[str, Any]
    ) -> float:
        # Calcular melhoria geral de qualidade baseada em múltiplas métricas
        before_score = (
            (100 - self._extract_duplication_count(before)) * 0.3
            + (100 - self._extract_obsolescence_count(before)) * 0.3
            + self._extract_maintainability_score(before) * 0.4
        )

        after_score = (
            (100 - self._extract_duplication_count(after)) * 0.3
            + (100 - self._extract_obsolescence_count(after)) * 0.3
            + self._extract_maintainability_score(after) * 0.4
        )

        return after_score - before_score

    def _estimate_productivity_impact(
        self, dup_reduction: int, maint_improvement: float
    ) -> Dict[str, float]:
        # Estimar impacto na produtividade do desenvolvedor
        productivity_gain = dup_reduction * 0.05 + maint_improvement * 0.02  # % de ganho

        return {
            "productivity_gain_percentage": productivity_gain,
            "estimated_velocity_increase": productivity_gain * 0.8,  # Velocidade de desenvolvimento
            "bug_reduction_estimate": productivity_gain * 0.6,  # Redução estimada de bugs
        }

    def _calculate_category_success_rate(
        self, category_optimizations: List[Dict[str, Any]]
    ) -> float:
        if not category_optimizations:
            return 0.0
        successful = len([opt for opt in category_optimizations if opt.get("success", True)])
        return (successful / len(category_optimizations)) * 100

    def _calculate_average_improvement(self, category_optimizations: List[Dict[str, Any]]) -> float:
        if not category_optimizations:
            return 0.0
        improvements = [opt.get("improvement", 0) for opt in category_optimizations]
        return sum(improvements) / len(improvements)

    def _calculate_maintenance_hours_saved(self, optimizations: List[Dict[str, Any]]) -> float:
        return sum(opt.get("maintenance_hours_saved", 0) for opt in optimizations)

    def _calculate_efficiency_gain(self, before: Dict[str, Any], after: Dict[str, Any]) -> float:
        # Calcular ganho de eficiência baseado em métricas combinadas
        before_efficiency = self._calculate_efficiency_score(before)
        after_efficiency = self._calculate_efficiency_score(after)
        return after_efficiency - before_efficiency

    def _calculate_efficiency_score(self, analysis: Dict[str, Any]) -> float:
        # Score de eficiência baseado em múltiplas métricas
        duplication_penalty = self._extract_duplication_count(analysis) * 2
        obsolescence_penalty = self._extract_obsolescence_count(analysis) * 1.5
        maintainability_bonus = self._extract_maintainability_score(analysis)

        return max(
            0, 100 - duplication_penalty - obsolescence_penalty + maintainability_bonus * 0.5
        )

    def _calculate_quality_score_improvement(
        self, before: Dict[str, Any], after: Dict[str, Any]
    ) -> float:
        return self._calculate_quality_improvement(before, after)

    def _identify_remaining_issues(self, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identificar problemas restantes que precisam de atenção."""
        issues = []

        # Verificar duplicações restantes
        remaining_duplicates = self._extract_duplication_count(analysis)
        if remaining_duplicates > 5:
            issues.append(
                {
                    "type": "duplication",
                    "severity": "high" if remaining_duplicates > 10 else "medium",
                    "recommended_action": "Continuar consolidação de duplicatas",
                    "effort": "Médio",
                    "benefit": "Alto",
                    "resources": ["developer"],
                }
            )

        # Verificar obsolescência restante
        remaining_obsolete = self._extract_obsolescence_count(analysis)
        if remaining_obsolete > 3:
            issues.append(
                {
                    "type": "obsolescence",
                    "severity": "medium",
                    "recommended_action": "Remover componentes obsoletos restantes",
                    "effort": "Baixo",
                    "benefit": "Médio",
                    "resources": ["developer"],
                }
            )

        # Verificar manutenibilidade
        maintainability_score = self._extract_maintainability_score(analysis)
        if maintainability_score < 70:
            issues.append(
                {
                    "type": "maintainability",
                    "severity": "high" if maintainability_score < 50 else "medium",
                    "recommended_action": "Implementar melhorias de manutenibilidade",
                    "effort": "Alto",
                    "benefit": "Alto",
                    "resources": ["senior_developer", "architect"],
                }
            )

        return issues
