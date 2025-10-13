"""
self_correction_tool.py: Ferramenta para Auto-Correção de Código.

Esta ferramenta analisa erros e falhas em implementações e gera correções automáticas
ou sugestões de melhoria.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from textwrap import dedent
from dataclasses import dataclass
from enum import Enum
import re
import ast

from ..api.gemini_api import call_gemini
from .validation_tool import ValidationResult, OverallValidationResult
from .sandbox_executor import execute_safely, create_testing_config, ExecutionResult

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class CorrectionType(Enum):
    """Tipos de correção disponíveis."""
    SYNTAX_FIX = "syntax_fix"           # Correção de sintaxe
    LOGIC_FIX = "logic_fix"             # Correção de lógica
    PERFORMANCE_FIX = "performance_fix" # Otimização de performance
    SECURITY_FIX = "security_fix"       # Correção de segurança
    STYLE_FIX = "style_fix"             # Melhoria de estilo
    DOCUMENTATION_FIX = "doc_fix"       # Melhoria de documentação

@dataclass
class CorrectionSuggestion:
    """Sugestão de correção."""
    correction_type: CorrectionType
    description: str
    original_code: str
    corrected_code: str
    confidence: float  # 0.0 - 1.0
    explanation: str
    line_numbers: Optional[List[int]] = None

@dataclass
class CorrectionPlan:
    """Plano de correção completo."""
    original_code: str
    corrected_code: str
    suggestions: List[CorrectionSuggestion]
    overall_confidence: float
    summary: str
    validation_improvement: Optional[Dict[str, float]] = None

def auto_correct(error_info: str, original_code: str, 
                context: Dict[str, Any] = None,
                validation_result: OverallValidationResult = None) -> CorrectionPlan:
    """
    Gera correções automáticas baseadas em erros e contexto.
    
    Args:
        error_info: Informações sobre o erro (mensagem, traceback, etc.).
        original_code: Código original com problemas.
        context: Contexto adicional (requisitos, descrição da tarefa, etc.).
        validation_result: Resultado de validação prévia (opcional).
        
    Returns:
        CorrectionPlan: Plano de correção com sugestões.
    """
    logging.info("Iniciando processo de auto-correção.")
    
    if not error_info or not original_code:
        return CorrectionPlan(
            original_code=original_code,
            corrected_code=original_code,
            suggestions=[],
            overall_confidence=0.0,
            summary="Informações insuficientes para correção."
        )
    
    context = context or {}
    
    # Analisar tipo de erro
    error_analysis = _analyze_error_type(error_info, original_code)
    
    # Gerar sugestões de correção
    suggestions = _generate_correction_suggestions(
        error_info, original_code, context, error_analysis, validation_result
    )
    
    # Aplicar correções
    corrected_code = _apply_corrections(original_code, suggestions)
    
    # Calcular confiança geral
    overall_confidence = _calculate_overall_confidence(suggestions)
    
    # Gerar resumo
    summary = _generate_correction_summary(suggestions, overall_confidence)
    
    # Validar melhorias (se resultado de validação foi fornecido)
    validation_improvement = None
    if validation_result:
        validation_improvement = _assess_validation_improvement(
            original_code, corrected_code, validation_result
        )
    
    logging.info(f"Auto-correção concluída. Confiança: {overall_confidence:.2f}")
    
    return CorrectionPlan(
        original_code=original_code,
        corrected_code=corrected_code,
        suggestions=suggestions,
        overall_confidence=overall_confidence,
        summary=summary,
        validation_improvement=validation_improvement
    )

def _analyze_error_type(error_info: str, code: str) -> Dict[str, Any]:
    """Analisa o tipo de erro para direcionar correções."""
    
    analysis = {
        'error_types': [],
        'severity': 'medium',
        'likely_causes': [],
        'affected_lines': []
    }
    
    error_lower = error_info.lower()
    
    # Detectar tipos de erro
    if 'syntaxerror' in error_lower or 'invalid syntax' in error_lower:
        analysis['error_types'].append(CorrectionType.SYNTAX_FIX)
        analysis['severity'] = 'high'
        analysis['likely_causes'].append('Erro de sintaxe Python')
    
    if 'indentationerror' in error_lower or 'indentation' in error_lower:
        analysis['error_types'].append(CorrectionType.SYNTAX_FIX)
        analysis['severity'] = 'high'
        analysis['likely_causes'].append('Problema de indentação')
    
    if 'nameerror' in error_lower or 'not defined' in error_lower:
        analysis['error_types'].append(CorrectionType.LOGIC_FIX)
        analysis['likely_causes'].append('Variável ou função não definida')
    
    if 'typeerror' in error_lower:
        analysis['error_types'].append(CorrectionType.LOGIC_FIX)
        analysis['likely_causes'].append('Tipo de dados incorreto')
    
    if 'attributeerror' in error_lower:
        analysis['error_types'].append(CorrectionType.LOGIC_FIX)
        analysis['likely_causes'].append('Atributo ou método inexistente')
    
    if 'timeout' in error_lower or 'performance' in error_lower:
        analysis['error_types'].append(CorrectionType.PERFORMANCE_FIX)
        analysis['likely_causes'].append('Problema de performance')
    
    # Extrair números de linha se disponíveis
    line_matches = re.findall(r'line (\d+)', error_info)
    analysis['affected_lines'] = [int(line) for line in line_matches]
    
    return analysis

def _generate_correction_suggestions(error_info: str, original_code: str,
                                   context: Dict[str, Any], error_analysis: Dict[str, Any],
                                   validation_result: OverallValidationResult = None) -> List[CorrectionSuggestion]:
    """Gera sugestões de correção baseadas na análise."""
    
    suggestions = []
    
    # Gerar correções específicas por tipo de erro
    for error_type in error_analysis['error_types']:
        if error_type == CorrectionType.SYNTAX_FIX:
            suggestions.extend(_generate_syntax_corrections(error_info, original_code))
        elif error_type == CorrectionType.LOGIC_FIX:
            suggestions.extend(_generate_logic_corrections(error_info, original_code, context))
        elif error_type == CorrectionType.PERFORMANCE_FIX:
            suggestions.extend(_generate_performance_corrections(original_code))
    
    # Gerar correções baseadas em validação
    if validation_result:
        suggestions.extend(_generate_validation_based_corrections(original_code, validation_result))
    
    # Gerar correções com IA para casos complexos
    if not suggestions or error_analysis['severity'] == 'high':
        ai_suggestions = _generate_ai_corrections(error_info, original_code, context)
        suggestions.extend(ai_suggestions)
    
    return suggestions

def _generate_syntax_corrections(error_info: str, code: str) -> List[CorrectionSuggestion]:
    """Gera correções para erros de sintaxe."""
    
    suggestions = []
    
    # Tentar parsear o código para identificar problemas
    try:
        ast.parse(code)
        return suggestions  # Se parseia, não há erro de sintaxe
    except SyntaxError as e:
        line_num = e.lineno
        error_line = code.split('\n')[line_num - 1] if line_num <= len(code.split('\n')) else ""
        
        # Correções comuns
        corrected_line = error_line
        
        # Parênteses não fechados
        if error_line.count('(') > error_line.count(')'):
            corrected_line = error_line + ')'
            suggestions.append(CorrectionSuggestion(
                correction_type=CorrectionType.SYNTAX_FIX,
                description="Adicionar parêntese de fechamento",
                original_code=error_line,
                corrected_code=corrected_line,
                confidence=0.8,
                explanation="Parêntese não fechado detectado",
                line_numbers=[line_num]
            ))
        
        # Dois pontos ausentes
        if any(keyword in error_line for keyword in ['if ', 'for ', 'while ', 'def ', 'class ']):
            if not error_line.rstrip().endswith(':'):
                corrected_line = error_line.rstrip() + ':'
                suggestions.append(CorrectionSuggestion(
                    correction_type=CorrectionType.SYNTAX_FIX,
                    description="Adicionar dois pontos",
                    original_code=error_line,
                    corrected_code=corrected_line,
                    confidence=0.9,
                    explanation="Dois pontos ausentes após declaração",
                    line_numbers=[line_num]
                ))
    
    return suggestions

def _generate_logic_corrections(error_info: str, code: str, context: Dict[str, Any]) -> List[CorrectionSuggestion]:
    """Gera correções para erros de lógica."""
    
    suggestions = []
    
    # NameError - variável não definida
    if 'NameError' in error_info:
        undefined_var = re.search(r"name '(\w+)' is not defined", error_info)
        if undefined_var:
            var_name = undefined_var.group(1)
            
            # Sugerir inicialização da variável
            suggestions.append(CorrectionSuggestion(
                correction_type=CorrectionType.LOGIC_FIX,
                description=f"Inicializar variável '{var_name}'",
                original_code=code,
                corrected_code=f"{var_name} = None  # TODO: Definir valor apropriado\n{code}",
                confidence=0.6,
                explanation=f"Variável '{var_name}' usada sem ser definida"
            ))
    
    # TypeError - problemas de tipo
    if 'TypeError' in error_info:
        if 'unsupported operand type' in error_info:
            suggestions.append(CorrectionSuggestion(
                correction_type=CorrectionType.LOGIC_FIX,
                description="Verificar tipos de dados em operações",
                original_code=code,
                corrected_code=code,  # Requer análise mais específica
                confidence=0.4,
                explanation="Operação entre tipos incompatíveis"
            ))
    
    return suggestions

def _generate_performance_corrections(code: str) -> List[CorrectionSuggestion]:
    """Gera correções para problemas de performance."""
    
    suggestions = []
    
    # Detectar loops ineficientes
    if 'for' in code and 'range(len(' in code:
        suggestions.append(CorrectionSuggestion(
            correction_type=CorrectionType.PERFORMANCE_FIX,
            description="Usar iteração direta em vez de range(len())",
            original_code=code,
            corrected_code=code,  # Requer análise específica
            confidence=0.7,
            explanation="Iteração direta é mais eficiente que range(len())"
        ))
    
    # Detectar concatenação de strings em loop
    if '+=' in code and 'for' in code and ('str' in code or '"' in code):
        suggestions.append(CorrectionSuggestion(
            correction_type=CorrectionType.PERFORMANCE_FIX,
            description="Usar join() para concatenação de strings em loop",
            original_code=code,
            corrected_code=code,  # Requer análise específica
            confidence=0.8,
            explanation="join() é mais eficiente para concatenar múltiplas strings"
        ))
    
    return suggestions

def _generate_validation_based_corrections(code: str, validation_result: OverallValidationResult) -> List[CorrectionSuggestion]:
    """Gera correções baseadas em resultados de validação."""
    
    suggestions = []
    
    for result in validation_result.individual_results:
        if not result.passed and result.score < 0.5:
            if 'documentação' in result.criteria_name.lower():
                suggestions.append(CorrectionSuggestion(
                    correction_type=CorrectionType.DOCUMENTATION_FIX,
                    description="Adicionar documentação às funções",
                    original_code=code,
                    corrected_code=_add_basic_docstrings(code),
                    confidence=0.9,
                    explanation="Funções sem documentação adequada"
                ))
            
            elif 'erro' in result.criteria_name.lower():
                suggestions.append(CorrectionSuggestion(
                    correction_type=CorrectionType.LOGIC_FIX,
                    description="Adicionar tratamento de erros",
                    original_code=code,
                    corrected_code=_add_basic_error_handling(code),
                    confidence=0.7,
                    explanation="Falta tratamento de erros"
                ))
    
    return suggestions

def _generate_ai_corrections(error_info: str, code: str, context: Dict[str, Any]) -> List[CorrectionSuggestion]:
    """Gera correções usando IA para casos complexos."""
    
    prompt = dedent(f"""
        Você é um Especialista em Correção de Código Python.
        
        Analise o erro e o código fornecidos e gere correções específicas.
        
        **Erro/Problema:**
        {error_info}
        
        **Código Original:**
        ```python
        {code}
        ```
        
        **Contexto Adicional:**
        {context.get('task_description', 'Não especificado')}
        
        **Forneça correções no formato:**
        
        CORREÇÃO 1:
        TIPO: [syntax_fix/logic_fix/performance_fix/security_fix/style_fix/doc_fix]
        DESCRIÇÃO: [Descrição breve da correção]
        CONFIANÇA: [0.0-1.0]
        EXPLICAÇÃO: [Explicação detalhada]
        CÓDIGO_CORRIGIDO:
        ```python
        [código corrigido]
        ```
        
        CORREÇÃO 2:
        [Se houver mais correções...]
        
        **Foque em correções práticas e específicas.**
    """)
    
    try:
        response = call_gemini(prompt)
        return _parse_ai_corrections(response, code)
    except Exception as e:
        logging.warning(f"Erro ao gerar correções com IA: {e}")
        return []

def _parse_ai_corrections(response: str, original_code: str) -> List[CorrectionSuggestion]:
    """Parseia correções geradas pela IA."""
    
    suggestions = []
    sections = response.split('CORREÇÃO')
    
    for section in sections[1:]:  # Pular primeira seção vazia
        try:
            lines = section.strip().split('\n')
            
            correction_type = CorrectionType.LOGIC_FIX  # padrão
            description = ""
            confidence = 0.5
            explanation = ""
            corrected_code = original_code
            
            i = 0
            while i < len(lines):
                line = lines[i].strip()
                
                if line.startswith('TIPO:'):
                    type_str = line.split(':', 1)[1].strip().lower()
                    try:
                        correction_type = CorrectionType(type_str)
                    except ValueError:
                        pass
                
                elif line.startswith('DESCRIÇÃO:'):
                    description = line.split(':', 1)[1].strip()
                
                elif line.startswith('CONFIANÇA:'):
                    try:
                        confidence = float(line.split(':', 1)[1].strip())
                        confidence = max(0.0, min(1.0, confidence))
                    except ValueError:
                        pass
                
                elif line.startswith('EXPLICAÇÃO:'):
                    explanation = line.split(':', 1)[1].strip()
                
                elif line.startswith('CÓDIGO_CORRIGIDO:'):
                    # Extrair código entre ```python e ```
                    code_lines = []
                    i += 1
                    in_code_block = False
                    
                    while i < len(lines):
                        if '```python' in lines[i]:
                            in_code_block = True
                        elif '```' in lines[i] and in_code_block:
                            break
                        elif in_code_block:
                            code_lines.append(lines[i])
                        i += 1
                    
                    if code_lines:
                        corrected_code = '\n'.join(code_lines)
                
                i += 1
            
            if description:  # Só adicionar se tiver descrição
                suggestions.append(CorrectionSuggestion(
                    correction_type=correction_type,
                    description=description,
                    original_code=original_code,
                    corrected_code=corrected_code,
                    confidence=confidence,
                    explanation=explanation
                ))
        
        except Exception as e:
            logging.warning(f"Erro ao parsear correção: {e}")
            continue
    
    return suggestions

def _apply_corrections(original_code: str, suggestions: List[CorrectionSuggestion]) -> str:
    """Aplica correções ao código original."""
    
    if not suggestions:
        return original_code
    
    # Aplicar correção com maior confiança
    best_suggestion = max(suggestions, key=lambda s: s.confidence)
    
    if best_suggestion.confidence >= 0.7:
        return best_suggestion.corrected_code
    else:
        return original_code  # Não aplicar se confiança for baixa

def _calculate_overall_confidence(suggestions: List[CorrectionSuggestion]) -> float:
    """Calcula confiança geral das correções."""
    
    if not suggestions:
        return 0.0
    
    return sum(s.confidence for s in suggestions) / len(suggestions)

def _generate_correction_summary(suggestions: List[CorrectionSuggestion], 
                               overall_confidence: float) -> str:
    """Gera resumo das correções."""
    
    if not suggestions:
        return "Nenhuma correção sugerida."
    
    summary = f"Auto-Correção - Confiança Geral: {overall_confidence:.2f}\n\n"
    summary += f"Total de Sugestões: {len(suggestions)}\n\n"
    
    for i, suggestion in enumerate(suggestions, 1):
        confidence_icon = "🟢" if suggestion.confidence >= 0.8 else "🟡" if suggestion.confidence >= 0.5 else "🔴"
        summary += f"{confidence_icon} {i}. {suggestion.description}\n"
        summary += f"   Tipo: {suggestion.correction_type.value}\n"
        summary += f"   Confiança: {suggestion.confidence:.2f}\n"
        summary += f"   Explicação: {suggestion.explanation}\n\n"
    
    return summary.strip()

def _assess_validation_improvement(original_code: str, corrected_code: str,
                                 original_validation: OverallValidationResult) -> Dict[str, float]:
    """Avalia melhoria na validação após correções."""
    
    # Esta função seria implementada para re-validar o código corrigido
    # e comparar com a validação original
    
    return {
        'original_score': original_validation.overall_score,
        'estimated_improvement': 0.2,  # Placeholder
        'confidence': 0.6
    }

def _add_basic_docstrings(code: str) -> str:
    """Adiciona docstrings básicas às funções."""
    
    try:
        tree = ast.parse(code)
        lines = code.split('\n')
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and ast.get_docstring(node) is None:
                # Adicionar docstring básica
                func_line = node.lineno - 1
                indent = len(lines[func_line]) - len(lines[func_line].lstrip())
                docstring = ' ' * (indent + 4) + f'"""Função {node.name}."""'
                lines.insert(func_line + 1, docstring)
        
        return '\n'.join(lines)
    except:
        return code

def _add_basic_error_handling(code: str) -> str:
    """Adiciona tratamento básico de erros."""
    
    # Implementação simplificada - envolver código principal em try/except
    if 'try:' not in code:
        return f"""try:
{chr(10).join('    ' + line for line in code.split(chr(10)))}
except Exception as e:
    print(f"Erro: {{e}}")
    raise"""
    
    return code

# Exemplo de uso
if __name__ == "__main__":
    # Teste da auto-correção
    error = "NameError: name 'x' is not defined"
    code = """
def test_function():
    result = x + 5
    return result

print(test_function())
"""
    
    correction_plan = auto_correct(error, code)
    print(correction_plan.summary)
    print("\nCódigo Corrigido:")
    print(correction_plan.corrected_code)