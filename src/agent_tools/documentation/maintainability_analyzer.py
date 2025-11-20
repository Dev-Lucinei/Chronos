"""Analisador de métricas de manutenibilidade."""

import ast
import re
import math
from pathlib import Path
from typing import List, Dict, Any, Tuple
from collections import Counter, defaultdict


class MaintainabilityAnalyzer:
    """Analisador de métricas de manutenibilidade para código e documentação."""
    
    def __init__(self):
        self.code_smells = {
            'long_method': 50,  # Linhas
            'long_class': 200,  # Linhas
            'too_many_parameters': 5,
            'deep_nesting': 4,
            'duplicate_code': 6,  # Linhas duplicadas
            'magic_numbers': True,
            'long_parameter_list': 5,
            'large_class': 20  # Métodos
        }
    
    def calculate_cyclomatic_complexity(self, code: str) -> Dict[str, Any]:
        """Calcular complexidade ciclomática do código."""
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return {'total_complexity': 0, 'functions': {}, 'classes': {}}
        
        complexity_visitor = CyclomaticComplexityVisitor()
        complexity_visitor.visit(tree)
        
        return {
            'total_complexity': complexity_visitor.total_complexity,
            'functions': complexity_visitor.function_complexities,
            'classes': complexity_visitor.class_complexities,
            'average_complexity': complexity_visitor.get_average_complexity()
        }
    
    def calculate_documentation_coverage(self, files: List[str]) -> Dict[str, Any]:
        """Calcular cobertura de documentação."""
        total_functions = 0
        documented_functions = 0
        total_classes = 0
        documented_classes = 0
        total_modules = 0
        documented_modules = 0
        
        coverage_by_file = {}
        
        for file_path in files:
            try:
                if file_path.endswith('.py'):
                    coverage = self._analyze_python_documentation(file_path)
                elif file_path.endswith('.md'):
                    coverage = self._analyze_markdown_documentation(file_path)
                else:
                    continue
                
                coverage_by_file[file_path] = coverage
                
                if 'functions' in coverage:
                    total_functions += coverage['functions']['total']
                    documented_functions += coverage['functions']['documented']
                
                if 'classes' in coverage:
                    total_classes += coverage['classes']['total']
                    documented_classes += coverage['classes']['documented']
                
                total_modules += 1
                if coverage.get('module_documented', False):
                    documented_modules += 1
                    
            except Exception as e:
                print(f"Erro ao analisar {file_path}: {e}")
        
        function_coverage = (documented_functions / total_functions * 100) if total_functions > 0 else 0
        class_coverage = (documented_classes / total_classes * 100) if total_classes > 0 else 0
        module_coverage = (documented_modules / total_modules * 100) if total_modules > 0 else 0
        
        overall_coverage = (function_coverage + class_coverage + module_coverage) / 3
        
        return {
            'overall_coverage': overall_coverage,
            'function_coverage': function_coverage,
            'class_coverage': class_coverage,
            'module_coverage': module_coverage,
            'coverage_by_file': coverage_by_file,
            'totals': {
                'functions': total_functions,
                'documented_functions': documented_functions,
                'classes': total_classes,
                'documented_classes': documented_classes,
                'modules': total_modules,
                'documented_modules': documented_modules
            }
        }
    
    def _analyze_python_documentation(self, file_path: str) -> Dict[str, Any]:
        """Analisar documentação de arquivo Python."""
        content = Path(file_path).read_text(encoding='utf-8')
        
        try:
            tree = ast.parse(content)
        except SyntaxError:
            return {'functions': {'total': 0, 'documented': 0}, 'classes': {'total': 0, 'documented': 0}}
        
        doc_visitor = DocumentationVisitor()
        doc_visitor.visit(tree)
        
        # Verificar se módulo tem docstring
        module_documented = ast.get_docstring(tree) is not None
        
        return {
            'functions': {
                'total': len(doc_visitor.functions),
                'documented': sum(1 for f in doc_visitor.functions if f['has_docstring'])
            },
            'classes': {
                'total': len(doc_visitor.classes),
                'documented': sum(1 for c in doc_visitor.classes if c['has_docstring'])
            },
            'module_documented': module_documented,
            'details': {
                'functions': doc_visitor.functions,
                'classes': doc_visitor.classes
            }
        }
    
    def _analyze_markdown_documentation(self, file_path: str) -> Dict[str, Any]:
        """Analisar qualidade de documentação Markdown."""
        content = Path(file_path).read_text(encoding='utf-8')
        
        # Contar seções
        sections = len(re.findall(r'^#+', content, re.MULTILINE))
        
        # Verificar elementos de qualidade
        has_toc = bool(re.search(r'table of contents|toc|índice', content, re.IGNORECASE))
        has_examples = bool(re.search(r'example|exemplo|```', content, re.IGNORECASE))
        has_links = bool(re.search(r'\[([^\]]+)\]\([^)]+\)', content))
        
        # Calcular score de qualidade
        quality_score = 0
        if sections > 0:
            quality_score += 25
        if has_toc:
            quality_score += 25
        if has_examples:
            quality_score += 25
        if has_links:
            quality_score += 25
        
        return {
            'sections': sections,
            'has_toc': has_toc,
            'has_examples': has_examples,
            'has_links': has_links,
            'quality_score': quality_score,
            'module_documented': sections > 0
        }
    
    def detect_code_smells(self, file_path: str) -> List[Dict[str, Any]]:
        """Detectar code smells em arquivo."""
        if not file_path.endswith('.py'):
            return []
        
        content = Path(file_path).read_text(encoding='utf-8')
        
        try:
            tree = ast.parse(content)
        except SyntaxError:
            return [{'type': 'syntax_error', 'message': 'Erro de sintaxe no arquivo'}]
        
        smells = []
        smell_visitor = CodeSmellVisitor(self.code_smells)
        smell_visitor.visit(tree)
        
        smells.extend(smell_visitor.smells)
        
        # Detectar números mágicos
        magic_numbers = self._detect_magic_numbers(content)
        smells.extend(magic_numbers)
        
        # Detectar código duplicado
        duplicate_lines = self._detect_duplicate_lines(content)
        if duplicate_lines:
            smells.append({
                'type': 'duplicate_code',
                'message': f'Linhas duplicadas detectadas: {len(duplicate_lines)}',
                'lines': duplicate_lines
            })
        
        return smells
    
    def _detect_magic_numbers(self, content: str) -> List[Dict[str, Any]]:
        """Detectar números mágicos no código."""
        magic_numbers = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Procurar por números que não sejam 0, 1, -1
            numbers = re.findall(r'\b(?<![\w.])((?:[2-9]|\d{2,}))(?![\w.])\b', line)
            for number in numbers:
                if not re.search(rf'{number}\s*=', line):  # Não é uma atribuição
                    magic_numbers.append({
                        'type': 'magic_number',
                        'message': f'Número mágico {number} na linha {i}',
                        'line': i,
                        'value': number
                    })
        
        return magic_numbers
    
    def _detect_duplicate_lines(self, content: str) -> List[Tuple[int, int]]:
        """Detectar linhas duplicadas."""
        lines = content.split('\n')
        line_counts = Counter(line.strip() for line in lines if line.strip())
        
        duplicates = []
        for line, count in line_counts.items():
            if count > 1 and len(line) > 10:  # Só considerar linhas significativas
                line_numbers = [i+1 for i, l in enumerate(lines) if l.strip() == line]
                if len(line_numbers) > 1:
                    duplicates.extend([(line_numbers[0], line_numbers[j]) for j in range(1, len(line_numbers))])
        
        return duplicates
    
    def calculate_technical_debt(self, files: List[str]) -> Dict[str, Any]:
        """Calcular technical debt baseado em code smells."""
        total_debt = 0
        debt_by_file = {}
        debt_categories = defaultdict(int)
        
        for file_path in files:
            try:
                smells = self.detect_code_smells(file_path)
                file_debt = 0
                
                for smell in smells:
                    # Atribuir peso baseado no tipo de smell
                    debt_weight = self._get_debt_weight(smell['type'])
                    file_debt += debt_weight
                    debt_categories[smell['type']] += debt_weight
                
                debt_by_file[file_path] = {
                    'debt_score': file_debt,
                    'smells': smells,
                    'smell_count': len(smells)
                }
                
                total_debt += file_debt
                
            except Exception as e:
                print(f"Erro ao calcular debt para {file_path}: {e}")
        
        return {
            'total_debt': total_debt,
            'debt_by_file': debt_by_file,
            'debt_categories': dict(debt_categories),
            'average_debt_per_file': total_debt / len(files) if files else 0
        }
    
    def _get_debt_weight(self, smell_type: str) -> int:
        """Obter peso do technical debt por tipo de smell."""
        weights = {
            'long_method': 3,
            'long_class': 5,
            'too_many_parameters': 2,
            'deep_nesting': 4,
            'duplicate_code': 6,
            'magic_number': 1,
            'large_class': 4,
            'syntax_error': 10
        }
        return weights.get(smell_type, 1)
    
    def calculate_maintainability_index(self, file_path: str) -> float:
        """Calcular índice de manutenibilidade."""
        if not file_path.endswith('.py'):
            return 100.0  # Arquivos não-Python têm índice máximo por padrão
        
        content = Path(file_path).read_text(encoding='utf-8')
        
        try:
            tree = ast.parse(content)
        except SyntaxError:
            return 0.0
        
        # Métricas básicas
        lines_of_code = len([line for line in content.split('\n') if line.strip()])
        complexity = self.calculate_cyclomatic_complexity(content)
        
        # Calcular Halstead Volume (simplificado)
        halstead_volume = self._calculate_halstead_volume(content)
        
        # Fórmula do Maintainability Index (simplificada)
        # MI = 171 - 5.2 * ln(Halstead Volume) - 0.23 * (Cyclomatic Complexity) - 16.2 * ln(Lines of Code)
        
        if halstead_volume <= 0 or lines_of_code <= 0:
            return 100.0
        
        mi = (171 - 
              5.2 * math.log(halstead_volume) - 
              0.23 * complexity['total_complexity'] - 
              16.2 * math.log(lines_of_code))
        
        # Normalizar para 0-100
        return max(0, min(100, mi))
    
    def _calculate_halstead_volume(self, content: str) -> float:
        """Calcular volume de Halstead (simplificado)."""
        # Contar operadores e operandos únicos
        operators = set(re.findall(r'[+\-*/=<>!&|^%]|==|!=|<=|>=|and|or|not|in|is', content))
        operands = set(re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b', content))
        
        n1 = len(operators)  # Operadores únicos
        n2 = len(operands)   # Operandos únicos
        N1 = len(re.findall(r'[+\-*/=<>!&|^%]|==|!=|<=|>=|and|or|not|in|is', content))  # Total operadores
        N2 = len(re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b', content))  # Total operandos
        
        if n1 == 0 or n2 == 0:
            return 1.0
        
        vocabulary = n1 + n2
        length = N1 + N2
        
        return length * math.log2(vocabulary) if vocabulary > 1 else 1.0
    
    def generate_maintainability_report(self, files: List[str]) -> Dict[str, Any]:
        """Gerar relatório completo de manutenibilidade."""
        # Calcular métricas
        complexity_data = {}
        maintainability_indices = {}
        
        for file_path in files:
            if file_path.endswith('.py'):
                complexity_data[file_path] = self.calculate_cyclomatic_complexity(
                    Path(file_path).read_text(encoding='utf-8')
                )
                maintainability_indices[file_path] = self.calculate_maintainability_index(file_path)
        
        documentation_coverage = self.calculate_documentation_coverage(files)
        technical_debt = self.calculate_technical_debt(files)
        
        # Calcular scores gerais
        avg_complexity = sum(data['average_complexity'] for data in complexity_data.values()) / len(complexity_data) if complexity_data else 0
        avg_maintainability = sum(maintainability_indices.values()) / len(maintainability_indices) if maintainability_indices else 100
        
        # Score geral de manutenibilidade (0-100)
        overall_score = (
            avg_maintainability * 0.4 +
            documentation_coverage['overall_coverage'] * 0.3 +
            max(0, 100 - technical_debt['average_debt_per_file']) * 0.3
        )
        
        return {
            'overall_maintainability_score': overall_score,
            'average_complexity': avg_complexity,
            'average_maintainability_index': avg_maintainability,
            'documentation_coverage': documentation_coverage,
            'technical_debt': technical_debt,
            'complexity_by_file': complexity_data,
            'maintainability_by_file': maintainability_indices,
            'recommendations': self._generate_maintainability_recommendations(
                avg_complexity, avg_maintainability, documentation_coverage, technical_debt
            )
        }
    
    def _generate_maintainability_recommendations(self, complexity: float, maintainability: float, 
                                                 coverage: Dict, debt: Dict) -> List[str]:
        """Gerar recomendações de manutenibilidade."""
        recommendations = []
        
        if complexity > 10:
            recommendations.append("Alta complexidade detectada - considere refatoração para reduzir complexidade ciclomática")
        
        if maintainability < 70:
            recommendations.append("Baixo índice de manutenibilidade - implemente melhorias estruturais")
        
        if coverage['overall_coverage'] < 60:
            recommendations.append("Baixa cobertura de documentação - adicione docstrings e comentários")
        
        if debt['average_debt_per_file'] > 20:
            recommendations.append("Alto technical debt - priorize correção de code smells")
        
        if not recommendations:
            recommendations.append("Boa manutenibilidade geral - manter práticas atuais")
        
        return recommendations


class CyclomaticComplexityVisitor(ast.NodeVisitor):
    """Visitor para calcular complexidade ciclomática."""
    
    def __init__(self):
        self.total_complexity = 0
        self.function_complexities = {}
        self.class_complexities = {}
        self.current_function = None
        self.current_class = None
        self.function_complexity = 0
    
    def visit_FunctionDef(self, node):
        old_function = self.current_function
        old_complexity = self.function_complexity
        
        self.current_function = node.name
        self.function_complexity = 1  # Base complexity
        
        self.generic_visit(node)
        
        self.function_complexities[node.name] = self.function_complexity
        self.total_complexity += self.function_complexity
        
        self.current_function = old_function
        self.function_complexity = old_complexity
    
    def visit_If(self, node):
        self.function_complexity += 1
        self.generic_visit(node)
    
    def visit_While(self, node):
        self.function_complexity += 1
        self.generic_visit(node)
    
    def visit_For(self, node):
        self.function_complexity += 1
        self.generic_visit(node)
    
    def visit_ExceptHandler(self, node):
        self.function_complexity += 1
        self.generic_visit(node)
    
    def get_average_complexity(self):
        return self.total_complexity / len(self.function_complexities) if self.function_complexities else 0


class DocumentationVisitor(ast.NodeVisitor):
    """Visitor para analisar documentação."""
    
    def __init__(self):
        self.functions = []
        self.classes = []
    
    def visit_FunctionDef(self, node):
        has_docstring = ast.get_docstring(node) is not None
        self.functions.append({
            'name': node.name,
            'has_docstring': has_docstring,
            'line': node.lineno
        })
        self.generic_visit(node)
    
    def visit_ClassDef(self, node):
        has_docstring = ast.get_docstring(node) is not None
        self.classes.append({
            'name': node.name,
            'has_docstring': has_docstring,
            'line': node.lineno
        })
        self.generic_visit(node)


class CodeSmellVisitor(ast.NodeVisitor):
    """Visitor para detectar code smells."""
    
    def __init__(self, thresholds):
        self.thresholds = thresholds
        self.smells = []
    
    def visit_FunctionDef(self, node):
        # Verificar método muito longo
        if hasattr(node, 'end_lineno') and node.end_lineno:
            method_length = node.end_lineno - node.lineno
            if method_length > self.thresholds['long_method']:
                self.smells.append({
                    'type': 'long_method',
                    'message': f'Método {node.name} muito longo ({method_length} linhas)',
                    'line': node.lineno
                })
        
        # Verificar muitos parâmetros
        if len(node.args.args) > self.thresholds['too_many_parameters']:
            self.smells.append({
                'type': 'too_many_parameters',
                'message': f'Método {node.name} tem muitos parâmetros ({len(node.args.args)})',
                'line': node.lineno
            })
        
        # Verificar aninhamento profundo
        max_depth = self._calculate_nesting_depth(node)
        if max_depth > self.thresholds['deep_nesting']:
            self.smells.append({
                'type': 'deep_nesting',
                'message': f'Aninhamento muito profundo em {node.name} (nível {max_depth})',
                'line': node.lineno
            })
        
        self.generic_visit(node)
    
    def visit_ClassDef(self, node):
        # Contar métodos na classe
        methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
        if len(methods) > self.thresholds['large_class']:
            self.smells.append({
                'type': 'large_class',
                'message': f'Classe {node.name} muito grande ({len(methods)} métodos)',
                'line': node.lineno
            })
        
        self.generic_visit(node)
    
    def _calculate_nesting_depth(self, node, current_depth=0):
        """Calcular profundidade máxima de aninhamento."""
        max_depth = current_depth
        
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.With, ast.Try)):
                child_depth = self._calculate_nesting_depth(child, current_depth + 1)
                max_depth = max(max_depth, child_depth)
        
        return max_depth