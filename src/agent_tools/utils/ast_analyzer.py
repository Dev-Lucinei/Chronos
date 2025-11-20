"""
Módulo para análise estática de código Python usando AST (Abstract Syntax Tree).
Fornece funcionalidades para extrair estrutura, docstrings e assinaturas de forma robusta.
"""

import ast
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict

@dataclass
class FunctionInfo:
    name: str
    args: List[str]
    returns: Optional[str]
    docstring: Optional[str]
    lineno: int
    decorators: List[str]

@dataclass
class ClassInfo:
    name: str
    bases: List[str]
    docstring: Optional[str]
    methods: List[FunctionInfo]
    lineno: int
    decorators: List[str]

@dataclass
class ModuleInfo:
    docstring: Optional[str]
    classes: List[ClassInfo]
    functions: List[FunctionInfo]
    imports: List[str]

class ASTAnalyzer:
    """Analisador de código Python usando AST."""

    def analyze_code(self, code: str) -> Dict[str, Any]:
        """
        Analisa o código fonte e retorna uma estrutura detalhada.
        """
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return {"error": "SyntaxError: Unable to parse code"}

        return asdict(self._visit_module(tree))

    def _visit_module(self, node: ast.Module) -> ModuleInfo:
        docstring = ast.get_docstring(node)
        classes = []
        functions = []
        imports = []

        for item in node.body:
            if isinstance(item, ast.ClassDef):
                classes.append(self._visit_class(item))
            elif isinstance(item, ast.FunctionDef) or isinstance(item, ast.AsyncFunctionDef):
                functions.append(self._visit_function(item))
            elif isinstance(item, (ast.Import, ast.ImportFrom)):
                imports.append(self._get_import_source(item))

        return ModuleInfo(
            docstring=docstring,
            classes=classes,
            functions=functions,
            imports=imports
        )

    def _visit_class(self, node: ast.ClassDef) -> ClassInfo:
        docstring = ast.get_docstring(node)
        methods = []
        bases = [self._get_name(base) for base in node.bases]
        decorators = [self._get_name(d) for d in node.decorator_list]

        for item in node.body:
            if isinstance(item, ast.FunctionDef) or isinstance(item, ast.AsyncFunctionDef):
                methods.append(self._visit_function(item))

        return ClassInfo(
            name=node.name,
            bases=bases,
            docstring=docstring,
            methods=methods,
            lineno=node.lineno,
            decorators=decorators
        )

    def _visit_function(self, node: [ast.FunctionDef, ast.AsyncFunctionDef]) -> FunctionInfo:
        docstring = ast.get_docstring(node)
        args = [arg.arg for arg in node.args.args]
        
        returns = None
        if node.returns:
            returns = self._get_name(node.returns)
            
        decorators = [self._get_name(d) for d in node.decorator_list]

        return FunctionInfo(
            name=node.name,
            args=args,
            returns=returns,
            docstring=docstring,
            lineno=node.lineno,
            decorators=decorators
        )

    def _get_name(self, node: Any) -> str:
        """Helper para extrair nome de nós AST variados."""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return f"{self._get_name(node.value)}.{node.attr}"
        elif isinstance(node, ast.Call):
            return self._get_name(node.func)
        elif isinstance(node, ast.Constant):
            return str(node.value)
        elif isinstance(node, ast.Subscript):
             return f"{self._get_name(node.value)}[{self._get_name(node.slice)}]"
        return "unknown"

    def _get_import_source(self, node: [ast.Import, ast.ImportFrom]) -> str:
        if isinstance(node, ast.Import):
            return ", ".join([n.name for n in node.names])
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            names = ", ".join([n.name for n in node.names])
            return f"from {module} import {names}"
        return ""

def extract_code_structure(code: str) -> Dict[str, Any]:
    """Função utilitária de alto nível para análise."""
    analyzer = ASTAnalyzer()
    return analyzer.analyze_code(code)
