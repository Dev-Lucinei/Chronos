#!/usr/bin/env python3
"""
Sistema de Sugestões de Refatoração

Este módulo implementa detecção automática de design patterns aplicáveis,
sugestões de refatoração baseadas em best practices e análise de ROI
para mudanças propostas.

Requisitos: 5.3, 5.4
"""

import ast
import re
import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum

# Importação condicional para evitar problemas de import relativo
try:
    from .maintainability_metrics import MaintainabilityReport, MaintainabilityMetricsSystem
except ImportError:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).parent))
    from maintainability_metrics import MaintainabilityReport, MaintainabilityMetricsSystem


class RefactoringType(Enum):
    """Tipos de refatoração disponíveis."""

    EXTRACT_METHOD = "extract_method"
    EXTRACT_CLASS = "extract_class"
    MOVE_METHOD = "move_method"
    RENAME_VARIABLE = "rename_variable"
    INTRODUCE_PARAMETER_OBJECT = "introduce_parameter_object"
    REPLACE_MAGIC_NUMBER = "replace_magic_number"
    SIMPLIFY_CONDITIONAL = "simplify_conditional"
    REMOVE_DEAD_CODE = "remove_dead_code"
    APPLY_DESIGN_PATTERN = "apply_design_pattern"
    IMPROVE_DOCUMENTATION = "improve_documentation"


class Priority(Enum):
    """Prioridades de refatoração."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class DesignPattern(Enum):
    """Design patterns detectáveis."""

    SINGLETON = "singleton"
    FACTORY = "factory"
    STRATEGY = "strategy"
    OBSERVER = "observer"
    DECORATOR = "decorator"
    ADAPTER = "adapter"
    BUILDER = "builder"
    COMMAND = "command"


@dataclass
class RefactoringSuggestion:
    """Sugestão de refatoração."""

    file_path: str
    line_number: int
    refactoring_type: RefactoringType
    priority: Priority
    description: str
    rationale: str
    estimated_effort_hours: float
    estimated_benefit_score: float
    roi_percentage: float
    code_before: str
    code_after: str
    design_pattern: Optional[DesignPattern] = None
    dependencies: List[str] = None


@dataclass
class DesignPatternOpportunity:
    """Oportunidade de aplicação de design pattern."""

    pattern: DesignPattern
    file_path: str
    class_name: str
    confidence_score: float
    description: str
    implementation_guide: str
    estimated_effort: float


@dataclass
class RefactoringPlan:
    """Plano de refatoração completo."""

    file_path: str
    timestamp: datetime
    suggestions: List[RefactoringSuggestion]
    design_patterns: List[DesignPatternOpportunity]
    total_estimated_effort: float
    total_estimated_benefit: float
    overall_roi: float
    implementation_order: List[int]  # Índices das sugestões em ordem de implementação


class DesignPatternDetector:
    """Detector de oportunidades de design patterns."""

    def __init__(self):
        self.pattern_detectors = {
            DesignPattern.SINGLETON: self._detect_singleton_opportunity,
            DesignPattern.FACTORY: self._detect_factory_opportunity,
            DesignPattern.STRATEGY: self._detect_strategy_opportunity,
            DesignPattern.OBSERVER: self._detect_observer_opportunity,
            DesignPattern.DECORATOR: self._detect_decorator_opportunity,
            DesignPattern.ADAPTER: self._detect_adapter_opportunity,
            DesignPattern.BUILDER: self._detect_builder_opportunity,
            DesignPattern.COMMAND: self._detect_command_opportunity,
        }

    def detect_patterns(self, file_path: str) -> List[DesignPatternOpportunity]:
        """Detecta oportunidades de design patterns em um arquivo."""
        opportunities = []

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            tree = ast.parse(content)

            for pattern, detector in self.pattern_detectors.items():
                pattern_opportunities = detector(file_path, tree, content)
                opportunities.extend(pattern_opportunities)

        except Exception as e:
            print(f"Erro ao detectar patterns em {file_path}: {e}")

        return opportunities

    def _detect_singleton_opportunity(
        self, file_path: str, tree: ast.AST, content: str
    ) -> List[DesignPatternOpportunity]:
        """Detecta oportunidades para padrão Singleton."""
        opportunities = []

        classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]

        for cls in classes:
            # Procurar por classes que parecem ser singletons mal implementados
            has_instance_var = False
            has_init_check = False

            for node in ast.walk(cls):
                if isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name) and "instance" in target.id.lower():
                            has_instance_var = True

                if isinstance(node, ast.If):
                    # Verificar se há verificação de instância
                    if "instance" in ast.dump(node).lower():
                        has_init_check = True

            # Se tem variável de instância mas não tem verificação adequada
            if has_instance_var and not has_init_check:
                opportunities.append(
                    DesignPatternOpportunity(
                        pattern=DesignPattern.SINGLETON,
                        file_path=file_path,
                        class_name=cls.name,
                        confidence_score=0.7,
                        description=f"Classe {cls.name} parece implementar singleton de forma inadequada",
                        implementation_guide="Implementar padrão Singleton thread-safe com __new__ method",
                        estimated_effort=2.0,
                    )
                )

        return opportunities

    def _detect_factory_opportunity(
        self, file_path: str, tree: ast.AST, content: str
    ) -> List[DesignPatternOpportunity]:
        """Detecta oportunidades para padrão Factory."""
        opportunities = []

        functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]

        for func in functions:
            # Procurar por funções que criam objetos baseado em parâmetros
            if "create" in func.name.lower() or "make" in func.name.lower():
                has_conditional_creation = False

                for node in ast.walk(func):
                    if isinstance(node, ast.If):
                        # Verificar se há criação condicional de objetos
                        if_body = ast.dump(node)
                        if "Call" in if_body and ("(" in if_body):
                            has_conditional_creation = True
                            break

                if has_conditional_creation:
                    opportunities.append(
                        DesignPatternOpportunity(
                            pattern=DesignPattern.FACTORY,
                            file_path=file_path,
                            class_name=func.name,
                            confidence_score=0.6,
                            description=f"Função {func.name} pode se beneficiar do padrão Factory",
                            implementation_guide="Criar classe Factory com métodos específicos para cada tipo de objeto",
                            estimated_effort=3.0,
                        )
                    )

        return opportunities

    def _detect_strategy_opportunity(
        self, file_path: str, tree: ast.AST, content: str
    ) -> List[DesignPatternOpportunity]:
        """Detecta oportunidades para padrão Strategy."""
        opportunities = []

        classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]

        for cls in classes:
            methods = [node for node in cls.body if isinstance(node, ast.FunctionDef)]

            # Procurar por métodos com muitas condicionais (candidatos a Strategy)
            for method in methods:
                if_count = len([node for node in ast.walk(method) if isinstance(node, ast.If)])

                if if_count > 3:  # Muitas condicionais
                    opportunities.append(
                        DesignPatternOpportunity(
                            pattern=DesignPattern.STRATEGY,
                            file_path=file_path,
                            class_name=f"{cls.name}.{method.name}",
                            confidence_score=0.8,
                            description=f"Método {method.name} tem muitas condicionais ({if_count}), candidato a Strategy",
                            implementation_guide="Extrair cada branch condicional em uma classe Strategy separada",
                            estimated_effort=4.0,
                        )
                    )

        return opportunities

    def _detect_observer_opportunity(
        self, file_path: str, tree: ast.AST, content: str
    ) -> List[DesignPatternOpportunity]:
        """Detecta oportunidades para padrão Observer."""
        opportunities = []

        # Procurar por listas de callbacks ou listeners
        if (
            "callback" in content.lower()
            or "listener" in content.lower()
            or "notify" in content.lower()
        ):
            classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]

            for cls in classes:
                has_callback_list = False
                has_notify_method = False

                for node in ast.walk(cls):
                    if isinstance(node, ast.Assign):
                        if (
                            "callback" in ast.dump(node).lower()
                            or "listener" in ast.dump(node).lower()
                        ):
                            has_callback_list = True

                    if isinstance(node, ast.FunctionDef) and "notify" in node.name.lower():
                        has_notify_method = True

                if has_callback_list or has_notify_method:
                    opportunities.append(
                        DesignPatternOpportunity(
                            pattern=DesignPattern.OBSERVER,
                            file_path=file_path,
                            class_name=cls.name,
                            confidence_score=0.7,
                            description=f"Classe {cls.name} implementa notificação manual, candidata a Observer",
                            implementation_guide="Implementar padrão Observer com Subject e Observer abstratos",
                            estimated_effort=3.5,
                        )
                    )

        return opportunities

    def _detect_decorator_opportunity(
        self, file_path: str, tree: ast.AST, content: str
    ) -> List[DesignPatternOpportunity]:
        """Detecta oportunidades para padrão Decorator."""
        opportunities = []

        # Procurar por funções que modificam comportamento de outras
        functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]

        for func in functions:
            # Verificar se função recebe outra função como parâmetro
            if len(func.args.args) > 0:
                func_body = ast.dump(func)
                if "Call" in func_body and len(func.args.args) == 1:
                    # Possível wrapper function
                    opportunities.append(
                        DesignPatternOpportunity(
                            pattern=DesignPattern.DECORATOR,
                            file_path=file_path,
                            class_name=func.name,
                            confidence_score=0.5,
                            description=f"Função {func.name} pode ser um decorator",
                            implementation_guide="Converter para decorator usando @functools.wraps",
                            estimated_effort=1.5,
                        )
                    )

        return opportunities

    def _detect_adapter_opportunity(
        self, file_path: str, tree: ast.AST, content: str
    ) -> List[DesignPatternOpportunity]:
        """Detecta oportunidades para padrão Adapter."""
        opportunities = []

        # Procurar por classes que fazem conversão de interface
        if (
            "convert" in content.lower()
            or "adapt" in content.lower()
            or "wrapper" in content.lower()
        ):
            classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]

            for cls in classes:
                if "adapter" in cls.name.lower() or "wrapper" in cls.name.lower():
                    opportunities.append(
                        DesignPatternOpportunity(
                            pattern=DesignPattern.ADAPTER,
                            file_path=file_path,
                            class_name=cls.name,
                            confidence_score=0.8,
                            description=f"Classe {cls.name} parece implementar adaptação",
                            implementation_guide="Formalizar como padrão Adapter com interface clara",
                            estimated_effort=2.5,
                        )
                    )

        return opportunities

    def _detect_builder_opportunity(
        self, file_path: str, tree: ast.AST, content: str
    ) -> List[DesignPatternOpportunity]:
        """Detecta oportunidades para padrão Builder."""
        opportunities = []

        classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]

        for cls in classes:
            # Procurar por construtores com muitos parâmetros
            init_method = None
            for node in cls.body:
                if isinstance(node, ast.FunctionDef) and node.name == "__init__":
                    init_method = node
                    break

            if init_method and len(init_method.args.args) > 5:  # Muitos parâmetros
                opportunities.append(
                    DesignPatternOpportunity(
                        pattern=DesignPattern.BUILDER,
                        file_path=file_path,
                        class_name=cls.name,
                        confidence_score=0.7,
                        description=f"Classe {cls.name} tem construtor complexo ({len(init_method.args.args)} parâmetros)",
                        implementation_guide="Implementar padrão Builder para construção step-by-step",
                        estimated_effort=4.0,
                    )
                )

        return opportunities

    def _detect_command_opportunity(
        self, file_path: str, tree: ast.AST, content: str
    ) -> List[DesignPatternOpportunity]:
        """Detecta oportunidades para padrão Command."""
        opportunities = []

        # Procurar por estruturas que executam ações
        if (
            "execute" in content.lower()
            or "command" in content.lower()
            or "action" in content.lower()
        ):
            classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]

            for cls in classes:
                has_execute = False
                for node in cls.body:
                    if isinstance(node, ast.FunctionDef) and "execute" in node.name.lower():
                        has_execute = True
                        break

                if has_execute:
                    opportunities.append(
                        DesignPatternOpportunity(
                            pattern=DesignPattern.COMMAND,
                            file_path=file_path,
                            class_name=cls.name,
                            confidence_score=0.6,
                            description=f"Classe {cls.name} implementa execução, candidata a Command",
                            implementation_guide="Formalizar como padrão Command com interface Command",
                            estimated_effort=2.0,
                        )
                    )

        return opportunities


class RefactoringAnalyzer:
    """Analisador de oportunidades de refatoração."""

    def __init__(self):
        self.pattern_detector = DesignPatternDetector()

    def analyze_file(
        self, file_path: str, maintainability_report: MaintainabilityReport
    ) -> List[RefactoringSuggestion]:
        """Analisa arquivo e gera sugestões de refatoração."""
        suggestions = []

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            tree = ast.parse(content)

            # Analisar diferentes tipos de problemas
            suggestions.extend(
                self._analyze_complexity_issues(file_path, tree, content, maintainability_report)
            )
            suggestions.extend(
                self._analyze_code_smells(file_path, tree, content, maintainability_report)
            )
            suggestions.extend(
                self._analyze_documentation_issues(file_path, tree, content, maintainability_report)
            )
            suggestions.extend(self._analyze_naming_issues(file_path, tree, content))
            suggestions.extend(self._analyze_structure_issues(file_path, tree, content))

        except Exception as e:
            print(f"Erro ao analisar refatorações para {file_path}: {e}")

        return suggestions

    def _analyze_complexity_issues(
        self, file_path: str, tree: ast.AST, content: str, report: MaintainabilityReport
    ) -> List[RefactoringSuggestion]:
        """Analisa problemas de complexidade."""
        suggestions = []

        if report.complexity_metrics.cyclomatic_complexity > 10:
            # Sugerir extração de métodos
            functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]

            for func in functions:
                func_complexity = len(
                    [n for n in ast.walk(func) if isinstance(n, (ast.If, ast.While, ast.For))]
                )

                if func_complexity > 5:
                    suggestions.append(
                        RefactoringSuggestion(
                            file_path=file_path,
                            line_number=func.lineno,
                            refactoring_type=RefactoringType.EXTRACT_METHOD,
                            priority=Priority.HIGH,
                            description=f"Extrair método da função {func.name} (complexidade: {func_complexity})",
                            rationale="Reduzir complexidade ciclomática e melhorar legibilidade",
                            estimated_effort_hours=2.0,
                            estimated_benefit_score=8.0,
                            roi_percentage=300.0,
                            code_before=f"def {func.name}(...):\n    # Código complexo com {func_complexity} condicionais",
                            code_after=f"def {func.name}(...):\n    # Código simplificado\n    self._extracted_method()\n\ndef _extracted_method(self):\n    # Lógica extraída",
                        )
                    )

        if report.complexity_metrics.nesting_depth > 4:
            suggestions.append(
                RefactoringSuggestion(
                    file_path=file_path,
                    line_number=1,
                    refactoring_type=RefactoringType.SIMPLIFY_CONDITIONAL,
                    priority=Priority.MEDIUM,
                    description=f"Simplificar condicionais aninhadas (profundidade: {report.complexity_metrics.nesting_depth})",
                    rationale="Reduzir profundidade de aninhamento usando early returns",
                    estimated_effort_hours=1.5,
                    estimated_benefit_score=6.0,
                    roi_percentage=300.0,
                    code_before="if condition1:\n    if condition2:\n        if condition3:\n            # deep nesting",
                    code_after="if not condition1:\n    return\nif not condition2:\n    return\nif not condition3:\n    return\n# flat code",
                )
            )

        return suggestions

    def _analyze_code_smells(
        self, file_path: str, tree: ast.AST, content: str, report: MaintainabilityReport
    ) -> List[RefactoringSuggestion]:
        """Analisa code smells."""
        suggestions = []

        # Magic numbers
        magic_numbers = re.findall(r"\\b\\d{2,}\\b", content)
        if len(magic_numbers) > 3:
            suggestions.append(
                RefactoringSuggestion(
                    file_path=file_path,
                    line_number=1,
                    refactoring_type=RefactoringType.REPLACE_MAGIC_NUMBER,
                    priority=Priority.LOW,
                    description=f"Substituir {len(magic_numbers)} números mágicos por constantes nomeadas",
                    rationale="Melhorar legibilidade e manutenibilidade do código",
                    estimated_effort_hours=0.5,
                    estimated_benefit_score=4.0,
                    roi_percentage=700.0,
                    code_before="if value > 42:\n    return value * 3.14159",
                    code_after="MAX_THRESHOLD = 42\nPI = 3.14159\n\nif value > MAX_THRESHOLD:\n    return value * PI",
                )
            )

        # Long parameter lists
        functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        for func in functions:
            param_count = len(func.args.args)
            if param_count > 5:
                suggestions.append(
                    RefactoringSuggestion(
                        file_path=file_path,
                        line_number=func.lineno,
                        refactoring_type=RefactoringType.INTRODUCE_PARAMETER_OBJECT,
                        priority=Priority.MEDIUM,
                        description=f"Introduzir objeto de parâmetros para {func.name} ({param_count} parâmetros)",
                        rationale="Reduzir acoplamento e melhorar legibilidade da interface",
                        estimated_effort_hours=2.5,
                        estimated_benefit_score=7.0,
                        roi_percentage=180.0,
                        code_before=f"def {func.name}(self, param1, param2, param3, param4, param5, param6):",
                        code_after=f"def {func.name}(self, config: {func.name.title()}Config):",
                    )
                )

        # Large classes
        classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        for cls in classes:
            method_count = len([n for n in cls.body if isinstance(n, ast.FunctionDef)])
            if method_count > 15:
                suggestions.append(
                    RefactoringSuggestion(
                        file_path=file_path,
                        line_number=cls.lineno,
                        refactoring_type=RefactoringType.EXTRACT_CLASS,
                        priority=Priority.HIGH,
                        description=f"Extrair classe da {cls.name} ({method_count} métodos)",
                        rationale="Reduzir responsabilidades e melhorar coesão",
                        estimated_effort_hours=6.0,
                        estimated_benefit_score=9.0,
                        roi_percentage=150.0,
                        code_before=f"class {cls.name}:\n    # {method_count} métodos com responsabilidades mistas",
                        code_after=f"class {cls.name}:\n    # Responsabilidades principais\n\nclass {cls.name}Helper:\n    # Responsabilidades extraídas",
                    )
                )

        return suggestions

    def _analyze_documentation_issues(
        self, file_path: str, tree: ast.AST, content: str, report: MaintainabilityReport
    ) -> List[RefactoringSuggestion]:
        """Analisa problemas de documentação."""
        suggestions = []

        if report.documentation_metrics.coverage_percentage < 80:
            undocumented = report.documentation_metrics.undocumented_functions

            suggestions.append(
                RefactoringSuggestion(
                    file_path=file_path,
                    line_number=1,
                    refactoring_type=RefactoringType.IMPROVE_DOCUMENTATION,
                    priority=Priority.MEDIUM,
                    description=f"Adicionar documentação a {undocumented} funções não documentadas",
                    rationale="Melhorar manutenibilidade e compreensão do código",
                    estimated_effort_hours=undocumented * 0.3,
                    estimated_benefit_score=6.0,
                    roi_percentage=400.0,
                    code_before="def function_name(param1, param2):\n    # Sem documentação\n    return result",
                    code_after='def function_name(param1, param2):\n    """Descrição da função.\n    \n    Args:\n        param1: Descrição do parâmetro\n        param2: Descrição do parâmetro\n    \n    Returns:\n        Descrição do retorno\n    """\n    return result',
                )
            )

        return suggestions

    def _analyze_naming_issues(
        self, file_path: str, tree: ast.AST, content: str
    ) -> List[RefactoringSuggestion]:
        """Analisa problemas de nomenclatura."""
        suggestions = []

        # Variáveis com nomes muito curtos
        short_names = re.findall(r"\\b[a-z]\\b", content)
        if len(short_names) > 5:
            suggestions.append(
                RefactoringSuggestion(
                    file_path=file_path,
                    line_number=1,
                    refactoring_type=RefactoringType.RENAME_VARIABLE,
                    priority=Priority.LOW,
                    description=f"Renomear {len(short_names)} variáveis com nomes muito curtos",
                    rationale="Melhorar legibilidade e expressividade do código",
                    estimated_effort_hours=1.0,
                    estimated_benefit_score=3.0,
                    roi_percentage=200.0,
                    code_before="for i in items:\n    x = process(i)\n    y = transform(x)",
                    code_after="for item in items:\n    processed_item = process(item)\n    transformed_result = transform(processed_item)",
                )
            )

        return suggestions

    def _analyze_structure_issues(
        self, file_path: str, tree: ast.AST, content: str
    ) -> List[RefactoringSuggestion]:
        """Analisa problemas estruturais."""
        suggestions = []

        # Dead code (imports não utilizados)
        imports = [
            node for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))
        ]
        if len(imports) > 10:  # Heurística simples
            suggestions.append(
                RefactoringSuggestion(
                    file_path=file_path,
                    line_number=1,
                    refactoring_type=RefactoringType.REMOVE_DEAD_CODE,
                    priority=Priority.LOW,
                    description="Remover imports não utilizados",
                    rationale="Reduzir clutter e melhorar tempo de carregamento",
                    estimated_effort_hours=0.5,
                    estimated_benefit_score=2.0,
                    roi_percentage=300.0,
                    code_before="import unused_module\nimport another_unused\nfrom package import unused_function",
                    code_after="# Imports limpos - apenas os necessários",
                )
            )

        return suggestions

    def calculate_roi(self, suggestion: RefactoringSuggestion) -> float:
        """Calcula ROI de uma sugestão de refatoração."""
        if suggestion.estimated_effort_hours == 0:
            return 0.0

        # ROI = (Benefício - Custo) / Custo * 100
        # Assumindo custo de R$ 100/hora para desenvolvedor
        cost = suggestion.estimated_effort_hours * 100
        benefit = suggestion.estimated_benefit_score * 50  # Benefício em R$

        roi = ((benefit - cost) / cost) * 100
        return max(roi, -100)  # Limitar ROI mínimo em -100%


class RefactoringPlanGenerator:
    """Gerador de planos de refatoração."""

    def __init__(self):
        self.analyzer = RefactoringAnalyzer()
        self.pattern_detector = DesignPatternDetector()
        self.metrics_system = MaintainabilityMetricsSystem()

    def generate_plan(self, file_path: str) -> RefactoringPlan:
        """Gera plano completo de refatoração para um arquivo."""
        print(f"🔧 Gerando plano de refatoração para: {file_path}")

        # Obter métricas de manutenibilidade
        maintainability_report = self.metrics_system.analyze_file(file_path)

        # Gerar sugestões de refatoração
        suggestions = self.analyzer.analyze_file(file_path, maintainability_report)

        # Detectar oportunidades de design patterns
        design_patterns = self.pattern_detector.detect_patterns(file_path)

        # Calcular ROI para cada sugestão
        for suggestion in suggestions:
            suggestion.roi_percentage = self.analyzer.calculate_roi(suggestion)

        # Filtrar sugestões com ROI positivo (threshold 40%)
        filtered_suggestions = [s for s in suggestions if s.roi_percentage >= 40]

        # Calcular totais
        total_effort = sum(s.estimated_effort_hours for s in filtered_suggestions)
        total_benefit = sum(s.estimated_benefit_score for s in filtered_suggestions)
        overall_roi = (total_benefit / max(total_effort, 0.1)) * 100 if total_effort > 0 else 0

        # Determinar ordem de implementação (por ROI decrescente)
        sorted_suggestions = sorted(
            filtered_suggestions, key=lambda x: x.roi_percentage, reverse=True
        )
        implementation_order = [filtered_suggestions.index(s) for s in sorted_suggestions]

        return RefactoringPlan(
            file_path=file_path,
            timestamp=datetime.now(),
            suggestions=filtered_suggestions,
            design_patterns=design_patterns,
            total_estimated_effort=total_effort,
            total_estimated_benefit=total_benefit,
            overall_roi=overall_roi,
            implementation_order=implementation_order,
        )

    def generate_directory_plan(self, directory_path: str) -> List[RefactoringPlan]:
        """Gera planos de refatoração para todos os arquivos Python em um diretório."""
        plans = []
        directory = Path(directory_path)

        print(f"🔍 Gerando planos de refatoração para diretório: {directory_path}")

        python_files = list(directory.rglob("*.py"))

        for file_path in python_files:
            try:
                plan = self.generate_plan(str(file_path))
                if plan.suggestions or plan.design_patterns:  # Apenas planos com sugestões
                    plans.append(plan)
            except Exception as e:
                print(f"⚠️  Erro ao gerar plano para {file_path}: {e}")

        print(f"✅ Planos gerados: {len(plans)} arquivos com sugestões")
        return plans

    def save_plans(self, plans: List[RefactoringPlan], output_file: str):
        """Salva planos de refatoração em arquivo JSON."""
        plans_data = []

        for plan in plans:
            plan_dict = asdict(plan)
            plan_dict["timestamp"] = plan_dict["timestamp"].isoformat()

            # Converter enums para strings
            for suggestion in plan_dict["suggestions"]:
                suggestion["refactoring_type"] = (
                    suggestion["refactoring_type"].value
                    if hasattr(suggestion["refactoring_type"], "value")
                    else str(suggestion["refactoring_type"])
                )
                suggestion["priority"] = (
                    suggestion["priority"].value
                    if hasattr(suggestion["priority"], "value")
                    else str(suggestion["priority"])
                )
                if suggestion["design_pattern"]:
                    suggestion["design_pattern"] = (
                        suggestion["design_pattern"].value
                        if hasattr(suggestion["design_pattern"], "value")
                        else str(suggestion["design_pattern"])
                    )

            for pattern in plan_dict["design_patterns"]:
                pattern["pattern"] = (
                    pattern["pattern"].value
                    if hasattr(pattern["pattern"], "value")
                    else str(pattern["pattern"])
                )

            plans_data.append(plan_dict)

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(plans_data, f, indent=2, ensure_ascii=False)

        print(f"💾 Planos de refatoração salvos em: {output_file}")

    def generate_summary_report(self, plans: List[RefactoringPlan]) -> Dict[str, Any]:
        """Gera relatório resumo dos planos de refatoração."""
        if not plans:
            return {}

        # Estatísticas gerais
        total_suggestions = sum(len(p.suggestions) for p in plans)
        total_patterns = sum(len(p.design_patterns) for p in plans)
        total_effort = sum(p.total_estimated_effort for p in plans)
        total_benefit = sum(p.total_estimated_benefit for p in plans)
        avg_roi = sum(p.overall_roi for p in plans) / len(plans)

        # Contar tipos de refatoração
        refactoring_counts = {}
        for plan in plans:
            for suggestion in plan.suggestions:
                ref_type = suggestion.refactoring_type.value
                refactoring_counts[ref_type] = refactoring_counts.get(ref_type, 0) + 1

        # Contar design patterns
        pattern_counts = {}
        for plan in plans:
            for pattern in plan.design_patterns:
                pattern_name = pattern.pattern.value
                pattern_counts[pattern_name] = pattern_counts.get(pattern_name, 0) + 1

        # Identificar arquivos com maior ROI
        high_roi_files = [
            {"file": p.file_path, "roi": p.overall_roi, "suggestions": len(p.suggestions)}
            for p in plans
            if p.overall_roi > 200
        ]
        high_roi_files.sort(key=lambda x: x["roi"], reverse=True)

        return {
            "summary": {
                "total_files_analyzed": len(plans),
                "total_suggestions": total_suggestions,
                "total_design_patterns": total_patterns,
                "total_estimated_effort_hours": round(total_effort, 1),
                "total_estimated_benefit": round(total_benefit, 1),
                "average_roi_percentage": round(avg_roi, 1),
            },
            "refactoring_types": refactoring_counts,
            "design_patterns": pattern_counts,
            "high_roi_opportunities": high_roi_files[:10],  # Top 10
            "recommendations": self._generate_top_recommendations(plans),
        }

    def _generate_top_recommendations(self, plans: List[RefactoringPlan]) -> List[str]:
        """Gera principais recomendações baseadas nos planos."""
        recommendations = []

        # Contar prioridades
        priority_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for plan in plans:
            for suggestion in plan.suggestions:
                priority_counts[suggestion.priority.value] += 1

        # Gerar recomendações baseadas nas prioridades
        if priority_counts["critical"] > 0:
            recommendations.append(
                f"Priorizar {priority_counts['critical']} refatorações críticas imediatamente"
            )

        if priority_counts["high"] > 5:
            recommendations.append(
                f"Planejar {priority_counts['high']} refatorações de alta prioridade para próximo sprint"
            )

        # Recomendações baseadas em ROI
        high_roi_count = len([p for p in plans if p.overall_roi > 300])
        if high_roi_count > 0:
            recommendations.append(
                f"Focar em {high_roi_count} arquivos com ROI > 300% para máximo impacto"
            )

        # Recomendações baseadas em design patterns
        total_patterns = sum(len(p.design_patterns) for p in plans)
        if total_patterns > 0:
            recommendations.append(
                f"Considerar implementação de {total_patterns} design patterns identificados"
            )

        return recommendations[:5]  # Top 5 recomendações


def main():
    """Função principal para teste do sistema."""
    plan_generator = RefactoringPlanGenerator()

    # Gerar planos para diretório src/agent_tools
    plans = plan_generator.generate_directory_plan("src/agent_tools")

    # Gerar relatório resumo
    summary = plan_generator.generate_summary_report(plans)

    # Salvar planos
    plan_generator.save_plans(plans, "refactoring_plans_report.json")

    # Exibir resumo
    print("\n" + "=" * 60)
    print("RESUMO DOS PLANOS DE REFATORAÇÃO")
    print("=" * 60)

    if summary:
        print(f"📊 Arquivos analisados: {summary['summary']['total_files_analyzed']}")
        print(f"🔧 Total de sugestões: {summary['summary']['total_suggestions']}")
        print(f"🎨 Design patterns identificados: {summary['summary']['total_design_patterns']}")
        print(f"⏱️  Esforço total estimado: {summary['summary']['total_estimated_effort_hours']}h")
        print(f"💰 Benefício total estimado: {summary['summary']['total_estimated_benefit']}")
        print(f"📈 ROI médio: {summary['summary']['average_roi_percentage']:.1f}%")

        print(f"\n🔧 Tipos de refatoração mais comuns:")
        for ref_type, count in sorted(
            summary["refactoring_types"].items(), key=lambda x: x[1], reverse=True
        )[:5]:
            print(f"   {ref_type}: {count} sugestões")

        if summary["design_patterns"]:
            print(f"\n🎨 Design patterns mais identificados:")
            for pattern, count in sorted(
                summary["design_patterns"].items(), key=lambda x: x[1], reverse=True
            ):
                print(f"   {pattern}: {count} oportunidades")

        if summary["high_roi_opportunities"]:
            print(f"\n💎 Oportunidades de alto ROI:")
            for opp in summary["high_roi_opportunities"][:3]:
                print(
                    f"   {Path(opp['file']).name}: {opp['roi']:.1f}% ROI ({opp['suggestions']} sugestões)"
                )

        print(f"\n💡 Principais recomendações:")
        for i, rec in enumerate(summary["recommendations"], 1):
            print(f"   {i}. {rec}")


if __name__ == "__main__":
    main()
