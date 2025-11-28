"""Sistema de sugestões de refatoração baseado em best practices."""

import ast
import re
from pathlib import Path
from typing import List, Dict, Any, Tuple
from .maintainability_analyzer import MaintainabilityAnalyzer


class RefactoringAdvisor:
    """Sistema para gerar sugestões de refatoração baseadas em best practices."""

    def __init__(self):
        self.maintainability = MaintainabilityAnalyzer()
        self.design_patterns = {
            "singleton": self._detect_singleton_opportunity,
            "factory": self._detect_factory_opportunity,
            "strategy": self._detect_strategy_opportunity,
            "observer": self._detect_observer_opportunity,
            "decorator": self._detect_decorator_opportunity,
        }
        self.improvement_threshold = 40.0  # 40% improvement threshold

    def analyze_refactoring_opportunities(self, files: List[str]) -> Dict[str, Any]:
        """Analisar oportunidades de refatoração."""
        opportunities = []

        for file_path in files:
            if not file_path.endswith(".py"):
                continue

            try:
                content = Path(file_path).read_text(encoding="utf-8")
                file_opportunities = self._analyze_file_refactoring(file_path, content)
                opportunities.extend(file_opportunities)
            except Exception as e:
                print(f"Erro ao analisar {file_path}: {e}")

        # Priorizar oportunidades por ROI
        opportunities.sort(key=lambda x: x.get("roi_score", 0), reverse=True)

        return {
            "total_opportunities": len(opportunities),
            "high_priority": [op for op in opportunities if op.get("priority") == "high"],
            "medium_priority": [op for op in opportunities if op.get("priority") == "medium"],
            "low_priority": [op for op in opportunities if op.get("priority") == "low"],
            "all_opportunities": opportunities,
        }

    def _analyze_file_refactoring(self, file_path: str, content: str) -> List[Dict[str, Any]]:
        """Analisar oportunidades de refatoração em um arquivo."""
        opportunities = []

        try:
            tree = ast.parse(content)
        except SyntaxError:
            return opportunities

        # Detectar code smells e sugerir refatorações
        smells = self.maintainability.detect_code_smells(file_path)
        for smell in smells:
            refactoring = self._suggest_refactoring_for_smell(smell, file_path)
            if refactoring:
                opportunities.append(refactoring)

        # Detectar oportunidades de design patterns
        pattern_opportunities = self._detect_design_pattern_opportunities(tree, file_path)
        opportunities.extend(pattern_opportunities)

        # Detectar oportunidades de otimização
        optimization_opportunities = self._detect_optimization_opportunities(
            tree, file_path, content
        )
        opportunities.extend(optimization_opportunities)

        return opportunities

    def _suggest_refactoring_for_smell(
        self, smell: Dict[str, Any], file_path: str
    ) -> Dict[str, Any]:
        """Sugerir refatoração para um code smell específico."""
        smell_type = smell["type"]

        refactoring_suggestions = {
            "long_method": {
                "title": "Extrair Método",
                "description": "Dividir método longo em métodos menores e mais focados",
                "technique": "Extract Method",
                "estimated_effort": "Médio",
                "expected_improvement": 60,
                "steps": [
                    "Identificar blocos lógicos independentes",
                    "Extrair cada bloco para um método separado",
                    "Dar nomes descritivos aos novos métodos",
                    "Verificar se parâmetros podem ser reduzidos",
                ],
            },
            "long_class": {
                "title": "Dividir Classe",
                "description": "Separar responsabilidades em classes menores",
                "technique": "Extract Class",
                "estimated_effort": "Alto",
                "expected_improvement": 70,
                "steps": [
                    "Identificar responsabilidades distintas",
                    "Agrupar métodos relacionados",
                    "Criar novas classes para cada responsabilidade",
                    "Estabelecer interfaces claras entre classes",
                ],
            },
            "too_many_parameters": {
                "title": "Introduzir Objeto Parâmetro",
                "description": "Agrupar parâmetros relacionados em um objeto",
                "technique": "Introduce Parameter Object",
                "estimated_effort": "Baixo",
                "expected_improvement": 45,
                "steps": [
                    "Identificar parâmetros relacionados",
                    "Criar classe para agrupar parâmetros",
                    "Substituir lista de parâmetros pelo objeto",
                    "Atualizar todas as chamadas do método",
                ],
            },
            "deep_nesting": {
                "title": "Reduzir Aninhamento",
                "description": "Usar early returns e guard clauses",
                "technique": "Replace Nested Conditional with Guard Clauses",
                "estimated_effort": "Baixo",
                "expected_improvement": 50,
                "steps": [
                    "Identificar condições de guarda",
                    "Implementar early returns",
                    "Inverter lógica condicional quando apropriado",
                    "Extrair condições complexas para métodos",
                ],
            },
            "duplicate_code": {
                "title": "Eliminar Duplicação",
                "description": "Extrair código comum para método reutilizável",
                "technique": "Extract Method",
                "estimated_effort": "Médio",
                "expected_improvement": 65,
                "steps": [
                    "Identificar código duplicado exato",
                    "Extrair para método comum",
                    "Parametrizar diferenças",
                    "Substituir duplicações por chamadas ao método",
                ],
            },
            "magic_number": {
                "title": "Substituir Número Mágico",
                "description": "Criar constante nomeada para número mágico",
                "technique": "Replace Magic Number with Symbolic Constant",
                "estimated_effort": "Baixo",
                "expected_improvement": 30,
                "steps": [
                    "Definir constante com nome descritivo",
                    "Substituir todas as ocorrências do número",
                    "Documentar o significado da constante",
                ],
            },
        }

        suggestion = refactoring_suggestions.get(smell_type)
        if not suggestion:
            return None

        roi_score = self._calculate_roi_score(
            suggestion["expected_improvement"], suggestion["estimated_effort"]
        )

        return {
            "file": file_path,
            "line": smell.get("line", 0),
            "type": "code_smell_refactoring",
            "smell_type": smell_type,
            "title": suggestion["title"],
            "description": suggestion["description"],
            "technique": suggestion["technique"],
            "estimated_effort": suggestion["estimated_effort"],
            "expected_improvement": suggestion["expected_improvement"],
            "roi_score": roi_score,
            "priority": self._calculate_priority(roi_score),
            "steps": suggestion["steps"],
            "original_issue": smell,
        }

    def _detect_design_pattern_opportunities(
        self, tree: ast.AST, file_path: str
    ) -> List[Dict[str, Any]]:
        """Detectar oportunidades de aplicação de design patterns."""
        opportunities = []

        for pattern_name, detector in self.design_patterns.items():
            pattern_opportunities = detector(tree, file_path)
            opportunities.extend(pattern_opportunities)

        return opportunities

    def _detect_singleton_opportunity(self, tree: ast.AST, file_path: str) -> List[Dict[str, Any]]:
        """Detectar oportunidade de aplicar padrão Singleton."""
        opportunities = []

        # Procurar por classes que podem ser singletons
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Heurística: classes com métodos estáticos ou que gerenciam recursos globais
                static_methods = [
                    n
                    for n in node.body
                    if isinstance(n, ast.FunctionDef)
                    and any(
                        isinstance(d, ast.Name) and d.id == "staticmethod"
                        for d in getattr(n, "decorator_list", [])
                    )
                ]

                if len(static_methods) > 2:
                    opportunities.append(
                        {
                            "file": file_path,
                            "line": node.lineno,
                            "type": "design_pattern",
                            "pattern": "singleton",
                            "title": f"Aplicar Padrão Singleton em {node.name}",
                            "description": "Classe com muitos métodos estáticos pode se beneficiar do padrão Singleton",
                            "expected_improvement": 40,
                            "estimated_effort": "Médio",
                            "roi_score": self._calculate_roi_score(40, "Médio"),
                            "priority": "medium",
                        }
                    )

        return opportunities

    def _detect_factory_opportunity(self, tree: ast.AST, file_path: str) -> List[Dict[str, Any]]:
        """Detectar oportunidade de aplicar padrão Factory."""
        opportunities = []

        # Procurar por métodos com muitas condicionais para criação de objetos
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Contar condicionais e instanciações
                conditionals = len([n for n in ast.walk(node) if isinstance(n, ast.If)])
                instantiations = len([n for n in ast.walk(node) if isinstance(n, ast.Call)])

                if conditionals > 3 and instantiations > 2:
                    opportunities.append(
                        {
                            "file": file_path,
                            "line": node.lineno,
                            "type": "design_pattern",
                            "pattern": "factory",
                            "title": f"Aplicar Padrão Factory em {node.name}",
                            "description": "Método com muitas condicionais para criação pode usar Factory",
                            "expected_improvement": 55,
                            "estimated_effort": "Alto",
                            "roi_score": self._calculate_roi_score(55, "Alto"),
                            "priority": "medium",
                        }
                    )

        return opportunities

    def _detect_strategy_opportunity(self, tree: ast.AST, file_path: str) -> List[Dict[str, Any]]:
        """Detectar oportunidade de aplicar padrão Strategy."""
        opportunities = []

        # Procurar por métodos com switch/if-elif longos
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Contar elif statements
                elif_count = 0
                for child in ast.walk(node):
                    if isinstance(child, ast.If) and child.orelse:
                        elif_count += 1

                if elif_count > 4:
                    opportunities.append(
                        {
                            "file": file_path,
                            "line": node.lineno,
                            "type": "design_pattern",
                            "pattern": "strategy",
                            "title": f"Aplicar Padrão Strategy em {node.name}",
                            "description": "Método com muitos elif pode usar Strategy para diferentes algoritmos",
                            "expected_improvement": 60,
                            "estimated_effort": "Alto",
                            "roi_score": self._calculate_roi_score(60, "Alto"),
                            "priority": "high",
                        }
                    )

        return opportunities

    def _detect_observer_opportunity(self, tree: ast.AST, file_path: str) -> List[Dict[str, Any]]:
        """Detectar oportunidade de aplicar padrão Observer."""
        # Implementação simplificada - procurar por callbacks ou notificações
        return []

    def _detect_decorator_opportunity(self, tree: ast.AST, file_path: str) -> List[Dict[str, Any]]:
        """Detectar oportunidade de aplicar padrão Decorator."""
        opportunities = []

        # Procurar por métodos que fazem logging, validação, etc.
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Procurar por padrões comuns que podem ser decorators
                has_logging = any("log" in ast.dump(child).lower() for child in ast.walk(node))
                has_validation = any("valid" in ast.dump(child).lower() for child in ast.walk(node))

                if has_logging and has_validation:
                    opportunities.append(
                        {
                            "file": file_path,
                            "line": node.lineno,
                            "type": "design_pattern",
                            "pattern": "decorator",
                            "title": f"Aplicar Padrão Decorator em {node.name}",
                            "description": "Método com logging e validação pode usar decorators",
                            "expected_improvement": 45,
                            "estimated_effort": "Médio",
                            "roi_score": self._calculate_roi_score(45, "Médio"),
                            "priority": "medium",
                        }
                    )

        return opportunities

    def _detect_optimization_opportunities(
        self, tree: ast.AST, file_path: str, content: str
    ) -> List[Dict[str, Any]]:
        """Detectar oportunidades de otimização."""
        opportunities = []

        # Detectar loops ineficientes
        for node in ast.walk(tree):
            if isinstance(node, ast.For):
                # Procurar por loops aninhados
                nested_loops = len(
                    [n for n in ast.walk(node) if isinstance(n, (ast.For, ast.While))]
                )
                if nested_loops > 2:
                    opportunities.append(
                        {
                            "file": file_path,
                            "line": node.lineno,
                            "type": "optimization",
                            "title": "Otimizar Loops Aninhados",
                            "description": "Loops aninhados podem ser otimizados",
                            "expected_improvement": 50,
                            "estimated_effort": "Médio",
                            "roi_score": self._calculate_roi_score(50, "Médio"),
                            "priority": "medium",
                        }
                    )

        # Detectar uso ineficiente de estruturas de dados
        if "list.append" in content and "for" in content:
            opportunities.append(
                {
                    "file": file_path,
                    "line": 0,
                    "type": "optimization",
                    "title": "Usar List Comprehension",
                    "description": "Loops com append podem ser substituídos por list comprehensions",
                    "expected_improvement": 35,
                    "estimated_effort": "Baixo",
                    "roi_score": self._calculate_roi_score(35, "Baixo"),
                    "priority": "low",
                }
            )

        return opportunities

    def _calculate_roi_score(self, improvement: float, effort: str) -> float:
        """Calcular score de ROI para uma refatoração."""
        effort_weights = {"Baixo": 1.0, "Médio": 2.0, "Alto": 3.0}

        effort_weight = effort_weights.get(effort, 2.0)
        return improvement / effort_weight

    def _calculate_priority(self, roi_score: float) -> str:
        """Calcular prioridade baseada no ROI score."""
        if roi_score >= 30:
            return "high"
        elif roi_score >= 15:
            return "medium"
        else:
            return "low"

    def calculate_refactoring_roi(self, refactoring: Dict[str, Any]) -> Dict[str, Any]:
        """Calcular ROI detalhado para uma refatoração."""
        improvement = refactoring.get("expected_improvement", 0)
        effort = refactoring.get("estimated_effort", "Médio")

        # Estimar custos
        effort_hours = {"Baixo": 2, "Médio": 8, "Alto": 24}

        estimated_hours = effort_hours.get(effort, 8)

        # Estimar benefícios (em horas economizadas por mês)
        monthly_savings = improvement * 0.1  # Heurística: 10% do improvement em horas/mês

        # Calcular payback period (meses)
        payback_months = estimated_hours / monthly_savings if monthly_savings > 0 else float("inf")

        # ROI em 12 meses
        annual_savings = monthly_savings * 12
        roi_percentage = (
            ((annual_savings - estimated_hours) / estimated_hours * 100)
            if estimated_hours > 0
            else 0
        )

        return {
            "estimated_hours": estimated_hours,
            "monthly_savings_hours": monthly_savings,
            "annual_savings_hours": annual_savings,
            "payback_months": payback_months,
            "roi_percentage": roi_percentage,
            "meets_threshold": roi_percentage >= self.improvement_threshold,
        }

    def generate_refactoring_roadmap(self, files: List[str]) -> Dict[str, Any]:
        """Gerar roadmap de refatoração priorizado."""
        opportunities = self.analyze_refactoring_opportunities(files)

        # Filtrar oportunidades que atendem ao threshold
        viable_opportunities = []
        for opp in opportunities["all_opportunities"]:
            roi_analysis = self.calculate_refactoring_roi(opp)
            if roi_analysis["meets_threshold"]:
                opp["roi_analysis"] = roi_analysis
                viable_opportunities.append(opp)

        # Organizar por fases
        phases = {
            "phase_1_quick_wins": [
                opp
                for opp in viable_opportunities
                if opp["estimated_effort"] == "Baixo" and opp["priority"] == "high"
            ],
            "phase_2_medium_impact": [
                opp for opp in viable_opportunities if opp["estimated_effort"] == "Médio"
            ],
            "phase_3_major_refactoring": [
                opp
                for opp in viable_opportunities
                if opp["estimated_effort"] == "Alto" and opp["priority"] == "high"
            ],
        }

        return {
            "total_opportunities": len(opportunities["all_opportunities"]),
            "viable_opportunities": len(viable_opportunities),
            "phases": phases,
            "estimated_total_effort": sum(
                opp["roi_analysis"]["estimated_hours"] for opp in viable_opportunities
            ),
            "estimated_annual_savings": sum(
                opp["roi_analysis"]["annual_savings_hours"] for opp in viable_opportunities
            ),
            "overall_roi": self._calculate_overall_roi(viable_opportunities),
        }

    def _calculate_overall_roi(self, opportunities: List[Dict[str, Any]]) -> float:
        """Calcular ROI geral do roadmap."""
        total_cost = sum(opp["roi_analysis"]["estimated_hours"] for opp in opportunities)
        total_savings = sum(opp["roi_analysis"]["annual_savings_hours"] for opp in opportunities)

        return ((total_savings - total_cost) / total_cost * 100) if total_cost > 0 else 0
