"""
Functional Redundancy Analyzer for Code and API Detection.

This module implements AST-based analysis to identify functionally equivalent
implementations, redundant APIs, and duplicated logic patterns.
"""

import ast
import hashlib
import json
import logging
import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional, Any, Union
from datetime import datetime


@dataclass
class APIEndpoint:
    """Represents an API endpoint for redundancy analysis."""
    path: str
    method: str
    parameters: List[str]
    response_type: Optional[str] = None
    description: Optional[str] = None
    file_path: str = ""
    line_number: int = 0
    framework: str = "unknown"  # fastapi, flask, etc.


@dataclass
class DataFlowPattern:
    """Represents a data flow pattern in code."""
    input_vars: Set[str]
    output_vars: Set[str]
    operations: List[str]
    complexity_score: int
    file_path: str = ""
    function_name: str = ""
    line_range: Tuple[int, int] = (0, 0)


@dataclass
class FunctionalDuplicate:
    """Represents a pair of functionally equivalent code elements."""
    element1: Union[ast.FunctionDef, APIEndpoint, DataFlowPattern]
    element2: Union[ast.FunctionDef, APIEndpoint, DataFlowPattern]
    similarity_score: float
    duplicate_type: str  # 'function', 'api', 'logic_pattern'
    confidence: float
    recommendation: str
    shared_patterns: List[str] = field(default_factory=list)


@dataclass
class FunctionalAnalysisReport:
    """Report of functional redundancy analysis."""
    function_duplicates: List[FunctionalDuplicate] = field(default_factory=list)
    api_duplicates: List[FunctionalDuplicate] = field(default_factory=list)
    logic_duplicates: List[FunctionalDuplicate] = field(default_factory=list)
    refactoring_opportunities: List[Dict[str, Any]] = field(default_factory=list)
    analysis_timestamp: str = ""
    files_analyzed: int = 0
    total_functions: int = 0
    total_apis: int = 0


class FunctionalAnalyzer:
    """Analyzer for functional redundancy in code."""
    
    def __init__(self, similarity_threshold: float = 0.8):
        """Initialize the functional analyzer.
        
        Args:
            similarity_threshold: Minimum similarity to consider elements redundant
        """
        self.similarity_threshold = similarity_threshold
        self.function_cache = {}
        self.api_cache = {}
        
    def analyze_python_files(self, file_paths: List[str]) -> FunctionalAnalysisReport:
        """Analyze Python files for functional redundancy.
        
        Args:
            file_paths: List of Python file paths to analyze
            
        Returns:
            FunctionalAnalysisReport with analysis results
        """
        report = FunctionalAnalysisReport()
        report.analysis_timestamp = datetime.now().isoformat()
        report.files_analyzed = len([f for f in file_paths if f.endswith('.py')])
        
        all_functions = []
        all_apis = []
        all_patterns = []
        
        # Extract elements from all files
        for file_path in file_paths:
            if not file_path.endswith('.py'):
                continue
                
            try:
                functions, apis, patterns = self._analyze_file(file_path)
                all_functions.extend(functions)
                all_apis.extend(apis)
                all_patterns.extend(patterns)
            except Exception as e:
                logging.error(f"Error analyzing {file_path}: {e}")
        
        report.total_functions = len(all_functions)
        report.total_apis = len(all_apis)
        
        # Find function duplicates
        report.function_duplicates = self._find_function_duplicates(all_functions)
        
        # Find API duplicates
        report.api_duplicates = self._find_api_duplicates(all_apis)
        
        # Find logic pattern duplicates
        report.logic_duplicates = self._find_logic_duplicates(all_patterns)
        
        # Generate refactoring opportunities
        report.refactoring_opportunities = self._generate_refactoring_opportunities(report)
        
        return report
    
    def _analyze_file(self, file_path: str) -> Tuple[List[ast.FunctionDef], List[APIEndpoint], List[DataFlowPattern]]:
        """Analyze a single Python file for functions, APIs, and patterns."""
        functions = []
        apis = []
        patterns = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            # Extract functions
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    # Add file path information to the function node
                    node.file_path = file_path
                    functions.append(node)
                    
                    # Extract data flow patterns from function
                    pattern = self._extract_data_flow_pattern(node, file_path)
                    if pattern:
                        patterns.append(pattern)
            
            # Extract API endpoints
            apis.extend(self._extract_api_endpoints(tree, file_path, content))
            
        except Exception as e:
            logging.error(f"Error parsing {file_path}: {e}")
        
        return functions, apis, patterns
    
    def _extract_api_endpoints(self, tree: ast.AST, file_path: str, content: str) -> List[APIEndpoint]:
        """Extract API endpoints from AST."""
        endpoints = []
        
        # Look for FastAPI patterns
        endpoints.extend(self._extract_fastapi_endpoints(tree, file_path, content))
        
        # Look for Flask patterns
        endpoints.extend(self._extract_flask_endpoints(tree, file_path, content))
        
        return endpoints
    
    def _extract_fastapi_endpoints(self, tree: ast.AST, file_path: str, content: str) -> List[APIEndpoint]:
        """Extract FastAPI endpoints."""
        endpoints = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Look for FastAPI decorators
                for decorator in node.decorator_list:
                    if isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Attribute):
                        method_name = decorator.func.attr.lower()
                        if method_name in ['get', 'post', 'put', 'delete', 'patch']:
                            # Extract path from decorator arguments
                            path = "/"
                            if decorator.args:
                                if isinstance(decorator.args[0], ast.Constant):
                                    path = decorator.args[0].value
                            
                            # Extract parameters from function signature
                            parameters = [arg.arg for arg in node.args.args]
                            
                            endpoint = APIEndpoint(
                                path=path,
                                method=method_name.upper(),
                                parameters=parameters,
                                description=ast.get_docstring(node),
                                file_path=file_path,
                                line_number=node.lineno,
                                framework="fastapi"
                            )
                            endpoints.append(endpoint)
        
        return endpoints
    
    def _extract_flask_endpoints(self, tree: ast.AST, file_path: str, content: str) -> List[APIEndpoint]:
        """Extract Flask endpoints."""
        endpoints = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Look for Flask route decorators
                for decorator in node.decorator_list:
                    if isinstance(decorator, ast.Call):
                        if (isinstance(decorator.func, ast.Attribute) and 
                            decorator.func.attr == 'route'):
                            
                            # Extract path and methods
                            path = "/"
                            methods = ["GET"]
                            
                            if decorator.args:
                                if isinstance(decorator.args[0], ast.Constant):
                                    path = decorator.args[0].value
                            
                            # Look for methods in keywords
                            for keyword in decorator.keywords:
                                if keyword.arg == 'methods':
                                    if isinstance(keyword.value, ast.List):
                                        methods = [elt.value for elt in keyword.value.elts 
                                                 if isinstance(elt, ast.Constant)]
                            
                            for method in methods:
                                endpoint = APIEndpoint(
                                    path=path,
                                    method=method,
                                    parameters=[arg.arg for arg in node.args.args],
                                    description=ast.get_docstring(node),
                                    file_path=file_path,
                                    line_number=node.lineno,
                                    framework="flask"
                                )
                                endpoints.append(endpoint)
        
        return endpoints
    
    def _extract_data_flow_pattern(self, func_node: ast.FunctionDef, file_path: str) -> Optional[DataFlowPattern]:
        """Extract data flow pattern from a function."""
        try:
            input_vars = set()
            output_vars = set()
            operations = []
            
            # Get function parameters as input variables
            input_vars.update(arg.arg for arg in func_node.args.args)
            
            # Analyze function body
            for node in ast.walk(func_node):
                if isinstance(node, ast.Assign):
                    # Track assignments
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            output_vars.add(target.id)
                    operations.append("assign")
                
                elif isinstance(node, ast.Call):
                    # Track function calls
                    if isinstance(node.func, ast.Name):
                        operations.append(f"call_{node.func.id}")
                    elif isinstance(node.func, ast.Attribute):
                        operations.append(f"call_{node.func.attr}")
                
                elif isinstance(node, ast.Return):
                    # Track return statements
                    operations.append("return")
                    if isinstance(node.value, ast.Name):
                        output_vars.add(node.value.id)
            
            # Calculate complexity
            complexity = self._calculate_pattern_complexity(func_node)
            
            return DataFlowPattern(
                input_vars=input_vars,
                output_vars=output_vars,
                operations=operations,
                complexity_score=complexity,
                file_path=file_path,
                function_name=func_node.name,
                line_range=(func_node.lineno, func_node.end_lineno or func_node.lineno)
            )
            
        except Exception as e:
            logging.error(f"Error extracting data flow pattern: {e}")
            return None
    
    def _calculate_pattern_complexity(self, node: ast.FunctionDef) -> int:
        """Calculate complexity score for a data flow pattern."""
        complexity = 1
        
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.Try)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        
        return complexity
    
    def _find_function_duplicates(self, functions: List[ast.FunctionDef]) -> List[FunctionalDuplicate]:
        """Find duplicate functions based on structure and behavior."""
        duplicates = []
        
        for i, func1 in enumerate(functions):
            for func2 in functions[i+1:]:
                similarity = self._calculate_function_similarity(func1, func2)
                
                if similarity >= self.similarity_threshold:
                    duplicate = FunctionalDuplicate(
                        element1=func1,
                        element2=func2,
                        similarity_score=similarity,
                        duplicate_type="function",
                        confidence=similarity,
                        recommendation=self._generate_function_recommendation(func1, func2, similarity),
                        shared_patterns=self._find_shared_patterns(func1, func2)
                    )
                    duplicates.append(duplicate)
        
        return duplicates
    
    def _calculate_function_similarity(self, func1: ast.FunctionDef, func2: ast.FunctionDef) -> float:
        """Calculate similarity between two functions."""
        # Don't compare functions from the same file
        if getattr(func1, 'file_path', '') == getattr(func2, 'file_path', ''):
            return 0.0
        
        similarity_scores = []
        
        # Name similarity
        name_sim = self._calculate_string_similarity(func1.name, func2.name)
        similarity_scores.append(name_sim * 0.2)
        
        # Parameter similarity
        params1 = [arg.arg for arg in func1.args.args]
        params2 = [arg.arg for arg in func2.args.args]
        param_sim = self._calculate_list_similarity(params1, params2)
        similarity_scores.append(param_sim * 0.3)
        
        # Structure similarity (AST comparison)
        struct_sim = self._calculate_structure_similarity(func1, func2)
        similarity_scores.append(struct_sim * 0.3)
        
        # Docstring similarity
        doc1 = ast.get_docstring(func1) or ""
        doc2 = ast.get_docstring(func2) or ""
        if doc1 and doc2:
            doc_sim = self._calculate_string_similarity(doc1, doc2)
            similarity_scores.append(doc_sim * 0.2)
        
        return sum(similarity_scores)
    
    def _calculate_structure_similarity(self, func1: ast.FunctionDef, func2: ast.FunctionDef) -> float:
        """Calculate structural similarity between two functions."""
        # Get AST node types for both functions
        nodes1 = [type(node).__name__ for node in ast.walk(func1)]
        nodes2 = [type(node).__name__ for node in ast.walk(func2)]
        
        # Calculate similarity based on node type frequencies
        from collections import Counter
        counter1 = Counter(nodes1)
        counter2 = Counter(nodes2)
        
        all_types = set(counter1.keys()) | set(counter2.keys())
        if not all_types:
            return 1.0
        
        similarity = 0.0
        for node_type in all_types:
            count1 = counter1.get(node_type, 0)
            count2 = counter2.get(node_type, 0)
            max_count = max(count1, count2)
            if max_count > 0:
                similarity += min(count1, count2) / max_count
        
        return similarity / len(all_types)
    
    def _find_shared_patterns(self, func1: ast.FunctionDef, func2: ast.FunctionDef) -> List[str]:
        """Find shared patterns between two functions."""
        patterns = []
        
        # Check for similar control flow patterns
        if self._has_similar_control_flow(func1, func2):
            patterns.append("similar_control_flow")
        
        # Check for similar function calls
        calls1 = self._extract_function_calls(func1)
        calls2 = self._extract_function_calls(func2)
        shared_calls = set(calls1) & set(calls2)
        if shared_calls:
            patterns.append(f"shared_calls: {', '.join(shared_calls)}")
        
        return patterns
    
    def _has_similar_control_flow(self, func1: ast.FunctionDef, func2: ast.FunctionDef) -> bool:
        """Check if two functions have similar control flow."""
        flow1 = []
        flow2 = []
        
        for node in ast.walk(func1):
            if isinstance(node, (ast.If, ast.While, ast.For, ast.Try)):
                flow1.append(type(node).__name__)
        
        for node in ast.walk(func2):
            if isinstance(node, (ast.If, ast.While, ast.For, ast.Try)):
                flow2.append(type(node).__name__)
        
        return flow1 == flow2
    
    def _extract_function_calls(self, func: ast.FunctionDef) -> List[str]:
        """Extract function call names from a function."""
        calls = []
        
        for node in ast.walk(func):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    calls.append(node.func.id)
                elif isinstance(node.func, ast.Attribute):
                    calls.append(node.func.attr)
        
        return calls
    
    def _find_api_duplicates(self, apis: List[APIEndpoint]) -> List[FunctionalDuplicate]:
        """Find duplicate API endpoints."""
        duplicates = []
        
        for i, api1 in enumerate(apis):
            for api2 in apis[i+1:]:
                similarity = self._calculate_api_similarity(api1, api2)
                
                if similarity >= self.similarity_threshold:
                    duplicate = FunctionalDuplicate(
                        element1=api1,
                        element2=api2,
                        similarity_score=similarity,
                        duplicate_type="api",
                        confidence=similarity,
                        recommendation=self._generate_api_recommendation(api1, api2, similarity)
                    )
                    duplicates.append(duplicate)
        
        return duplicates
    
    def _calculate_api_similarity(self, api1: APIEndpoint, api2: APIEndpoint) -> float:
        """Calculate similarity between two API endpoints."""
        # Don't compare APIs from the same file
        if api1.file_path == api2.file_path:
            return 0.0
        
        similarity_scores = []
        
        # Path similarity
        path_sim = self._calculate_string_similarity(api1.path, api2.path)
        similarity_scores.append(path_sim * 0.4)
        
        # Method similarity
        method_sim = 1.0 if api1.method == api2.method else 0.0
        similarity_scores.append(method_sim * 0.2)
        
        # Parameter similarity
        param_sim = self._calculate_list_similarity(api1.parameters, api2.parameters)
        similarity_scores.append(param_sim * 0.3)
        
        # Description similarity
        if api1.description and api2.description:
            desc_sim = self._calculate_string_similarity(api1.description, api2.description)
            similarity_scores.append(desc_sim * 0.1)
        
        return sum(similarity_scores)
    
    def _find_logic_duplicates(self, patterns: List[DataFlowPattern]) -> List[FunctionalDuplicate]:
        """Find duplicate logic patterns."""
        duplicates = []
        
        for i, pattern1 in enumerate(patterns):
            for pattern2 in patterns[i+1:]:
                similarity = self._calculate_pattern_similarity(pattern1, pattern2)
                
                if similarity >= self.similarity_threshold:
                    duplicate = FunctionalDuplicate(
                        element1=pattern1,
                        element2=pattern2,
                        similarity_score=similarity,
                        duplicate_type="logic_pattern",
                        confidence=similarity,
                        recommendation=self._generate_pattern_recommendation(pattern1, pattern2, similarity)
                    )
                    duplicates.append(duplicate)
        
        return duplicates
    
    def _calculate_pattern_similarity(self, pattern1: DataFlowPattern, pattern2: DataFlowPattern) -> float:
        """Calculate similarity between two data flow patterns."""
        # Don't compare patterns from the same file
        if pattern1.file_path == pattern2.file_path:
            return 0.0
        
        similarity_scores = []
        
        # Input variable similarity
        input_sim = len(pattern1.input_vars & pattern2.input_vars) / len(pattern1.input_vars | pattern2.input_vars) if pattern1.input_vars | pattern2.input_vars else 1.0
        similarity_scores.append(input_sim * 0.3)
        
        # Output variable similarity
        output_sim = len(pattern1.output_vars & pattern2.output_vars) / len(pattern1.output_vars | pattern2.output_vars) if pattern1.output_vars | pattern2.output_vars else 1.0
        similarity_scores.append(output_sim * 0.3)
        
        # Operation similarity
        op_sim = self._calculate_list_similarity(pattern1.operations, pattern2.operations)
        similarity_scores.append(op_sim * 0.4)
        
        return sum(similarity_scores)
    
    def _calculate_string_similarity(self, str1: str, str2: str) -> float:
        """Calculate similarity between two strings using Levenshtein distance."""
        if not str1 or not str2:
            return 0.0
        
        len1, len2 = len(str1), len(str2)
        if len1 == 0:
            return 0.0 if len2 > 0 else 1.0
        if len2 == 0:
            return 0.0
        
        # Simple Levenshtein distance implementation
        matrix = [[0] * (len2 + 1) for _ in range(len1 + 1)]
        
        for i in range(len1 + 1):
            matrix[i][0] = i
        for j in range(len2 + 1):
            matrix[0][j] = j
        
        for i in range(1, len1 + 1):
            for j in range(1, len2 + 1):
                cost = 0 if str1[i-1] == str2[j-1] else 1
                matrix[i][j] = min(
                    matrix[i-1][j] + 1,      # deletion
                    matrix[i][j-1] + 1,      # insertion
                    matrix[i-1][j-1] + cost  # substitution
                )
        
        distance = matrix[len1][len2]
        max_len = max(len1, len2)
        return 1.0 - (distance / max_len)
    
    def _calculate_list_similarity(self, list1: List[str], list2: List[str]) -> float:
        """Calculate similarity between two lists."""
        if not list1 and not list2:
            return 1.0
        if not list1 or not list2:
            return 0.0
        
        set1, set2 = set(list1), set(list2)
        intersection = set1 & set2
        union = set1 | set2
        
        return len(intersection) / len(union) if union else 0.0
    
    def _generate_function_recommendation(self, func1: ast.FunctionDef, func2: ast.FunctionDef, similarity: float) -> str:
        """Generate recommendation for function duplicates."""
        file1 = getattr(func1, 'file_path', 'unknown')
        file2 = getattr(func2, 'file_path', 'unknown')
        
        if similarity >= 0.9:
            return f"High similarity detected between {func1.name} in {file1} and {func2.name} in {file2}. Consider consolidating into a shared utility function."
        else:
            return f"Moderate similarity detected between {func1.name} in {file1} and {func2.name} in {file2}. Review for potential refactoring opportunities."
    
    def _generate_api_recommendation(self, api1: APIEndpoint, api2: APIEndpoint, similarity: float) -> str:
        """Generate recommendation for API duplicates."""
        if similarity >= 0.9:
            return f"Potential duplicate API endpoints: {api1.method} {api1.path} and {api2.method} {api2.path}. Consider consolidating or versioning."
        else:
            return f"Similar API endpoints detected: {api1.method} {api1.path} and {api2.method} {api2.path}. Review for consistency."
    
    def _generate_pattern_recommendation(self, pattern1: DataFlowPattern, pattern2: DataFlowPattern, similarity: float) -> str:
        """Generate recommendation for logic pattern duplicates."""
        if similarity >= 0.9:
            return f"Duplicate logic pattern detected in {pattern1.function_name} and {pattern2.function_name}. Consider extracting common logic."
        else:
            return f"Similar logic patterns found in {pattern1.function_name} and {pattern2.function_name}. Review for refactoring opportunities."
    
    def _generate_refactoring_opportunities(self, report: FunctionalAnalysisReport) -> List[Dict[str, Any]]:
        """Generate refactoring opportunities based on analysis results."""
        opportunities = []
        
        # Group function duplicates by similarity
        high_sim_functions = [d for d in report.function_duplicates if d.similarity_score >= 0.9]
        medium_sim_functions = [d for d in report.function_duplicates if 0.7 <= d.similarity_score < 0.9]
        
        # High priority refactoring
        for duplicate in high_sim_functions:
            opportunities.append({
                'priority': 'high',
                'type': 'function_consolidation',
                'description': f"Consolidate highly similar functions: {duplicate.element1.name} and {duplicate.element2.name}",
                'similarity_score': duplicate.similarity_score,
                'estimated_effort': 'medium',
                'impact': 'high'
            })
        
        # Medium priority refactoring
        for duplicate in medium_sim_functions:
            opportunities.append({
                'priority': 'medium',
                'type': 'function_review',
                'description': f"Review similar functions for potential refactoring: {duplicate.element1.name} and {duplicate.element2.name}",
                'similarity_score': duplicate.similarity_score,
                'estimated_effort': 'low',
                'impact': 'medium'
            })
        
        # API consolidation opportunities
        for duplicate in report.api_duplicates:
            opportunities.append({
                'priority': 'high',
                'type': 'api_consolidation',
                'description': f"Review duplicate API endpoints: {duplicate.element1.method} {duplicate.element1.path}",
                'similarity_score': duplicate.similarity_score,
                'estimated_effort': 'high',
                'impact': 'high'
            })
        
        return opportunities