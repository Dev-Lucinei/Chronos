"""
self_correction_tool_fixed.py: Versão corrigida da ferramenta de Auto-Correção.

Esta versão corrige os problemas identificados pela validação:
1. Correção de erros de sintaxe em código corrigido
2. Aplicação efetiva de correções quando erros são reportados
3. Melhoria na performance e timeout
4. Validação mais rigorosa de entrada e saída
"""

import logging
import ast
import re
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CorrectionType(Enum):
    """Tipos de correção disponíveis para auto-correção de código."""
    SYNTAX_FIX = "syntax_fix"
    LOGIC_FIX = "logic_fix"
    PERFORMANCE_FIX = "performance_fix"
    SECURITY_FIX = "security_fix"
    STYLE_FIX = "style_fix"
    DOCUMENTATION_FIX = "doc_fix"

@dataclass
class CorrectionSuggestion:
    """Representa uma sugestão de correção para código problemático."""
    correction_type: CorrectionType
    description: str
    original_code: str
    corrected_code: str
    confidence: float
    line_numbers: Optional[List[int]] = None

@dataclass
class CorrectionPlan:
    """Plano completo de correção com todas as sugestões e melhorias."""
    original_code: str
    corrected_code: str
    suggestions: List[CorrectionSuggestion]
    overall_confidence: float
    summary: str
    validation_improvement: Optional[Dict[str, Any]] = None

def auto_correct_fixed(error_info: Union[str, None], 
                      original_code: Union[str, None], 
                      context: Optional[Dict[str, Any]] = None,
                      timeout_seconds: int = 10) -> CorrectionPlan:
    """
    Versão corrigida da função de auto correção.
    
    Correções implementadas:
    1. Validação rigorosa de sintaxe do código corrigido
    2. Aplicação efetiva de correções para erros conhecidos
    3. Timeout para evitar travamentos
    4. Melhor tratamento de casos edge
    
    Args:
        error_info: Informações sobre o erro
        original_code: Código original com problemas
        context: Contexto adicional
        timeout_seconds: Timeout máximo para processamento
        
    Returns:
        CorrectionPlan: Plano de correção validado
    """
    import time
    start_time = time.time()
    
    logger.info("Iniciando processo de auto-correção corrigido")
    
    # Validação de entrada mais rigorosa
    if not _validate_inputs_fixed(error_info, original_code, context):
        return _create_empty_correction_plan_fixed(original_code or "")
    
    # Normalização
    error_info = error_info or ""
    original_code = original_code or ""
    context = context or {}
    
    # Tratamento de código vazio
    if not original_code.strip():
        logger.info("Código original está vazio")
        return CorrectionPlan(
            original_code=original_code,
            corrected_code=original_code,
            suggestions=[],
            overall_confidence=0.0,
            summary="Código original está vazio - nenhuma correção necessária."
        )
    
    try:
        # Executar correção com timeout
        return _perform_correction_with_timeout(
            error_info, original_code, context, timeout_seconds, start_time
        )
    except Exception as e:
        logger.error(f"Erro durante auto-correção: {e}")
        return _create_error_correction_plan_fixed(original_code, str(e))

def _validate_inputs_fixed(error_info: Any, original_code: Any, context: Any) -> bool:
    """Validação rigorosa de entrada."""
    try:
        # Validar tipos
        if error_info is not None and not isinstance(error_info, str):
            logger.error(f"error_info deve ser string ou None, recebido: {type(error_info)}")
            return False
            
        if original_code is not None and not isinstance(original_code, str):
            logger.error(f"original_code deve ser string ou None, recebido: {type(original_code)}")
            return False
            
        if context is not None and not isinstance(context, dict):
            logger.error(f"context deve ser dict ou None, recebido: {type(context)}")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"Erro na validação de entrada: {e}")
        return False

def _perform_correction_with_timeout(error_info: str, original_code: str, 
                                   context: Dict[str, Any], timeout_seconds: int,
                                   start_time: float) -> CorrectionPlan:
    """Executa correção com controle de timeout."""
    
    # Analisar tipo de erro
    error_analysis = _analyze_error_type_fixed(error_info, original_code)
    
    # Verificar timeout
    if time.time() - start_time > timeout_seconds:
        logger.warning("Timeout atingido durante análise")
        return _create_timeout_correction_plan(original_code)
    
    # Gerar sugestões de correção
    suggestions = _generate_correction_suggestions_fixed(
        error_info, original_code, context, error_analysis
    )
    
    # Verificar timeout novamente
    if time.time() - start_time > timeout_seconds:
        logger.warning("Timeout atingido durante geração de sugestões")
        return _create_timeout_correction_plan(original_code)
    
    # Aplicar correções com validação
    corrected_code = _apply_corrections_with_validation(original_code, suggestions)
    
    # Calcular confiança
    overall_confidence = _calculate_overall_confidence_fixed(suggestions)
    
    # Gerar resumo
    summary = _generate_correction_summary_fixed(suggestions, overall_confidence)
    
    logger.info(f"Auto-correção concluída. Confiança: {overall_confidence:.2f}")
    
    return CorrectionPlan(
        original_code=original_code,
        corrected_code=corrected_code,
        suggestions=suggestions,
        overall_confidence=overall_confidence,
        summary=summary
    )

def _analyze_error_type_fixed(error_info: str, code: str) -> Dict[str, Any]:
    """Análise melhorada de tipos de erro."""
    analysis = {
        'error_types': [],
        'severity': 'medium',
        'likely_causes': [],
        'affected_lines': []
    }
    
    if not error_info:
        return analysis
    
    error_lower = error_info.lower()
    
    # Detectar tipos específicos de erro
    if 'syntaxerror' in error_lower or 'invalid syntax' in error_lower:
        analysis['error_types'].append(CorrectionType.SYNTAX_FIX)
        analysis['severity'] = 'high'
        analysis['likely_causes'].append('Erro de sintaxe Python')
    
    if 'indentationerror' in error_lower or 'expected an indented block' in error_lower:
        analysis['error_types'].append(CorrectionType.SYNTAX_FIX)
        analysis['severity'] = 'high'
        analysis['likely_causes'].append('Problema de indentação')
    
    if 'nameerror' in error_lower or 'not defined' in error_lower:
        analysis['error_types'].append(CorrectionType.LOGIC_FIX)
        analysis['severity'] = 'medium'
        analysis['likely_causes'].append('Variável ou função não definida')
    
    if 'importerror' in error_lower or 'modulenotfounderror' in error_lower:
        analysis['error_types'].append(CorrectionType.LOGIC_FIX)
        analysis['severity'] = 'medium'
        analysis['likely_causes'].append('Módulo não importado')
    
    # Extrair números de linha se disponíveis
    line_matches = re.findall(r'line (\d+)', error_info)
    if line_matches:
        analysis['affected_lines'] = [int(line) for line in line_matches]
    
    return analysis

def _generate_correction_suggestions_fixed(error_info: str, original_code: str,
                                         context: Dict[str, Any], 
                                         error_analysis: Dict[str, Any]) -> List[CorrectionSuggestion]:
    """Gera sugestões de correção mais efetivas."""
    suggestions = []
    
    # Correções específicas baseadas no tipo de erro
    for error_type in error_analysis['error_types']:
        
        if error_type == CorrectionType.SYNTAX_FIX:
            syntax_suggestions = _fix_syntax_errors(error_info, original_code)
            suggestions.extend(syntax_suggestions)
        
        elif error_type == CorrectionType.LOGIC_FIX:
            logic_suggestions = _fix_logic_errors(error_info, original_code)
            suggestions.extend(logic_suggestions)
    
    # Se não há erros específicos, fazer análise geral
    if not suggestions and not error_info:
        general_suggestions = _generate_general_improvements(original_code)
        suggestions.extend(general_suggestions)
    
    return suggestions

def _fix_syntax_errors(error_info: str, code: str) -> List[CorrectionSuggestion]:
    """Corrige erros de sintaxe específicos."""
    suggestions = []
    
    # Correção 1: Parênteses não fechados
    if 'unexpected EOF' in error_info or 'EOF while scanning' in error_info:
        if code.count('(') > code.count(')'):
            corrected = code + ')'
            suggestions.append(CorrectionSuggestion(
                correction_type=CorrectionType.SYNTAX_FIX,
                description="Adicionar parêntese de fechamento",
                original_code=code,
                corrected_code=corrected,
                confidence=0.9
            ))
    
    # Correção 2: Indentação
    if 'expected an indented block' in error_info:
        lines = code.split('\n')
        corrected_lines = []
        
        for i, line in enumerate(lines):
            corrected_lines.append(line)
            # Se a linha termina com ':' e a próxima não está indentada
            if (line.strip().endswith(':') and 
                i + 1 < len(lines) and 
                lines[i + 1].strip() and 
                not lines[i + 1].startswith('    ')):
                # Indentar a próxima linha
                if i + 1 < len(lines):
                    corrected_lines.append('    ' + lines[i + 1])
                    i += 1  # Pular a linha original
        
        corrected = '\n'.join(corrected_lines)
        if corrected != code:
            suggestions.append(CorrectionSuggestion(
                correction_type=CorrectionType.SYNTAX_FIX,
                description="Corrigir indentação",
                original_code=code,
                corrected_code=corrected,
                confidence=0.8
            ))
    
    return suggestions

def _fix_logic_errors(error_info: str, code: str) -> List[CorrectionSuggestion]:
    """Corrige erros de lógica específicos."""
    suggestions = []
    
    # Correção 1: Variável não definida
    if 'not defined' in error_info:
        # Extrair nome da variável
        match = re.search(r"name '(\w+)' is not defined", error_info)
        if match:
            var_name = match.group(1)
            
            # Sugerir definição da variável
            if var_name == 'os':
                corrected = f"import os\n{code}"
                suggestions.append(CorrectionSuggestion(
                    correction_type=CorrectionType.LOGIC_FIX,
                    description=f"Importar módulo {var_name}",
                    original_code=code,
                    corrected_code=corrected,
                    confidence=0.9
                ))
            else:
                corrected = f"{var_name} = None  # TODO: Definir valor apropriado\n{code}"
                suggestions.append(CorrectionSuggestion(
                    correction_type=CorrectionType.LOGIC_FIX,
                    description=f"Definir variável {var_name}",
                    original_code=code,
                    corrected_code=corrected,
                    confidence=0.6
                ))
    
    return suggestions

def _generate_general_improvements(code: str) -> List[CorrectionSuggestion]:
    """Gera melhorias gerais para código sem erros específicos."""
    suggestions = []
    
    # Verificar se função não tem return
    if 'def ' in code and 'return' not in code:
        lines = code.split('\n')
        corrected_lines = []
        
        for line in lines:
            corrected_lines.append(line)
            # Se é uma definição de função, adicionar return
            if line.strip().startswith('def ') and line.strip().endswith(':'):
                # Encontrar a última linha da função e adicionar return
                pass
        
        # Adicionar return na última linha da função
        if corrected_lines:
            # Encontrar indentação da função
            indent = '    '  # Indentação padrão
            corrected_lines.append(f"{indent}return result")
            
            corrected = '\n'.join(corrected_lines)
            suggestions.append(CorrectionSuggestion(
                correction_type=CorrectionType.LOGIC_FIX,
                description="Adicionar statement return à função",
                original_code=code,
                corrected_code=corrected,
                confidence=0.7
            ))
    
    return suggestions

def _apply_corrections_with_validation(original_code: str, 
                                     suggestions: List[CorrectionSuggestion]) -> str:
    """Aplica correções com validação de sintaxe."""
    if not suggestions:
        return original_code
    
    # Aplicar a correção com maior confiança
    best_suggestion = max(suggestions, key=lambda s: s.confidence)
    corrected_code = best_suggestion.corrected_code
    
    # Validar sintaxe do código corrigido
    try:
        ast.parse(corrected_code)
        logger.info("Código corrigido validado com sucesso")
        return corrected_code
    except SyntaxError as e:
        logger.warning(f"Código corrigido tem erro de sintaxe: {e}")
        # Tentar próxima melhor sugestão
        remaining_suggestions = [s for s in suggestions if s != best_suggestion]
        if remaining_suggestions:
            return _apply_corrections_with_validation(original_code, remaining_suggestions)
        else:
            # Se nenhuma correção é válida, retornar código original
            logger.warning("Nenhuma correção válida encontrada, retornando código original")
            return original_code

def _calculate_overall_confidence_fixed(suggestions: List[CorrectionSuggestion]) -> float:
    """Calcula confiança geral das correções."""
    if not suggestions:
        return 0.0
    
    # Média ponderada das confianças
    total_confidence = sum(s.confidence for s in suggestions)
    return min(1.0, total_confidence / len(suggestions))

def _generate_correction_summary_fixed(suggestions: List[CorrectionSuggestion], 
                                     confidence: float) -> str:
    """Gera resumo das correções aplicadas."""
    if not suggestions:
        return "Nenhuma correção necessária."
    
    summary_parts = []
    summary_parts.append(f"Aplicadas {len(suggestions)} correções:")
    
    for suggestion in suggestions:
        summary_parts.append(f"- {suggestion.description} (confiança: {suggestion.confidence:.2f})")
    
    summary_parts.append(f"Confiança geral: {confidence:.2f}")
    
    return " ".join(summary_parts)

def _create_empty_correction_plan_fixed(original_code: str) -> CorrectionPlan:
    """Cria plano vazio para entrada inválida."""
    return CorrectionPlan(
        original_code=original_code,
        corrected_code=original_code,
        suggestions=[],
        overall_confidence=0.0,
        summary="Entrada inválida - não foi possível processar a correção."
    )

def _create_error_correction_plan_fixed(original_code: str, error_msg: str) -> CorrectionPlan:
    """Cria plano de correção para casos de erro."""
    return CorrectionPlan(
        original_code=original_code,
        corrected_code=original_code,
        suggestions=[],
        overall_confidence=0.0,
        summary=f"Erro durante processamento: {error_msg}"
    )

def _create_timeout_correction_plan(original_code: str) -> CorrectionPlan:
    """Cria plano de correção para casos de timeout."""
    return CorrectionPlan(
        original_code=original_code,
        corrected_code=original_code,
        suggestions=[],
        overall_confidence=0.0,
        summary="Timeout atingido durante processamento - correção não completada."
    )

# Importar time no início do arquivo
import time