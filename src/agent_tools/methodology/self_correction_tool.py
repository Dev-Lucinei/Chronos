"""
self_correction_tool.py: Ferramenta para Auto-Correção de Código.

Esta ferramenta analisa erros e falhas em implementações e gera correções 
automáticas ou sugestões de melhoria seguindo as melhores práticas de 
desenvolvimento Python.

Funcionalidades principais:
- Análise automática de tipos de erro
- Geração de sugestões de correção
- Aplicação de correções com base em confiança
- Validação de melhorias
- Suporte a correções de sintaxe, lógica, performance e documentação

Exemplo de uso:
    from agent_tools.methodology import auto_correct
    
    error_info = "NameError: name 'x' is not defined"
    code = "print(x)"
    
    correction_plan = auto_correct(error_info, code)
    print(correction_plan.corrected_code)
"""

import logging
import re
import ast
from typing import Dict, Any, List, Optional, Union
from textwrap import dedent
from dataclasses import dataclass
from enum import Enum

from ..api.gemini_api import call_gemini
from .validation_tool import OverallValidationResult

# Configuração de logging
logger = logging.getLogger(__name__)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)

class CorrectionType(Enum):
    """
    Tipos de correção disponíveis para auto-correção de código.
    
    Attributes:
        SYNTAX_FIX: Correção de erros de sintaxe Python
        LOGIC_FIX: Correção de erros de lógica e runtime
        PERFORMANCE_FIX: Otimização de performance e eficiência
        SECURITY_FIX: Correção de vulnerabilidades de segurança
        STYLE_FIX: Melhoria de estilo e conformidade PEP 8
        DOCUMENTATION_FIX: Melhoria de documentação e docstrings
    """
    SYNTAX_FIX = "syntax_fix"
    LOGIC_FIX = "logic_fix"
    PERFORMANCE_FIX = "performance_fix"
    SECURITY_FIX = "security_fix"
    STYLE_FIX = "style_fix"
    DOCUMENTATION_FIX = "doc_fix"

@dataclass
class CorrectionSuggestion:
    """
    Representa uma sugestão de correção para código problemático.
    
    Attributes:
        correction_type: Tipo de correção (sintaxe, lógica, etc.)
        description: Descrição breve da correção sugerida
        original_code: Código original com problema
        corrected_code: Código corrigido sugerido
        confidence: Nível de confiança da correção (0.0 - 1.0)
        explanation: Explicação detalhada da correção
        line_numbers: Números das linhas afetadas (opcional)
    """
    correction_type: CorrectionType
    description: str
    original_code: str
    corrected_code: str
    confidence: float
    explanation: str
    line_numbers: Optional[List[int]] = None
    
    def __post_init__(self):
        """Valida os dados após inicialização."""
        if not isinstance(self.confidence, (int, float)):
            raise TypeError("confidence deve ser um número")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence deve estar entre 0.0 e 1.0")
        if not isinstance(self.description, str) or not self.description.strip():
            raise ValueError("description deve ser uma string não vazia")
        if not isinstance(self.original_code, str):
            raise TypeError("original_code deve ser uma string")
        if not isinstance(self.corrected_code, str):
            raise TypeError("corrected_code deve ser uma string")

@dataclass
class CorrectionPlan:
    """
    Plano completo de correção com todas as sugestões e melhorias.
    
    Attributes:
        original_code: Código original antes das correções
        corrected_code: Código final após aplicar correções
        suggestions: Lista de todas as sugestões de correção
        overall_confidence: Confiança geral do plano (0.0 - 1.0)
        summary: Resumo textual das correções aplicadas
        validation_improvement: Métricas de melhoria na validação (opcional)
    """
    original_code: str
    corrected_code: str
    suggestions: List[CorrectionSuggestion]
    overall_confidence: float
    summary: str
    validation_improvement: Optional[Dict[str, float]] = None
    
    def __post_init__(self):
        """Valida os dados após inicialização."""
        if not isinstance(self.overall_confidence, (int, float)):
            raise TypeError("overall_confidence deve ser um número")
        if not 0.0 <= self.overall_confidence <= 1.0:
            raise ValueError("overall_confidence deve estar entre 0.0 e 1.0")
        if not isinstance(self.suggestions, list):
            raise TypeError("suggestions deve ser uma lista")
        if not isinstance(self.summary, str):
            raise TypeError("summary deve ser uma string")
    
    def __str__(self) -> str:
        """Representação em string do plano de correção."""
        result = f"🔧 Plano de Auto-Correção\n"
        result += f"📊 Confiança: {self.overall_confidence:.1%}\n\n"
        result += f"📝 Resumo:\n{self.summary}\n\n"
        
        if self.suggestions:
            result += f"💡 Sugestões de Correção ({len(self.suggestions)}):\n"
            for i, suggestion in enumerate(self.suggestions, 1):
                # Determinar ícone baseado na confiança
                if suggestion.confidence >= 0.8:
                    icon = "🟢"
                elif suggestion.confidence >= 0.5:
                    icon = "🟡"
                else:
                    icon = "🔴"
                
                result += f"  {i}. {icon} [{suggestion.correction_type.value}] {suggestion.description}\n"
                result += f"     Confiança: {suggestion.confidence:.1%}\n"
        
        if self.validation_improvement:
            result += "\n📈 Melhorias na Validação:\n"
            for metric, value in self.validation_improvement.items():
                result += f"  • {metric}: {value:.1%}\n"
        
        result += f"\n✨ Código Corrigido:\n```python\n{self.corrected_code}\n```\n"
        
        return result
    
    def __repr__(self) -> str:
        """Representação para debug."""
        return f"CorrectionPlan(suggestions={len(self.suggestions)}, confidence={self.overall_confidence:.2f})"
    
    def __len__(self) -> int:
        """Retorna número de sugestões."""
        return len(self.suggestions)

def auto_correct(error_info: Union[str, None], 
                original_code: Union[str, None], 
                context: Optional[Dict[str, Any]] = None,
                validation_result: Optional[OverallValidationResult] = None,
                timeout_seconds: int = 10) -> CorrectionPlan:
    """
    Gera correções automáticas baseadas em erros e contexto.
    
    Esta função analisa erros de código e gera sugestões de correção
    automáticas usando análise estática, padrões conhecidos e IA.
    
    Args:
        error_info: Informações sobre o erro (mensagem, traceback, etc.).
                   Pode ser None para análise geral de qualidade.
        original_code: Código original com problemas. Deve ser uma string válida.
        context: Contexto adicional como requisitos, descrição da tarefa, etc.
        validation_result: Resultado de validação prévia para correções direcionadas.
        
    Returns:
        CorrectionPlan: Plano completo de correção com sugestões e código corrigido.
        
    Raises:
        TypeError: Se os tipos de entrada não forem válidos.
        ValueError: Se os valores de entrada forem inválidos.
        
    Example:
        >>> error = "NameError: name 'x' is not defined"
        >>> code = "print(x)"
        >>> plan = auto_correct(error, code)
        >>> print(plan.corrected_code)
    """
    logger.info("Iniciando processo de auto-correção")
    
    # Validação rigorosa de entrada
    if not _validate_inputs(error_info, original_code, context, validation_result):
        return _create_empty_correction_plan(original_code or "")
    
    # Normalização de entradas
    error_info = error_info or ""
    original_code = original_code or ""
    context = context or {}
    
    # Tratamento de entrada vazia
    if not original_code.strip():
        logger.warning("Código original está vazio")
        return CorrectionPlan(
            original_code=original_code,
            corrected_code=original_code,
            suggestions=[],
            overall_confidence=0.0,
            summary="Código original está vazio - nenhuma correção necessária."
        )
    
    # Tratamento de código muito grande (>1MB)
    if len(original_code) > 1024 * 1024:  # 1MB
        logger.warning("Código muito grande para processamento eficiente")
        return _handle_large_code(error_info, original_code, context)
    
    try:
        import time
        start_time = time.time()
        return _perform_correction_with_timeout(error_info, original_code, context, validation_result, timeout_seconds, start_time)
    except Exception as e:
        logger.error(f"Erro durante auto-correção: {e}")
        return _create_error_correction_plan(original_code, str(e))
def _validate_inputs(error_info: Any, original_code: Any, 
                    context: Any, validation_result: Any) -> bool:
    """
    Valida os tipos e valores dos parâmetros de entrada.
    
    Args:
        error_info: Informação do erro para validar
        original_code: Código original para validar
        context: Contexto para validar
        validation_result: Resultado de validação para validar
        
    Returns:
        bool: True se todas as validações passaram, False caso contrário
    """
    try:
        # Validar error_info
        if error_info is not None and not isinstance(error_info, str):
            logger.error(f"error_info deve ser string ou None, recebido: {type(error_info)}")
            return False
            
        # Validar original_code
        if original_code is not None and not isinstance(original_code, str):
            logger.error(f"original_code deve ser string ou None, recebido: {type(original_code)}")
            return False
            
        # Validar context
        if context is not None and not isinstance(context, dict):
            logger.error(f"context deve ser dict ou None, recebido: {type(context)}")
            return False
            
        # Validar validation_result
        if (validation_result is not None and 
            not isinstance(validation_result, OverallValidationResult)):
            logger.error(f"validation_result deve ser OverallValidationResult ou None")
            return False
            
        return True
        
    except (TypeError, AttributeError) as e:
        logger.error("Erro na validação de entrada: %s", e)
        return False


def _create_empty_correction_plan(original_code: str) -> CorrectionPlan:
    """
    Cria um plano de correção vazio para casos de entrada inválida.
    
    Args:
        original_code: Código original
        
    Returns:
        CorrectionPlan: Plano vazio com mensagem de erro
    """
    return CorrectionPlan(
        original_code=original_code,
        corrected_code=original_code,
        suggestions=[],
        overall_confidence=0.0,
        summary="Entrada inválida - não foi possível processar a correção."
    )


def _handle_large_code(error_info: str, original_code: str, 
                      context: Dict[str, Any]) -> CorrectionPlan:
    """
    Trata código muito grande com estratégia otimizada.
    
    Args:
        error_info: Informação do erro
        original_code: Código original (grande)
        context: Contexto adicional
        
    Returns:
        CorrectionPlan: Plano com estratégia otimizada para código grande
    """
    logger.info("Aplicando estratégia otimizada para código grande")
    
    # Para código muito grande, focar apenas em correções críticas
    critical_suggestions = []
    
    # Análise rápida de erros críticos
    if "SyntaxError" in error_info or "IndentationError" in error_info:
        try:
            ast.parse(original_code)
        except SyntaxError as e:
            critical_suggestions.append(CorrectionSuggestion(
                correction_type=CorrectionType.SYNTAX_FIX,
                description=f"Erro de sintaxe na linha {e.lineno}",
                original_code=original_code,
                corrected_code=original_code,  # Mantém original para código grande
                confidence=0.8,
                explanation=f"Erro de sintaxe detectado: {e.msg}"
            ))
    
    return CorrectionPlan(
        original_code=original_code,
        corrected_code=original_code,
        suggestions=critical_suggestions,
        overall_confidence=0.5,
        summary="Código muito grande - análise limitada a erros críticos."
    )


def _create_error_correction_plan(original_code: str, error_msg: str) -> CorrectionPlan:
    """
    Cria um plano de correção para casos de erro interno.
    
    Args:
        original_code: Código original
        error_msg: Mensagem de erro
        
    Returns:
        CorrectionPlan: Plano indicando erro interno
    """
    return CorrectionPlan(
        original_code=original_code,
        corrected_code=original_code,
        suggestions=[],
        overall_confidence=0.0,
        summary=f"Erro interno durante correção: {error_msg}"
    )


def _perform_correction(error_info: str, original_code: str, 
                       context: Dict[str, Any], 
                       validation_result: Optional[OverallValidationResult]) -> CorrectionPlan:
    """
    Executa o processo principal de correção.
    
    Args:
        error_info: Informação do erro
        original_code: Código original
        context: Contexto adicional
        validation_result: Resultado de validação
        
    Returns:
        CorrectionPlan: Plano de correção completo
    """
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
    
    logger.info(f"Auto-correção concluída. Confiança: {overall_confidence:.2f}")
    
    return CorrectionPlan(
        original_code=original_code,
        corrected_code=corrected_code,
        suggestions=suggestions,
        overall_confidence=overall_confidence,
        summary=summary,
        validation_improvement=validation_improvement
    )

def _analyze_error_type(error_info: str, code: str) -> Dict[str, Any]:
    """
    Analisa o tipo de erro para direcionar correções específicas.
    
    Examina a mensagem de erro e o código para identificar padrões
    conhecidos e determinar o tipo de correção mais apropriado.
    
    Args:
        error_info: Mensagem de erro ou descrição do problema
        code: Código fonte para análise
        
    Returns:
        Dict contendo:
        - error_types: Lista de tipos de erro identificados
        - severity: Nível de severidade ('low', 'medium', 'high')
        - likely_causes: Lista de causas prováveis
        - affected_lines: Números das linhas afetadas
        
    Example:
        >>> analysis = _analyze_error_type("SyntaxError: invalid syntax", "print(")
        >>> analysis['error_types']
        [<CorrectionType.SYNTAX_FIX: 'syntax_fix'>]
    """
    analysis = {
        'error_types': [],
        'severity': 'medium',
        'likely_causes': [],
        'affected_lines': []
    }
    
    if not error_info or not isinstance(error_info, str):
        return analysis
    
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
    """
    Adiciona tratamento básico de erros ao código.
    
    Envolve o código principal em blocos try/except apropriados
    para capturar e tratar exceções comuns.
    
    Args:
        code: Código original sem tratamento de erros
        
    Returns:
        str: Código com tratamento de erros adicionado
    """
    if not code or not isinstance(code, str):
        return code
        
    # Se já tem tratamento de erro, não modificar
    if 'try:' in code and 'except' in code:
        return code
    
    # Adicionar tratamento básico
    indented_code = '\n'.join('    ' + line for line in code.split('\n'))
    
    return f"""try:
{indented_code}
except FileNotFoundError as e:
    print(f"Arquivo não encontrado: {{e}}")
    raise
except ValueError as e:
    print(f"Valor inválido: {{e}}")
    raise
except TypeError as e:
    print(f"Tipo inválido: {{e}}")
    raise
except Exception as e:
    print(f"Erro inesperado: {{e}}")
    raise"""


def check_dependencies() -> Dict[str, bool]:
    """
    Verifica se as dependências necessárias estão disponíveis.
    
    Returns:
        Dict[str, bool]: Mapeamento de dependência -> disponível
    """
    dependencies = {}
    
    # Verificar dependências principais (ast e re são built-in)
    dependencies['ast'] = True
    dependencies['re'] = True
    
    try:
        from ..api.gemini_api import call_gemini  # noqa: F401
        dependencies['gemini_api'] = True
    except ImportError:
        dependencies['gemini_api'] = False
    
    try:
        from .validation_tool import OverallValidationResult  # noqa: F401
        dependencies['validation_tool'] = True
    except ImportError:
        dependencies['validation_tool'] = False
    
    return dependencies


def validate_code_syntax(code: str) -> tuple[bool, Optional[str]]:
    """
    Valida a sintaxe do código Python.
    
    Args:
        code: Código Python para validar
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not code or not isinstance(code, str):
        return False, "Código inválido ou vazio"
    
    try:
        ast.parse(code)
        return True, None
    except SyntaxError as e:
        return False, f"Erro de sintaxe na linha {e.lineno}: {e.msg}"
    except (TypeError, ValueError) as e:
        return False, f"Erro ao validar sintaxe: {e}"


def handle_file_not_found_error(file_path: str, default_content: str = "") -> str:
    """
    Trata erro de arquivo não encontrado com fallback gracioso.
    
    Args:
        file_path: Caminho do arquivo que não foi encontrado
        default_content: Conteúdo padrão a ser usado
        
    Returns:
        str: Conteúdo padrão ou mensagem de erro
    """
    logger.warning("Arquivo não encontrado: %s", file_path)
    
    if default_content:
        logger.info("Usando conteúdo padrão")
        return default_content
    
    # Criar conteúdo mínimo baseado no tipo de arquivo
    if file_path.endswith('.py'):
        return '# Arquivo Python vazio\npass\n'
    elif file_path.endswith('.txt'):
        return '# Arquivo de texto vazio\n'
    else:
        return '# Arquivo vazio\n'

def main():
    """
    Função principal para demonstração e testes da ferramenta.
    
    Executa exemplos de auto-correção para diferentes tipos de erro
    e demonstra o uso da API.
    """
    print("=== Demonstração da Ferramenta de Auto-Correção ===\n")
    
    # Verificar dependências
    deps = check_dependencies()
    missing_deps = [dep for dep, available in deps.items() if not available]
    
    if missing_deps:
        print(f"⚠️  Dependências ausentes: {', '.join(missing_deps)}")
        print("Algumas funcionalidades podem não estar disponíveis.\n")
    
    # Exemplo 1: Erro de variável não definida
    print("1. Teste: NameError")
    error1 = "NameError: name 'x' is not defined"
    code1 = """def test_function():
    result = x + 5
    return result

print(test_function())"""
    
    try:
        plan1 = auto_correct(error1, code1)
        print(f"Confiança: {plan1.overall_confidence:.2f}")
        print(f"Sugestões: {len(plan1.suggestions)}")
        print(f"Resumo: {plan1.summary[:100]}...\n")
    except Exception as e:
        print(f"Erro no teste 1: {e}\n")
    
    # Exemplo 2: Erro de sintaxe
    print("2. Teste: SyntaxError")
    error2 = "SyntaxError: invalid syntax"
    code2 = """def broken_function(
    print("Missing closing parenthesis")
    return True"""
    
    try:
        plan2 = auto_correct(error2, code2)
        print(f"Confiança: {plan2.overall_confidence:.2f}")
        print(f"Sugestões: {len(plan2.suggestions)}")
        print(f"Resumo: {plan2.summary[:100]}...\n")
    except Exception as e:
        print(f"Erro no teste 2: {e}\n")
    
    # Exemplo 3: Entrada inválida
    print("3. Teste: Entrada inválida")
    try:
        plan3 = auto_correct(None, None)
        print(f"Tratamento de entrada inválida: {plan3.summary}\n")
    except Exception as e:
        print(f"Erro no teste 3: {e}\n")
    
    # Exemplo 4: Código vazio
    print("4. Teste: Código vazio")
    try:
        plan4 = auto_correct("Sem erro específico", "")
        print(f"Tratamento de código vazio: {plan4.summary}\n")
    except Exception as e:
        print(f"Erro no teste 4: {e}\n")
    
    print("=== Demonstração concluída ===")


if __name__ == "__main__":
    main()
# ============================================================================
# CORREÇÕES APLICADAS - Versão corrigida das funções problemáticas
# ============================================================================

def _perform_correction_with_timeout(error_info: str, original_code: str, 
                                   context: Dict[str, Any], 
                                   validation_result: Optional[OverallValidationResult],
                                   timeout_seconds: int, start_time: float) -> CorrectionPlan:
    """Executa correção com controle de timeout."""
    import time
    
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
    import re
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
            syntax_suggestions = _fix_syntax_errors_improved(error_info, original_code)
            suggestions.extend(syntax_suggestions)
        
        elif error_type == CorrectionType.LOGIC_FIX:
            logic_suggestions = _fix_logic_errors_improved(error_info, original_code)
            suggestions.extend(logic_suggestions)
    
    # Se não há erros específicos, fazer análise geral
    if not suggestions and not error_info:
        general_suggestions = _generate_general_improvements_fixed(original_code)
        suggestions.extend(general_suggestions)
    
    return suggestions

def _fix_syntax_errors_improved(error_info: str, code: str) -> List[CorrectionSuggestion]:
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
                confidence=0.9,
                explanation="Parêntese de fechamento adicionado para corrigir erro de sintaxe"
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
                    # Pular a linha original na próxima iteração
                    lines[i + 1] = ''  # Marcar como processada
        
        corrected = '\n'.join([line for line in corrected_lines if line != ''])
        if corrected != code:
            suggestions.append(CorrectionSuggestion(
                correction_type=CorrectionType.SYNTAX_FIX,
                description="Corrigir indentação",
                original_code=code,
                corrected_code=corrected,
                confidence=0.8,
                explanation="Indentação corrigida para bloco após dois pontos"
            ))
    
    return suggestions

def _fix_logic_errors_improved(error_info: str, code: str) -> List[CorrectionSuggestion]:
    """Corrige erros de lógica específicos."""
    suggestions = []
    
    # Correção 1: Variável não definida
    if 'not defined' in error_info:
        import re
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
                    confidence=0.9,
                    explanation=f"Módulo {var_name} importado para resolver NameError"
                ))
            else:
                corrected = f"{var_name} = None  # TODO: Definir valor apropriado\n{code}"
                suggestions.append(CorrectionSuggestion(
                    correction_type=CorrectionType.LOGIC_FIX,
                    description=f"Definir variável {var_name}",
                    original_code=code,
                    corrected_code=corrected,
                    confidence=0.6,
                    explanation=f"Variável {var_name} definida com valor None para resolver NameError"
                ))
    
    return suggestions

def _generate_general_improvements_fixed(code: str) -> List[CorrectionSuggestion]:
    """Gera melhorias gerais para código sem erros específicos."""
    suggestions = []
    
    # Verificar se função não tem return
    if 'def ' in code and 'return' not in code:
        lines = code.split('\n')
        corrected_lines = lines.copy()
        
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
                confidence=0.7,
                explanation="Statement return adicionado à função para melhor prática"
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
        import ast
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

def _create_timeout_correction_plan(original_code: str) -> CorrectionPlan:
    """Cria plano de correção para casos de timeout."""
    return CorrectionPlan(
        original_code=original_code,
        corrected_code=original_code,
        suggestions=[],
        overall_confidence=0.0,
        summary="Timeout atingido durante processamento - correção não completada."
    )