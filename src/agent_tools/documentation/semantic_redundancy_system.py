"""
Sistema Integrado de Análise de Redundância Semântica.

Este módulo integra todos os componentes do sistema de análise semântica,
fornecendo uma interface unificada para detecção de redundância e geração
de recomendações de consolidação.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime

from .semantic_analyzer import SemanticAnalyzer, RedundancyReport
from .functional_analyzer import FunctionalAnalyzer, FunctionalAnalysisReport
from .consolidation_recommender import ConsolidationRecommender, ConsolidationPlan
from .models import DocumentInfo, DocumentationInventory


class SemanticRedundancySystem:
    """Sistema principal para análise completa de redundância semântica."""

    def __init__(
        self,
        semantic_threshold: float = 0.7,
        functional_threshold: float = 0.8,
        scoring_weights: Optional[Dict[str, float]] = None,
    ):
        """Inicializa o sistema de análise de redundância semântica.

        Args:
            semantic_threshold: Limiar para similaridade semântica
            functional_threshold: Limiar para similaridade funcional
            scoring_weights: Pesos para cálculo de scores de consolidação
        """
        self.semantic_analyzer = SemanticAnalyzer(semantic_threshold)
        self.functional_analyzer = FunctionalAnalyzer(functional_threshold)
        self.consolidation_recommender = ConsolidationRecommender(scoring_weights)

        self.logger = logging.getLogger(__name__)

    def analyze_project_redundancy(
        self,
        project_path: str,
        include_patterns: Optional[List[str]] = None,
        exclude_patterns: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Executa análise completa de redundância em um projeto.

        Args:
            project_path: Caminho para o diretório do projeto
            include_patterns: Padrões de arquivos para incluir
            exclude_patterns: Padrões de arquivos para excluir

        Returns:
            Dicionário com resultados completos da análise
        """
        self.logger.info(f"Iniciando análise de redundância para projeto: {project_path}")

        # Configurar padrões padrão se não fornecidos
        if include_patterns is None:
            include_patterns = ["*.py", "*.md", "*.rst", "*.txt", "*.json", "*.yaml", "*.yml"]

        if exclude_patterns is None:
            exclude_patterns = [
                "*.pyc",
                "__pycache__/*",
                ".git/*",
                ".venv/*",
                "venv/*",
                "node_modules/*",
                ".pytest_cache/*",
                "*.egg-info/*",
            ]

        # Descobrir arquivos do projeto
        files_info = self._discover_project_files(project_path, include_patterns, exclude_patterns)

        # Carregar conteúdo dos arquivos
        documents_with_content = self._load_documents_content(files_info)

        # Executar análise semântica
        semantic_report = self._run_semantic_analysis(documents_with_content)

        # Executar análise funcional
        functional_report = self._run_functional_analysis(
            [doc.path for doc, _ in documents_with_content]
        )

        # Gerar recomendações de consolidação
        consolidation_plan = self._generate_consolidation_plan(
            semantic_report, functional_report, [doc for doc, _ in documents_with_content]
        )

        # Compilar resultados
        results = {
            "analysis_metadata": {
                "project_path": project_path,
                "analysis_timestamp": datetime.now().isoformat(),
                "total_files_analyzed": len(documents_with_content),
                "semantic_threshold": self.semantic_analyzer.similarity_threshold,
                "functional_threshold": self.functional_analyzer.similarity_threshold,
            },
            "semantic_analysis": {
                "total_similarities": len(semantic_report.similarities),
                "high_similarity_pairs": len(
                    [s for s in semantic_report.similarities if s.similarity_score >= 0.9]
                ),
                "concept_clusters": semantic_report.concept_clusters,
                "similarities": [
                    self._serialize_similarity(s) for s in semantic_report.similarities
                ],
            },
            "functional_analysis": {
                "total_function_duplicates": len(functional_report.function_duplicates),
                "total_api_duplicates": len(functional_report.api_duplicates),
                "total_logic_duplicates": len(functional_report.logic_duplicates),
                "refactoring_opportunities": functional_report.refactoring_opportunities,
            },
            "consolidation_plan": {
                "total_recommendations": len(consolidation_plan.recommendations),
                "critical_priority": len(
                    [
                        r
                        for r in consolidation_plan.recommendations
                        if r.score.priority_level == "critical"
                    ]
                ),
                "high_priority": len(
                    [
                        r
                        for r in consolidation_plan.recommendations
                        if r.score.priority_level == "high"
                    ]
                ),
                "medium_priority": len(
                    [
                        r
                        for r in consolidation_plan.recommendations
                        if r.score.priority_level == "medium"
                    ]
                ),
                "low_priority": len(
                    [
                        r
                        for r in consolidation_plan.recommendations
                        if r.score.priority_level == "low"
                    ]
                ),
                "total_estimated_time": consolidation_plan.total_estimated_time,
                "execution_phases": consolidation_plan.execution_phases,
                "expected_benefits": consolidation_plan.expected_benefits,
                "recommendations": [
                    self._serialize_recommendation(r) for r in consolidation_plan.recommendations
                ],
            },
            "summary_metrics": self._calculate_summary_metrics(
                semantic_report, functional_report, consolidation_plan
            ),
        }

        self.logger.info(
            f"Análise concluída. Encontradas {len(semantic_report.similarities)} similaridades semânticas e {len(functional_report.function_duplicates)} duplicatas funcionais"
        )

        return results

    def _discover_project_files(
        self, project_path: str, include_patterns: List[str], exclude_patterns: List[str]
    ) -> List[DocumentInfo]:
        """Descobre arquivos do projeto baseado nos padrões."""
        project_root = Path(project_path)
        files_info = []

        for pattern in include_patterns:
            for file_path in project_root.rglob(pattern):
                if file_path.is_file():
                    # Verificar se o arquivo deve ser excluído
                    should_exclude = False
                    for exclude_pattern in exclude_patterns:
                        if file_path.match(exclude_pattern) or any(
                            part.startswith(".") for part in file_path.parts[:-1]
                        ):
                            should_exclude = True
                            break

                    if not should_exclude:
                        try:
                            stat = file_path.stat()
                            doc_info = DocumentInfo(
                                path=str(file_path.relative_to(project_root)),
                                title=file_path.stem,
                                doc_type=self._determine_document_type(file_path),
                                category=self._determine_category(file_path),
                                last_modified=datetime.fromtimestamp(stat.st_mtime),
                                size=stat.st_size,
                                quality_score=0.8,  # Score padrão, pode ser refinado
                            )
                            files_info.append(doc_info)
                        except Exception as e:
                            self.logger.warning(f"Erro ao processar arquivo {file_path}: {e}")

        return files_info

    def _determine_document_type(self, file_path: Path) -> str:
        """Determina o tipo de documento baseado no caminho e extensão."""
        from .models import DocumentType

        name_lower = file_path.name.lower()
        parent_lower = file_path.parent.name.lower()

        # Mapeamento baseado em nome de arquivo
        if "readme" in name_lower:
            return DocumentType.README
        elif "changelog" in name_lower:
            return DocumentType.CHANGELOG
        elif "requirements" in name_lower:
            return DocumentType.REQUIREMENTS
        elif "design" in name_lower:
            return DocumentType.DESIGN
        elif "tasks" in name_lower or "todo" in name_lower:
            return DocumentType.TASKS
        elif "api" in name_lower or "api" in parent_lower:
            return DocumentType.API
        elif "architecture" in name_lower or "arch" in name_lower:
            return DocumentType.ARCHITECTURE
        elif "guide" in name_lower or "tutorial" in name_lower:
            return DocumentType.USER_GUIDE if "user" in name_lower else DocumentType.TUTORIAL
        elif file_path.suffix == ".py":
            return DocumentType.IMPLEMENTATION
        else:
            return DocumentType.MISC

    def _determine_category(self, file_path: Path) -> str:
        """Determina a categoria do documento baseado no caminho."""
        from .models import CategoryType

        path_parts = [part.lower() for part in file_path.parts]

        if any(part in ["technical", "tech", "api", "architecture"] for part in path_parts):
            return CategoryType.TECHNICAL
        elif any(part in ["user", "guide", "tutorial"] for part in path_parts):
            return CategoryType.USER
        elif any(part in ["spec", "specs", "requirements", "design"] for part in path_parts):
            return CategoryType.SPECS
        elif any(part in ["executive", "summary", "report"] for part in path_parts):
            return CategoryType.EXECUTIVE
        elif any(part in ["contributing", "contrib", "guidelines"] for part in path_parts):
            return CategoryType.CONTRIBUTING
        else:
            return CategoryType.MISC

    def _load_documents_content(
        self, files_info: List[DocumentInfo]
    ) -> List[Tuple[DocumentInfo, str]]:
        """Carrega o conteúdo dos documentos."""
        documents_with_content = []

        for doc_info in files_info:
            try:
                with open(doc_info.path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                documents_with_content.append((doc_info, content))
            except Exception as e:
                self.logger.warning(f"Erro ao carregar conteúdo de {doc_info.path}: {e}")

        return documents_with_content

    def _run_semantic_analysis(
        self, documents_with_content: List[Tuple[DocumentInfo, str]]
    ) -> RedundancyReport:
        """Executa análise semântica nos documentos."""
        self.logger.info("Executando análise semântica...")
        return self.semantic_analyzer.analyze_documents(documents_with_content)

    def _run_functional_analysis(self, file_paths: List[str]) -> FunctionalAnalysisReport:
        """Executa análise funcional nos arquivos Python."""
        self.logger.info("Executando análise funcional...")
        python_files = [path for path in file_paths if path.endswith(".py")]
        return self.functional_analyzer.analyze_python_files(python_files)

    def _generate_consolidation_plan(
        self,
        semantic_report: RedundancyReport,
        functional_report: FunctionalAnalysisReport,
        documents: List[DocumentInfo],
    ) -> ConsolidationPlan:
        """Gera plano de consolidação baseado nas análises."""
        self.logger.info("Gerando plano de consolidação...")
        return self.consolidation_recommender.generate_recommendations(
            semantic_report, functional_report, documents
        )

    def _serialize_similarity(self, similarity) -> Dict[str, Any]:
        """Serializa objeto SemanticSimilarity para dicionário."""
        return {
            "doc1_path": similarity.doc1_path,
            "doc2_path": similarity.doc2_path,
            "similarity_score": similarity.similarity_score,
            "shared_concepts": similarity.shared_concepts,
            "redundancy_type": similarity.redundancy_type,
            "confidence": similarity.confidence,
            "recommendation": similarity.recommendation,
        }

    def _serialize_recommendation(self, recommendation) -> Dict[str, Any]:
        """Serializa objeto ConsolidationRecommendation para dicionário."""
        return {
            "recommendation_id": recommendation.recommendation_id,
            "title": recommendation.title,
            "description": recommendation.description,
            "consolidation_type": recommendation.consolidation_type,
            "target_files": recommendation.target_files,
            "priority_level": recommendation.score.priority_level,
            "final_score": recommendation.score.final_score,
            "similarity_score": recommendation.score.similarity_score,
            "estimated_time_hours": recommendation.impact_analysis.estimated_time_hours,
            "refactoring_pattern": recommendation.refactoring_pattern.pattern_type,
            "risk_level": recommendation.refactoring_pattern.risk_level,
            "implementation_steps": len(recommendation.implementation_plan),
        }

    def _calculate_summary_metrics(
        self,
        semantic_report: RedundancyReport,
        functional_report: FunctionalAnalysisReport,
        consolidation_plan: ConsolidationPlan,
    ) -> Dict[str, Any]:
        """Calcula métricas resumo da análise."""
        total_redundancies = (
            len(semantic_report.similarities)
            + len(functional_report.function_duplicates)
            + len(functional_report.api_duplicates)
            + len(functional_report.logic_duplicates)
        )

        high_priority_recommendations = len(
            [
                r
                for r in consolidation_plan.recommendations
                if r.score.priority_level in ["critical", "high"]
            ]
        )

        potential_time_savings = sum(
            [
                r.impact_analysis.estimated_time_hours
                * 0.3  # Assumindo 30% de economia de tempo futuro
                for r in consolidation_plan.recommendations
            ]
        )

        return {
            "total_redundancies_found": total_redundancies,
            "redundancy_density": total_redundancies / semantic_report.total_documents_analyzed
            if semantic_report.total_documents_analyzed > 0
            else 0,
            "high_priority_recommendations": high_priority_recommendations,
            "total_implementation_time": consolidation_plan.total_estimated_time,
            "potential_time_savings_hours": potential_time_savings,
            "roi_estimate": potential_time_savings / consolidation_plan.total_estimated_time
            if consolidation_plan.total_estimated_time > 0
            else 0,
            "complexity_score": self._calculate_complexity_score(
                semantic_report, functional_report
            ),
            "maintainability_improvement_potential": self._calculate_maintainability_potential(
                consolidation_plan
            ),
        }

    def _calculate_complexity_score(
        self, semantic_report: RedundancyReport, functional_report: FunctionalAnalysisReport
    ) -> float:
        """Calcula score de complexidade do projeto."""
        # Score baseado na quantidade e severidade das redundâncias
        semantic_complexity = sum(s.similarity_score for s in semantic_report.similarities)
        functional_complexity = sum(
            d.similarity_score for d in functional_report.function_duplicates
        )

        total_complexity = semantic_complexity + functional_complexity
        max_possible = (
            len(semantic_report.similarities) + len(functional_report.function_duplicates)
        ) * 1.0

        return total_complexity / max_possible if max_possible > 0 else 0.0

    def _calculate_maintainability_potential(self, consolidation_plan: ConsolidationPlan) -> float:
        """Calcula potencial de melhoria na manutenibilidade."""
        # Score baseado no número e qualidade das recomendações
        high_impact_recs = len(
            [
                r
                for r in consolidation_plan.recommendations
                if r.score.priority_level in ["critical", "high"]
            ]
        )

        total_recs = len(consolidation_plan.recommendations)

        return (high_impact_recs / total_recs) if total_recs > 0 else 0.0

    def save_analysis_results(self, results: Dict[str, Any], output_path: str):
        """Salva resultados da análise em arquivo JSON."""
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(results, f, indent=2, ensure_ascii=False, default=str)
            self.logger.info(f"Resultados salvos em: {output_path}")
        except Exception as e:
            self.logger.error(f"Erro ao salvar resultados: {e}")

    def generate_analysis_report(self, results: Dict[str, Any]) -> str:
        """Gera relatório textual da análise."""
        report_lines = []

        # Cabeçalho
        report_lines.append("=" * 80)
        report_lines.append("RELATÓRIO DE ANÁLISE DE REDUNDÂNCIA SEMÂNTICA")
        report_lines.append("=" * 80)
        report_lines.append("")

        # Metadados
        metadata = results["analysis_metadata"]
        report_lines.append(f"Projeto: {metadata['project_path']}")
        report_lines.append(f"Data da Análise: {metadata['analysis_timestamp']}")
        report_lines.append(f"Arquivos Analisados: {metadata['total_files_analyzed']}")
        report_lines.append("")

        # Resumo Executivo
        report_lines.append("RESUMO EXECUTIVO")
        report_lines.append("-" * 40)
        summary = results["summary_metrics"]
        report_lines.append(
            f"Total de Redundâncias Encontradas: {summary['total_redundancies_found']}"
        )
        report_lines.append(f"Densidade de Redundância: {summary['redundancy_density']:.2%}")
        report_lines.append(
            f"Recomendações de Alta Prioridade: {summary['high_priority_recommendations']}"
        )
        report_lines.append(
            f"Tempo Estimado de Implementação: {summary['total_implementation_time']} horas"
        )
        report_lines.append(
            f"Potencial de Economia de Tempo: {summary['potential_time_savings_hours']:.1f} horas"
        )
        report_lines.append(f"ROI Estimado: {summary['roi_estimate']:.2f}")
        report_lines.append("")

        # Análise Semântica
        semantic = results["semantic_analysis"]
        report_lines.append("ANÁLISE SEMÂNTICA")
        report_lines.append("-" * 40)
        report_lines.append(f"Pares com Similaridade Detectada: {semantic['total_similarities']}")
        report_lines.append(
            f"Pares com Alta Similaridade (>90%): {semantic['high_similarity_pairs']}"
        )
        report_lines.append(f"Clusters de Conceitos: {len(semantic['concept_clusters'])}")
        report_lines.append("")

        # Análise Funcional
        functional = results["functional_analysis"]
        report_lines.append("ANÁLISE FUNCIONAL")
        report_lines.append("-" * 40)
        report_lines.append(f"Duplicatas de Função: {functional['total_function_duplicates']}")
        report_lines.append(f"Duplicatas de API: {functional['total_api_duplicates']}")
        report_lines.append(f"Duplicatas de Lógica: {functional['total_logic_duplicates']}")
        report_lines.append("")

        # Plano de Consolidação
        consolidation = results["consolidation_plan"]
        report_lines.append("PLANO DE CONSOLIDAÇÃO")
        report_lines.append("-" * 40)
        report_lines.append(f"Total de Recomendações: {consolidation['total_recommendations']}")
        report_lines.append(f"Prioridade Crítica: {consolidation['critical_priority']}")
        report_lines.append(f"Prioridade Alta: {consolidation['high_priority']}")
        report_lines.append(f"Prioridade Média: {consolidation['medium_priority']}")
        report_lines.append(f"Prioridade Baixa: {consolidation['low_priority']}")
        report_lines.append("")

        # Benefícios Esperados
        report_lines.append("BENEFÍCIOS ESPERADOS")
        report_lines.append("-" * 40)
        for benefit in consolidation["expected_benefits"]:
            report_lines.append(f"• {benefit}")
        report_lines.append("")

        # Fases de Execução
        report_lines.append("FASES DE EXECUÇÃO")
        report_lines.append("-" * 40)
        for phase in consolidation["execution_phases"]:
            report_lines.append(f"Fase {phase['phase']}: {phase['name']}")
            report_lines.append(f"  Tempo Estimado: {phase['estimated_time']} horas")
            report_lines.append(f"  Recomendações: {len(phase['recommendations'])}")
            report_lines.append("")

        return "\n".join(report_lines)


def main():
    """Função principal para execução standalone do sistema."""
    import argparse

    parser = argparse.ArgumentParser(description="Sistema de Análise de Redundância Semântica")
    parser.add_argument("project_path", help="Caminho para o projeto a ser analisado")
    parser.add_argument("--output", "-o", help="Arquivo de saída para resultados JSON")
    parser.add_argument("--report", "-r", help="Arquivo de saída para relatório textual")
    parser.add_argument(
        "--semantic-threshold",
        type=float,
        default=0.7,
        help="Limiar para similaridade semântica (padrão: 0.7)",
    )
    parser.add_argument(
        "--functional-threshold",
        type=float,
        default=0.8,
        help="Limiar para similaridade funcional (padrão: 0.8)",
    )
    parser.add_argument("--verbose", "-v", action="store_true", help="Saída verbosa")

    args = parser.parse_args()

    # Configurar logging
    level = logging.INFO if args.verbose else logging.WARNING
    logging.basicConfig(level=level, format="%(asctime)s - %(levelname)s - %(message)s")

    # Executar análise
    system = SemanticRedundancySystem(
        semantic_threshold=args.semantic_threshold, functional_threshold=args.functional_threshold
    )

    results = system.analyze_project_redundancy(args.project_path)

    # Salvar resultados
    if args.output:
        system.save_analysis_results(results, args.output)

    # Gerar relatório
    if args.report:
        report = system.generate_analysis_report(results)
        with open(args.report, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"Relatório salvo em: {args.report}")

    # Imprimir resumo
    summary = results["summary_metrics"]
    print(f"\nAnálise concluída!")
    print(f"Redundâncias encontradas: {summary['total_redundancies_found']}")
    print(f"Recomendações de alta prioridade: {summary['high_priority_recommendations']}")
    print(f"Tempo estimado de implementação: {summary['total_implementation_time']} horas")


if __name__ == "__main__":
    main()
