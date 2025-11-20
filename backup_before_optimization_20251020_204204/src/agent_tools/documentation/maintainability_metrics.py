#!/usr/bin/env python3
"""
Sistema de Métricas de Manutenibilidade

Este módulo implementa cálculos quantitativos de manutenibilidade incluindo:
- Cyclomatic complexity para código
- Documentation coverage e quality scores
- Análise de technical debt baseada em code smells

Requisitos: 5.1, 5.2
"""

import ast
import re
import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import math


@dataclass
class ComplexityMetrics:
    """Métricas de complexidade de código."""
    cyclomatic_complexity: int
    cognitive_complexity: int
    nesting_depth: int
    function_count: int
    class_count: int
    lines_of_code: int
    comment_ratio: float


@dataclass
class DocumentationMetrics:
    """Métricas de cobertura e qualidade da documentação."""
    coverage_percentage: float
    quality_score: float
    completeness_score: float
    consistency_score: float
    accessibility_score: float
    total_docs: int
    documented_functions: int
    undocumented_functions: int


@dataclass
class TechnicalDebtMetrics:
    """Métricas de débito técnico."""
    debt_score: float
    code_smells_count: int
    duplication_percentage: float
    maintainability_index: float
    refactoring_priority: str
    estimated_hours_to_fix: float
    debt_categories: Dict[str, int]


@dataclass
class MaintainabilityReport:
    """Relatório completo de manutenibilidade."""
    file_path: str
    timestamp: datetime
    complexity_metrics: ComplexityMetrics
    documentation_metrics: DocumentationMetrics
    technical_debt_metrics: TechnicalDebtMetrics
    overall_maintainability_score: float
    recommendations: List[str]


class CyclomaticComplexityAnalyzer(ast.NodeVisitor):
    """Analisador de complexidade ciclomática usando AST."""
    
    def __init__(self):
        self.complexity = 1  # Complexidade base
        self.nesting_depth = 0
        self.max_nesting = 0
        self.function_count = 0
        self.class_count = 0
    
    def visit_FunctionDef(self, node):
        """Visita definições de função."""
        self.function_count += 1
        old_complexity = self.complexity
        self.complexity = 1  # Reset para função
        
        self.nesting_depth += 1
        self.max_nesting = max(self.max_nesting, self.nesting_depth)
        
        self.generic_visit(node)
        
        self.nesting_depth -= 1
        function_complexity = self.complexity
        self.complexity = old_complexity + function_complexity - 1
        
        return function_complexity
    
    def visit_AsyncFunctionDef(self, node):
        """Visita definições de função assíncrona."""
        return self.visit_FunctionDef(node)
    
    def visit_ClassDef(self, node):
        """Visita definições de classe."""
        self.class_count += 1
        self.generic_visit(node)
    
    def visit_If(self, node):
        """Visita declarações if."""
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_While(self, node):
        """Visita loops while."""
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_For(self, node):
        """Visita loops for."""
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_Try(self, node):
        """Visita blocos try/except."""
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_ExceptHandler(self, node):
        """Visita handlers de exceção."""
        self.complexity += 1
        self.generic_visit(node)
    
    def visit_With(self, node):
        """Visita declarações with."""
        self.complexity += 1
        self.generic_visit(node)


class DocumentationAnalyzer:
    """Analisador de cobertura e qualidade da documentação."""
    
    def __init__(self):
        self.docstring_patterns = [
            r'""".*?"""',
            r"'''.*?'''",
            r'#.*?$'
        ]
    
    def analyze_python_file(self, file_path: str) -> DocumentationMetrics:
        """Analisa documentação em arquivo Python."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            # Contar funções e classes
            functions = [node for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
            classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
            
            # Contar funções documentadas
            documented_functions = 0
            for func in functions:
                if ast.get_docstring(func):
                    documented_functions += 1
            
            # Contar classes documentadas
            documented_classes = 0
            for cls in classes:
                if ast.get_docstring(cls):
                    documented_classes += 1
            
            total_items = len(functions) + len(classes)
            documented_items = documented_functions + documented_classes
            
            # Calcular métricas
            coverage = (documented_items / total_items * 100) if total_items > 0 else 0
            quality_score = self._calculate_quality_score(content, functions, classes)
            completeness_score = self._calculate_completeness_score(functions, classes)
            consistency_score = self._calculate_consistency_score(content)
            accessibility_score = self._calculate_accessibility_score(content)
            
            return DocumentationMetrics(
                coverage_percentage=coverage,
                quality_score=quality_score,
                completeness_score=completeness_score,
                consistency_score=consistency_score,
                accessibility_score=accessibility_score,
                total_docs=documented_items,
                documented_functions=documented_functions,
                undocumented_functions=len(functions) - documented_functions
            )
            
        except Exception as e:
            print(f"Erro ao analisar documentação de {file_path}: {e}")
            return DocumentationMetrics(0, 0, 0, 0, 0, 0, 0, 0)
    
    def _calculate_quality_score(self, content: str, functions: List, classes: List) -> float:
        """Calcula score de qualidade da documentação."""
        score = 0.0
        total_checks = 0
        
        # Verificar presença de docstrings detalhadas
        for func in functions:
            docstring = ast.get_docstring(func)
            if docstring:
                total_checks += 1
                if len(docstring) > 50:  # Docstring substancial
                    score += 1
                if 'Args:' in docstring or 'Parameters:' in docstring:
                    score += 0.5
                if 'Returns:' in docstring or 'Return:' in docstring:
                    score += 0.5
                if 'Raises:' in docstring or 'Exceptions:' in docstring:
                    score += 0.3
        
        # Verificar comentários inline
        comment_lines = len(re.findall(r'^\s*#.*$', content, re.MULTILINE))
        total_lines = len(content.splitlines())
        comment_ratio = comment_lines / total_lines if total_lines > 0 else 0
        
        if comment_ratio > 0.1:  # Mais de 10% de comentários
            score += 2
        elif comment_ratio > 0.05:  # Mais de 5% de comentários
            score += 1
        
        return (score / max(total_checks + 2, 1)) * 100
    
    def _calculate_completeness_score(self, functions: List, classes: List) -> float:
        """Calcula score de completude da documentação."""
        total_items = len(functions) + len(classes)
        if total_items == 0:
            return 100.0
        
        complete_docs = 0
        
        for func in functions:
            docstring = ast.get_docstring(func)
            if docstring and len(docstring) > 20:
                complete_docs += 1
        
        for cls in classes:
            docstring = ast.get_docstring(cls)
            if docstring and len(docstring) > 20:
                complete_docs += 1
        
        return (complete_docs / total_items) * 100
    
    def _calculate_consistency_score(self, content: str) -> float:
        """Calcula score de consistência da documentação."""
        # Verificar padrões consistentes de documentação
        docstring_styles = {
            'triple_double': len(re.findall(r'""".*?"""', content, re.DOTALL)),
            'triple_single': len(re.findall(r"'''.*?'''", content, re.DOTALL))
        }
        
        total_docstrings = sum(docstring_styles.values())
        if total_docstrings == 0:
            return 100.0
        
        # Preferir um estilo consistente
        max_style_count = max(docstring_styles.values())
        consistency = (max_style_count / total_docstrings) * 100
        
        return consistency
    
    def _calculate_accessibility_score(self, content: str) -> float:
        """Calcula score de acessibilidade da documentação."""
        score = 0.0
        
        # Verificar presença de exemplos
        if 'Example:' in content or 'Examples:' in content:
            score += 25
        
        # Verificar presença de type hints
        if '->' in content:  # Return type hints
            score += 25
        
        if ': ' in content and ('int' in content or 'str' in content or 'List' in content):
            score += 25
        
        # Verificar clareza de linguagem
        if 'TODO' not in content and 'FIXME' not in content:
            score += 25
        
        return score


class TechnicalDebtAnalyzer:
    """Analisador de débito técnico baseado em code smells."""
    
    def __init__(self):
        self.code_smells = {
            'long_method': {'threshold': 50, 'weight': 2},
            'large_class': {'threshold': 500, 'weight': 3},
            'duplicate_code': {'threshold': 0.1, 'weight': 4},
            'complex_method': {'threshold': 10, 'weight': 3},
            'dead_code': {'threshold': 1, 'weight': 2},
            'magic_numbers': {'threshold': 5, 'weight': 1},
            'long_parameter_list': {'threshold': 5, 'weight': 2}
        }
    
    def analyze_file(self, file_path: str, complexity_metrics: ComplexityMetrics) -> TechnicalDebtMetrics:
        """Analisa débito técnico de um arquivo."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            # Detectar code smells
            smells = self._detect_code_smells(content, tree, complexity_metrics)
            
            # Calcular métricas de débito
            debt_score = self._calculate_debt_score(smells, complexity_metrics)
            maintainability_index = self._calculate_maintainability_index(complexity_metrics, debt_score)
            
            # Determinar prioridade de refatoração
            priority = self._determine_refactoring_priority(debt_score, maintainability_index)
            
            # Estimar horas para correção
            estimated_hours = self._estimate_fix_hours(smells, complexity_metrics)
            
            return TechnicalDebtMetrics(
                debt_score=debt_score,
                code_smells_count=sum(smells.values()),
                duplication_percentage=self._calculate_duplication_percentage(content),
                maintainability_index=maintainability_index,
                refactoring_priority=priority,
                estimated_hours_to_fix=estimated_hours,
                debt_categories=smells
            )
            
        except Exception as e:
            print(f"Erro ao analisar débito técnico de {file_path}: {e}")
            return TechnicalDebtMetrics(0, 0, 0, 100, 'low', 0, {})
    
    def _detect_code_smells(self, content: str, tree: ast.AST, complexity: ComplexityMetrics) -> Dict[str, int]:
        """Detecta code smells no código."""
        smells = {}
        
        # Long methods
        functions = [node for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        long_methods = 0
        for func in functions:
            func_lines = func.end_lineno - func.lineno if hasattr(func, 'end_lineno') else 0
            if func_lines > self.code_smells['long_method']['threshold']:
                long_methods += 1
        smells['long_method'] = long_methods
        
        # Large classes
        classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        large_classes = 0
        for cls in classes:
            cls_lines = cls.end_lineno - cls.lineno if hasattr(cls, 'end_lineno') else 0
            if cls_lines > self.code_smells['large_class']['threshold']:
                large_classes += 1
        smells['large_class'] = large_classes
        
        # Complex methods (baseado na complexidade ciclomática)
        complex_methods = 0
        if complexity.cyclomatic_complexity > self.code_smells['complex_method']['threshold']:
            complex_methods = 1
        smells['complex_method'] = complex_methods
        
        # Magic numbers
        magic_numbers = len(re.findall(r'\\b\\d{2,}\\b', content))
        smells['magic_numbers'] = min(magic_numbers, 10)  # Cap em 10
        
        # Long parameter lists
        long_param_lists = 0
        for func in functions:
            param_count = len(func.args.args) + len(func.args.kwonlyargs)
            if param_count > self.code_smells['long_parameter_list']['threshold']:
                long_param_lists += 1
        smells['long_parameter_list'] = long_param_lists
        
        # Dead code (aproximação baseada em imports não utilizados)
        imports = [node for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))]
        dead_code = max(0, len(imports) - 10)  # Heurística simples
        smells['dead_code'] = min(dead_code, 5)  # Cap em 5
        
        return smells
    
    def _calculate_debt_score(self, smells: Dict[str, int], complexity: ComplexityMetrics) -> float:
        """Calcula score de débito técnico."""
        debt_score = 0.0
        
        # Somar débito baseado em code smells
        for smell_type, count in smells.items():
            if smell_type in self.code_smells:
                weight = self.code_smells[smell_type]['weight']
                debt_score += count * weight
        
        # Adicionar débito baseado em complexidade
        if complexity.cyclomatic_complexity > 10:
            debt_score += (complexity.cyclomatic_complexity - 10) * 0.5
        
        if complexity.nesting_depth > 4:
            debt_score += (complexity.nesting_depth - 4) * 2
        
        # Normalizar para escala 0-100
        normalized_score = min(debt_score * 2, 100)
        
        return normalized_score
    
    def _calculate_maintainability_index(self, complexity: ComplexityMetrics, debt_score: float) -> float:
        """Calcula índice de manutenibilidade."""
        # Fórmula baseada no Maintainability Index padrão
        # MI = 171 - 5.2 * ln(Halstead Volume) - 0.23 * (Cyclomatic Complexity) - 16.2 * ln(Lines of Code)
        
        # Simplificação usando métricas disponíveis
        loc = max(complexity.lines_of_code, 1)
        cc = max(complexity.cyclomatic_complexity, 1)
        
        # Versão simplificada
        mi = 171 - 0.23 * cc - 16.2 * math.log(loc) - debt_score * 0.5
        
        # Normalizar para 0-100
        mi = max(0, min(100, mi))
        
        return mi
    
    def _determine_refactoring_priority(self, debt_score: float, maintainability_index: float) -> str:
        """Determina prioridade de refatoração."""
        if debt_score > 70 or maintainability_index < 30:
            return 'critical'
        elif debt_score > 50 or maintainability_index < 50:
            return 'high'
        elif debt_score > 30 or maintainability_index < 70:
            return 'medium'
        else:
            return 'low'
    
    def _estimate_fix_hours(self, smells: Dict[str, int], complexity: ComplexityMetrics) -> float:
        """Estima horas necessárias para correção."""
        hours = 0.0
        
        # Horas baseadas em code smells
        smell_hours = {
            'long_method': 2,
            'large_class': 4,
            'complex_method': 3,
            'magic_numbers': 0.5,
            'long_parameter_list': 1,
            'dead_code': 0.5
        }
        
        for smell_type, count in smells.items():
            if smell_type in smell_hours:
                hours += count * smell_hours[smell_type]
        
        # Horas adicionais baseadas em complexidade
        if complexity.cyclomatic_complexity > 15:
            hours += (complexity.cyclomatic_complexity - 15) * 0.5
        
        return round(hours, 1)
    
    def _calculate_duplication_percentage(self, content: str) -> float:
        """Calcula porcentagem aproximada de duplicação."""
        lines = content.splitlines()
        unique_lines = set(line.strip() for line in lines if line.strip())
        
        if len(lines) == 0:
            return 0.0
        
        duplication = (1 - len(unique_lines) / len(lines)) * 100
        return round(duplication, 2)


class MaintainabilityMetricsSystem:
    """Sistema principal de métricas de manutenibilidade."""
    
    def __init__(self):
        self.complexity_analyzer = CyclomaticComplexityAnalyzer()
        self.documentation_analyzer = DocumentationAnalyzer()
        self.debt_analyzer = TechnicalDebtAnalyzer()
    
    def analyze_file(self, file_path: str) -> MaintainabilityReport:
        """Analisa manutenibilidade de um arquivo."""
        print(f"📊 Analisando manutenibilidade: {file_path}")
        
        # Análise de complexidade
        complexity_metrics = self._analyze_complexity(file_path)
        
        # Análise de documentação
        documentation_metrics = self.documentation_analyzer.analyze_python_file(file_path)
        
        # Análise de débito técnico
        debt_metrics = self.debt_analyzer.analyze_file(file_path, complexity_metrics)
        
        # Calcular score geral de manutenibilidade
        overall_score = self._calculate_overall_score(
            complexity_metrics, documentation_metrics, debt_metrics
        )
        
        # Gerar recomendações
        recommendations = self._generate_recommendations(
            complexity_metrics, documentation_metrics, debt_metrics
        )
        
        return MaintainabilityReport(
            file_path=file_path,
            timestamp=datetime.now(),
            complexity_metrics=complexity_metrics,
            documentation_metrics=documentation_metrics,
            technical_debt_metrics=debt_metrics,
            overall_maintainability_score=overall_score,
            recommendations=recommendations
        )
    
    def _analyze_complexity(self, file_path: str) -> ComplexityMetrics:
        """Analisa complexidade de um arquivo."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            # Reset analyzer
            self.complexity_analyzer = CyclomaticComplexityAnalyzer()
            self.complexity_analyzer.visit(tree)
            
            # Contar linhas de código
            lines = content.splitlines()
            code_lines = [line for line in lines if line.strip() and not line.strip().startswith('#')]
            
            # Calcular ratio de comentários
            comment_lines = [line for line in lines if line.strip().startswith('#')]
            comment_ratio = len(comment_lines) / len(lines) if lines else 0
            
            return ComplexityMetrics(
                cyclomatic_complexity=self.complexity_analyzer.complexity,
                cognitive_complexity=self.complexity_analyzer.complexity,  # Simplificação
                nesting_depth=self.complexity_analyzer.max_nesting,
                function_count=self.complexity_analyzer.function_count,
                class_count=self.complexity_analyzer.class_count,
                lines_of_code=len(code_lines),
                comment_ratio=comment_ratio
            )
            
        except Exception as e:
            print(f"Erro ao analisar complexidade de {file_path}: {e}")
            return ComplexityMetrics(1, 1, 0, 0, 0, 0, 0.0)
    
    def _calculate_overall_score(self, complexity: ComplexityMetrics, 
                               documentation: DocumentationMetrics, 
                               debt: TechnicalDebtMetrics) -> float:
        """Calcula score geral de manutenibilidade."""
        # Pesos para diferentes aspectos
        weights = {
            'complexity': 0.3,
            'documentation': 0.3,
            'debt': 0.4
        }
        
        # Normalizar complexidade (inverso - menor complexidade = melhor score)
        complexity_score = max(0, 100 - complexity.cyclomatic_complexity * 5)
        
        # Score de documentação
        doc_score = (documentation.coverage_percentage + documentation.quality_score) / 2
        
        # Score de débito (inverso - menor débito = melhor score)
        debt_score = max(0, 100 - debt.debt_score)
        
        # Calcular score ponderado
        overall = (
            complexity_score * weights['complexity'] +
            doc_score * weights['documentation'] +
            debt_score * weights['debt']
        )
        
        return round(overall, 2)
    
    def _generate_recommendations(self, complexity: ComplexityMetrics,
                                documentation: DocumentationMetrics,
                                debt: TechnicalDebtMetrics) -> List[str]:
        """Gera recomendações de melhoria."""
        recommendations = []
        
        # Recomendações de complexidade
        if complexity.cyclomatic_complexity > 10:
            recommendations.append(
                f"Reduzir complexidade ciclomática de {complexity.cyclomatic_complexity} para <10 "
                "através de refatoração em métodos menores"
            )
        
        if complexity.nesting_depth > 4:
            recommendations.append(
                f"Reduzir profundidade de aninhamento de {complexity.nesting_depth} para <4 "
                "usando early returns e guard clauses"
            )
        
        # Recomendações de documentação
        if documentation.coverage_percentage < 80:
            recommendations.append(
                f"Aumentar cobertura de documentação de {documentation.coverage_percentage:.1f}% para >80% "
                "adicionando docstrings às funções não documentadas"
            )
        
        if documentation.quality_score < 60:
            recommendations.append(
                f"Melhorar qualidade da documentação (score: {documentation.quality_score:.1f}) "
                "adicionando parâmetros, retornos e exemplos às docstrings"
            )
        
        # Recomendações de débito técnico
        if debt.refactoring_priority in ['critical', 'high']:
            recommendations.append(
                f"Prioridade {debt.refactoring_priority} de refatoração - "
                f"estimativa: {debt.estimated_hours_to_fix}h para correção"
            )
        
        if debt.code_smells_count > 5:
            recommendations.append(
                f"Corrigir {debt.code_smells_count} code smells identificados "
                "para melhorar manutenibilidade"
            )
        
        # Recomendação geral se não houver problemas específicos
        if not recommendations:
            recommendations.append("Código em bom estado de manutenibilidade - manter padrões atuais")
        
        return recommendations
    
    def analyze_directory(self, directory_path: str) -> List[MaintainabilityReport]:
        """Analisa todos os arquivos Python em um diretório."""
        reports = []
        directory = Path(directory_path)
        
        print(f"🔍 Analisando diretório: {directory_path}")
        
        python_files = list(directory.rglob("*.py"))
        
        for file_path in python_files:
            try:
                report = self.analyze_file(str(file_path))
                reports.append(report)
            except Exception as e:
                print(f"⚠️  Erro ao analisar {file_path}: {e}")
        
        print(f"✅ Análise concluída: {len(reports)} arquivos analisados")
        return reports
    
    def generate_summary_report(self, reports: List[MaintainabilityReport]) -> Dict[str, Any]:
        """Gera relatório resumo das métricas."""
        if not reports:
            return {}
        
        # Calcular médias
        avg_complexity = sum(r.complexity_metrics.cyclomatic_complexity for r in reports) / len(reports)
        avg_doc_coverage = sum(r.documentation_metrics.coverage_percentage for r in reports) / len(reports)
        avg_debt_score = sum(r.technical_debt_metrics.debt_score for r in reports) / len(reports)
        avg_maintainability = sum(r.overall_maintainability_score for r in reports) / len(reports)
        
        # Contar prioridades de refatoração
        priority_counts = {}
        for report in reports:
            priority = report.technical_debt_metrics.refactoring_priority
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
        
        # Identificar arquivos problemáticos
        problematic_files = [
            r.file_path for r in reports 
            if r.overall_maintainability_score < 50 or 
               r.technical_debt_metrics.refactoring_priority in ['critical', 'high']
        ]
        
        return {
            'summary': {
                'total_files_analyzed': len(reports),
                'average_complexity': round(avg_complexity, 2),
                'average_documentation_coverage': round(avg_doc_coverage, 2),
                'average_debt_score': round(avg_debt_score, 2),
                'average_maintainability_score': round(avg_maintainability, 2)
            },
            'refactoring_priorities': priority_counts,
            'problematic_files': problematic_files,
            'top_recommendations': self._get_top_recommendations(reports)
        }
    
    def _get_top_recommendations(self, reports: List[MaintainabilityReport]) -> List[str]:
        """Obtém as principais recomendações do conjunto de relatórios."""
        all_recommendations = []
        for report in reports:
            all_recommendations.extend(report.recommendations)
        
        # Contar frequência de tipos de recomendações
        recommendation_types = {}
        for rec in all_recommendations:
            if 'complexidade' in rec.lower():
                recommendation_types['complexity'] = recommendation_types.get('complexity', 0) + 1
            elif 'documentação' in rec.lower():
                recommendation_types['documentation'] = recommendation_types.get('documentation', 0) + 1
            elif 'refatoração' in rec.lower():
                recommendation_types['refactoring'] = recommendation_types.get('refactoring', 0) + 1
        
        # Gerar recomendações principais
        top_recommendations = []
        for rec_type, count in sorted(recommendation_types.items(), key=lambda x: x[1], reverse=True):
            if rec_type == 'complexity':
                top_recommendations.append(f"Reduzir complexidade em {count} arquivos")
            elif rec_type == 'documentation':
                top_recommendations.append(f"Melhorar documentação em {count} arquivos")
            elif rec_type == 'refactoring':
                top_recommendations.append(f"Refatorar {count} arquivos com alta prioridade")
        
        return top_recommendations[:5]  # Top 5 recomendações
    
    def save_reports(self, reports: List[MaintainabilityReport], output_file: str):
        """Salva relatórios em arquivo JSON."""
        reports_data = [asdict(report) for report in reports]
        
        # Converter datetime para string
        for report_data in reports_data:
            report_data['timestamp'] = report_data['timestamp'].isoformat()
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(reports_data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Relatórios salvos em: {output_file}")


def main():
    """Função principal para teste do sistema."""
    metrics_system = MaintainabilityMetricsSystem()
    
    # Analisar diretório src/agent_tools
    reports = metrics_system.analyze_directory("src/agent_tools")
    
    # Gerar relatório resumo
    summary = metrics_system.generate_summary_report(reports)
    
    # Salvar relatórios
    metrics_system.save_reports(reports, "maintainability_metrics_report.json")
    
    # Exibir resumo
    print("\n" + "="*60)
    print("RESUMO DAS MÉTRICAS DE MANUTENIBILIDADE")
    print("="*60)
    
    if summary:
        print(f"📊 Arquivos analisados: {summary['summary']['total_files_analyzed']}")
        print(f"📈 Complexidade média: {summary['summary']['average_complexity']}")
        print(f"📚 Cobertura de documentação média: {summary['summary']['average_documentation_coverage']:.1f}%")
        print(f"🔧 Score de débito técnico médio: {summary['summary']['average_debt_score']:.1f}")
        print(f"⭐ Score de manutenibilidade médio: {summary['summary']['average_maintainability_score']:.1f}")
        
        print(f"\n🚨 Prioridades de refatoração:")
        for priority, count in summary['refactoring_priorities'].items():
            print(f"   {priority}: {count} arquivos")
        
        if summary['problematic_files']:
            print(f"\n⚠️  Arquivos problemáticos ({len(summary['problematic_files'])}):")
            for file_path in summary['problematic_files'][:5]:  # Mostrar apenas os primeiros 5
                print(f"   - {file_path}")
        
        print(f"\n💡 Principais recomendações:")
        for i, rec in enumerate(summary['top_recommendations'], 1):
            print(f"   {i}. {rec}")


if __name__ == "__main__":
    main()