"""Testes unitários para sistema de manutenibilidade."""

import unittest
import tempfile
from pathlib import Path
from src.agent_tools.documentation.maintainability_analyzer import MaintainabilityAnalyzer
from src.agent_tools.documentation.refactoring_advisor import RefactoringAdvisor
from src.agent_tools.documentation.implementation_roadmap import (
    ImplementationRoadmapGenerator,
    Priority,
)


class TestMaintainabilitySystem(unittest.TestCase):
    """Testes para sistema de manutenibilidade."""

    def setUp(self):
        """Configurar ambiente de teste."""
        self.temp_dir = tempfile.mkdtemp()
        self.analyzer = MaintainabilityAnalyzer()
        self.advisor = RefactoringAdvisor()
        self.roadmap_gen = ImplementationRoadmapGenerator()
        self._create_test_files()

    def tearDown(self):
        """Limpar ambiente de teste."""
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_test_files(self):
        """Criar arquivos de teste."""
        # Arquivo Python com alta complexidade
        self.complex_file = Path(self.temp_dir) / "complex_code.py"
        self.complex_file.write_text(
            '''"""Módulo com código complexo."""

def complex_function(a, b, c, d, e, f):
    """Função com muitos parâmetros e alta complexidade."""
    if a > 0:
        if b > 0:
            if c > 0:
                if d > 0:
                    if e > 0:
                        return f * 100
                    else:
                        return f * 50
                else:
                    return f * 25
            else:
                return f * 10
        else:
            return f * 5
    else:
        return 0

class LargeClass:
    """Classe com muitos métodos."""

    def method1(self): pass
    def method2(self): pass
    def method3(self): pass
    def method4(self): pass
    def method5(self): pass
    def method6(self): pass
    def method7(self): pass
    def method8(self): pass
    def method9(self): pass
    def method10(self): pass
    def method11(self): pass
    def method12(self): pass
    def method13(self): pass
    def method14(self): pass
    def method15(self): pass
    def method16(self): pass
    def method17(self): pass
    def method18(self): pass
    def method19(self): pass
    def method20(self): pass
    def method21(self): pass

def function_with_magic_numbers():
    """Função com números mágicos."""
    result = 42 * 3.14159 + 1337
    if result > 9999:
        return 12345
    return result

def duplicate_line_function():
    """Função com linhas duplicadas."""
    print("This is a duplicate line")
    x = 1
    print("This is a duplicate line")
    y = 2
    print("This is a duplicate line")
    return x + y
''',
            encoding="utf-8",
        )

        # Arquivo Python bem estruturado
        self.good_file = Path(self.temp_dir) / "good_code.py"
        self.good_file.write_text(
            '''"""Módulo bem documentado e estruturado."""

class WellDesignedClass:
    """Classe bem projetada com responsabilidade única."""

    def __init__(self, value: int):
        """Inicializar com valor."""
        self.value = value

    def calculate(self) -> int:
        """Calcular resultado baseado no valor."""
        return self.value * 2

    def validate(self) -> bool:
        """Validar se valor é positivo."""
        return self.value > 0

def simple_function(x: int) -> int:
    """Função simples e bem documentada."""
    return x + 1

def another_documented_function(data: list) -> int:
    """Processar dados e retornar contagem."""
    return len([item for item in data if item is not None])
''',
            encoding="utf-8",
        )

        # Arquivo Markdown
        self.doc_file = Path(self.temp_dir) / "documentation.md"
        self.doc_file.write_text(
            """# Documentação do Projeto

## Visão Geral
Este projeto demonstra boas práticas de documentação.

## Exemplos
```python
def example():
    return "Hello, World!"
```

## Links
- [Documentação oficial](https://example.com)
- [Tutorial](tutorial.md)
""",
            encoding="utf-8",
        )

    def test_cyclomatic_complexity_calculation(self):
        """Testar cálculo de complexidade ciclomática."""
        content = self.complex_file.read_text(encoding="utf-8")
        complexity = self.analyzer.calculate_cyclomatic_complexity(content)

        self.assertIn("total_complexity", complexity)
        self.assertIn("functions", complexity)
        self.assertIn("average_complexity", complexity)

        # Função complexa deve ter alta complexidade
        self.assertGreater(complexity["total_complexity"], 5)
        self.assertIn("complex_function", complexity["functions"])
        self.assertGreater(complexity["functions"]["complex_function"], 5)

    def test_documentation_coverage_analysis(self):
        """Testar análise de cobertura de documentação."""
        files = [str(self.complex_file), str(self.good_file)]
        coverage = self.analyzer.calculate_documentation_coverage(files)

        self.assertIn("overall_coverage", coverage)
        self.assertIn("function_coverage", coverage)
        self.assertIn("class_coverage", coverage)
        self.assertIn("coverage_by_file", coverage)

        # Arquivo bem documentado deve ter melhor cobertura
        good_file_coverage = coverage["coverage_by_file"][str(self.good_file)]
        complex_file_coverage = coverage["coverage_by_file"][str(self.complex_file)]

        self.assertGreater(
            good_file_coverage["functions"]["documented"],
            complex_file_coverage["functions"]["documented"],
        )

    def test_code_smell_detection(self):
        """Testar detecção de code smells."""
        smells = self.analyzer.detect_code_smells(str(self.complex_file))

        self.assertIsInstance(smells, list)
        self.assertTrue(len(smells) > 0)

        # Verificar tipos de smells detectados
        smell_types = [smell["type"] for smell in smells]

        # Deve detectar função com muitos parâmetros
        self.assertIn("too_many_parameters", smell_types)

        # Deve detectar classe grande
        self.assertIn("large_class", smell_types)

        # Deve detectar números mágicos
        self.assertIn("magic_number", smell_types)

    def test_technical_debt_calculation(self):
        """Testar cálculo de technical debt."""
        files = [str(self.complex_file), str(self.good_file)]
        debt = self.analyzer.calculate_technical_debt(files)

        self.assertIn("total_debt", debt)
        self.assertIn("debt_by_file", debt)
        self.assertIn("debt_categories", debt)

        # Arquivo complexo deve ter mais debt
        complex_debt = debt["debt_by_file"][str(self.complex_file)]["debt_score"]
        good_debt = debt["debt_by_file"][str(self.good_file)]["debt_score"]

        self.assertGreater(complex_debt, good_debt)

    def test_maintainability_index_calculation(self):
        """Testar cálculo do índice de manutenibilidade."""
        complex_mi = self.analyzer.calculate_maintainability_index(str(self.complex_file))
        good_mi = self.analyzer.calculate_maintainability_index(str(self.good_file))

        # Índices devem estar no range 0-100
        self.assertGreaterEqual(complex_mi, 0)
        self.assertLessEqual(complex_mi, 100)
        self.assertGreaterEqual(good_mi, 0)
        self.assertLessEqual(good_mi, 100)

        # Código bem estruturado deve ter maior índice
        self.assertGreater(good_mi, complex_mi)

    def test_maintainability_report_generation(self):
        """Testar geração de relatório de manutenibilidade."""
        files = [str(self.complex_file), str(self.good_file)]
        report = self.analyzer.generate_maintainability_report(files)

        self.assertIn("overall_maintainability_score", report)
        self.assertIn("documentation_coverage", report)
        self.assertIn("technical_debt", report)
        self.assertIn("recommendations", report)

        # Score deve estar no range válido
        self.assertGreaterEqual(report["overall_maintainability_score"], 0)
        self.assertLessEqual(report["overall_maintainability_score"], 100)

        # Deve ter recomendações
        self.assertIsInstance(report["recommendations"], list)

    def test_refactoring_opportunity_analysis(self):
        """Testar análise de oportunidades de refatoração."""
        files = [str(self.complex_file)]
        opportunities = self.advisor.analyze_refactoring_opportunities(files)

        self.assertIn("total_opportunities", opportunities)
        self.assertIn("high_priority", opportunities)
        self.assertIn("all_opportunities", opportunities)

        # Deve encontrar oportunidades no arquivo complexo
        self.assertGreater(opportunities["total_opportunities"], 0)

        # Verificar estrutura das oportunidades
        for opp in opportunities["all_opportunities"]:
            self.assertIn("title", opp)
            self.assertIn("description", opp)
            self.assertIn("priority", opp)
            self.assertIn("roi_score", opp)

    def test_design_pattern_detection(self):
        """Testar detecção de oportunidades de design patterns."""
        # Criar arquivo com oportunidade de singleton
        singleton_file = Path(self.temp_dir) / "singleton_candidate.py"
        singleton_file.write_text(
            """
class ConfigManager:
    @staticmethod
    def get_config(): pass

    @staticmethod
    def set_config(): pass

    @staticmethod
    def validate_config(): pass

    @staticmethod
    def save_config(): pass
""",
            encoding="utf-8",
        )

        files = [str(singleton_file)]
        opportunities = self.advisor.analyze_refactoring_opportunities(files)

        # Deve detectar oportunidade de singleton
        pattern_opportunities = [
            opp for opp in opportunities["all_opportunities"] if opp.get("type") == "design_pattern"
        ]

        self.assertTrue(len(pattern_opportunities) > 0)

    def test_roi_calculation_for_refactoring(self):
        """Testar cálculo de ROI para refatorações."""
        mock_refactoring = {"expected_improvement": 60, "estimated_effort": "Médio"}

        roi = self.advisor.calculate_refactoring_roi(mock_refactoring)

        self.assertIn("estimated_hours", roi)
        self.assertIn("roi_percentage", roi)
        self.assertIn("payback_months", roi)
        self.assertIn("meets_threshold", roi)

        # ROI deve ser calculado corretamente
        self.assertIsInstance(roi["roi_percentage"], (int, float))

    def test_refactoring_roadmap_generation(self):
        """Testar geração de roadmap de refatoração."""
        files = [str(self.complex_file)]
        roadmap = self.advisor.generate_refactoring_roadmap(files)

        self.assertIn("total_opportunities", roadmap)
        self.assertIn("viable_opportunities", roadmap)
        self.assertIn("phases", roadmap)
        self.assertIn("overall_roi", roadmap)

        # Verificar estrutura das fases
        phases = roadmap["phases"]
        self.assertIn("phase_1_quick_wins", phases)
        self.assertIn("phase_2_medium_impact", phases)
        self.assertIn("phase_3_major_refactoring", phases)

    def test_implementation_roadmap_generation(self):
        """Testar geração de roadmap de implementação."""
        # Criar oportunidades mock
        opportunities = [
            {
                "title": "Refatorar função complexa",
                "description": "Reduzir complexidade ciclomática",
                "priority": "high",
                "estimated_effort": "Médio",
                "expected_improvement": 70,
                "type": "code_smell_refactoring",
            },
            {
                "title": "Aplicar padrão Strategy",
                "description": "Substituir condicionais por Strategy",
                "priority": "medium",
                "estimated_effort": "Alto",
                "expected_improvement": 60,
                "type": "design_pattern",
            },
        ]

        roadmap = self.roadmap_gen.generate_roadmap(opportunities)

        self.assertIn("roadmap", roadmap)
        self.assertIn("metrics", roadmap)
        self.assertIn("phases", roadmap)
        self.assertIn("timeline", roadmap)
        self.assertIn("resource_allocation", roadmap)

        # Verificar métricas
        metrics = roadmap["metrics"]
        self.assertIn("total_items", metrics)
        self.assertIn("total_estimated_hours", metrics)
        self.assertIn("roi_projection", metrics)

    def test_roadmap_priority_scoring(self):
        """Testar sistema de scoring de prioridade."""
        from src.agent_tools.documentation.implementation_roadmap import (
            RoadmapItem,
            ImplementationPhase,
        )

        # Criar itens com diferentes prioridades
        high_priority_item = RoadmapItem(
            id="item1",
            title="High Priority Item",
            description="Critical refactoring",
            category="refactoring",
            priority=Priority.HIGH,
            phase=ImplementationPhase.IMMEDIATE,
            estimated_hours=8.0,
            expected_benefit=80.0,
            dependencies=[],
            resources_required=["developer"],
            success_metrics=["Reduced complexity"],
            risks=[],
        )

        low_priority_item = RoadmapItem(
            id="item2",
            title="Low Priority Item",
            description="Minor optimization",
            category="optimization",
            priority=Priority.LOW,
            phase=ImplementationPhase.LONG_TERM,
            estimated_hours=40.0,
            expected_benefit=20.0,
            dependencies=[],
            resources_required=["developer"],
            success_metrics=["Minor improvement"],
            risks=[],
        )

        items = [low_priority_item, high_priority_item]  # Ordem inversa propositalmente
        prioritized = self.roadmap_gen._calculate_priority_scores(items)

        # Item de alta prioridade deve vir primeiro
        self.assertEqual(prioritized[0].id, "item1")
        self.assertEqual(prioritized[1].id, "item2")

    def test_resource_allocation_calculation(self):
        """Testar cálculo de alocação de recursos."""
        from src.agent_tools.documentation.implementation_roadmap import (
            RoadmapItem,
            ImplementationPhase,
        )

        items = [
            RoadmapItem(
                id="item1",
                title="Item 1",
                description="",
                category="",
                priority=Priority.HIGH,
                phase=ImplementationPhase.IMMEDIATE,
                estimated_hours=16.0,
                expected_benefit=50.0,
                dependencies=[],
                resources_required=["developer", "senior_developer"],
                success_metrics=[],
                risks=[],
            ),
            RoadmapItem(
                id="item2",
                title="Item 2",
                description="",
                category="",
                priority=Priority.MEDIUM,
                phase=ImplementationPhase.SHORT_TERM,
                estimated_hours=8.0,
                expected_benefit=30.0,
                dependencies=[],
                resources_required=["developer"],
                success_metrics=[],
                risks=[],
            ),
        ]

        allocation = self.roadmap_gen._calculate_resource_allocation(items)

        self.assertIn("resource_breakdown", allocation)
        self.assertIn("total_hours", allocation)

        # Verificar breakdown por recurso
        breakdown = allocation["resource_breakdown"]
        self.assertIn("developer", breakdown)
        self.assertEqual(breakdown["developer"]["total_hours"], 24.0)  # 16 + 8
        self.assertEqual(breakdown["developer"]["items"], 2)

    def test_risk_analysis(self):
        """Testar análise de riscos do roadmap."""
        from src.agent_tools.documentation.implementation_roadmap import (
            RoadmapItem,
            ImplementationPhase,
        )

        risky_item = RoadmapItem(
            id="risky",
            title="Risky Item",
            description="",
            category="",
            priority=Priority.HIGH,
            phase=ImplementationPhase.MEDIUM_TERM,
            estimated_hours=40.0,
            expected_benefit=60.0,
            dependencies=[],
            resources_required=["developer"],
            success_metrics=[],
            risks=["Alto esforço pode impactar cronograma", "Mudanças podem introduzir bugs"],
        )

        safe_item = RoadmapItem(
            id="safe",
            title="Safe Item",
            description="",
            category="",
            priority=Priority.LOW,
            phase=ImplementationPhase.IMMEDIATE,
            estimated_hours=4.0,
            expected_benefit=20.0,
            dependencies=[],
            resources_required=["developer"],
            success_metrics=[],
            risks=[],
        )

        items = [risky_item, safe_item]
        risk_analysis = self.roadmap_gen._analyze_roadmap_risks(items)

        self.assertIn("risk_categories", risk_analysis)
        self.assertIn("high_risk_items", risk_analysis)
        self.assertIn("overall_risk_level", risk_analysis)

        # Item arriscado deve estar na lista de alto risco
        high_risk_ids = [item["item"].id for item in risk_analysis["high_risk_items"]]
        self.assertIn("risky", high_risk_ids)


if __name__ == "__main__":
    unittest.main()
