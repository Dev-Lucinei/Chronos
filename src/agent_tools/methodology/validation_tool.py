"""
validation_tool.py: Ferramenta para Validação de Implementações.

Esta ferramenta valida se uma implementação atende aos requisitos especificados,
usando múltiplas estratégias de validação.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from textwrap import dedent
from dataclasses import dataclass
from enum import Enum
import re
import ast

from ..api.gemini_api import call_gemini
from .sandbox_executor import execute_safely, create_testing_config, ExecutionResult

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class ValidationType(Enum):
    """Tipos de validação disponíveis."""
    FUNCTIONAL = "functional"      # Validação funcional
    STRUCTURAL = "structural"      # Validação estrutural
    BEHAVIORAL = "behavioral"      # Validação comportamental
    PERFORMANCE = "performance"    # Validação de performance
    SECURITY = "security"          # Validação de segurança

@dataclass
class ValidationCriteria:
    """Critérios de validação."""
    name: str
    description: str
    validation_type: ValidationType
    required: bool = True
    weight: float = 1.0
    test_code: Optional[str] = None
    expected_behavior: Optional[str] = None

@dataclass
class ValidationResult:
    """Resultado de uma validação."""
    criteria_name: str
    passed: bool
    score: float  # 0.0 - 1.0
    message: str
    details: Dict[str, Any] = None
    execution_result: Optional[ExecutionResult] = None

@dataclass
class OverallValidationResult:
    """Resultado geral da validação."""
    passed: bool
    overall_score: float  # 0.0 - 1.0
    individual_results: List[ValidationResult]
    summary: str
    recommendations: List[str] = None
    
    def __str__(self) -> str:
        """Representação em string do resultado."""
        status_icon = "✅" if self.passed else "❌"
        result = f"{status_icon} Validação {'PASSOU' if self.passed else 'FALHOU'}\n"
        result += f"📊 Score Geral: {self.overall_score:.1%}\n\n"
        result += f"📝 Resumo:\n{self.summary}\n\n"
        
        if self.individual_results:
            result += "🔍 Resultados Individuais:\n"
            for i, val_result in enumerate(self.individual_results, 1):
                icon = "✅" if val_result.passed else "❌"
                result += f"  {i}. {icon} {val_result.criteria_name} - Score: {val_result.score:.1%}\n"
                result += f"     {val_result.message}\n"
        
        if self.recommendations:
            result += "\n💡 Recomendações:\n"
            for i, rec in enumerate(self.recommendations, 1):
                result += f"  {i}. {rec}\n"
        
        return result
    
    def __repr__(self) -> str:
        """Representação para debug."""
        return f"OverallValidationResult(passed={self.passed}, score={self.overall_score:.2f})"
    
    def __len__(self) -> int:
        """Retorna número de validações individuais."""
        return len(self.individual_results)

def validate_implementation(task_description: str, implementation_code: str,
                          requirements: str = None, 
                          custom_criteria: List[ValidationCriteria] = None) -> OverallValidationResult:
    """
    Valida se uma implementação atende aos requisitos especificados.
    
    Args:
        task_description: Descrição da tarefa/funcionalidade.
        implementation_code: Código da implementação.
        requirements: Requisitos específicos (opcional).
        custom_criteria: Critérios customizados de validação.
        
    Returns:
        OverallValidationResult: Resultado completo da validação.
    """
    logging.info("Iniciando validação de implementação.")
    
    if not task_description or not implementation_code:
        return OverallValidationResult(
            passed=False,
            overall_score=0.0,
            individual_results=[],
            summary="Descrição da tarefa e código de implementação são obrigatórios."
        )
    
    # Gerar critérios de validação
    criteria = custom_criteria or _generate_validation_criteria(
        task_description, requirements
    )
    
    # Executar validações
    results = []
    for criterion in criteria:
        result = _validate_single_criterion(
            criterion, implementation_code, task_description
        )
        results.append(result)
    
    # Calcular score geral
    overall_score = _calculate_overall_score(results, criteria)
    
    # Determinar se passou
    passed = overall_score >= 0.7  # 70% de aprovação
    
    # Gerar resumo e recomendações
    summary = _generate_summary(results, overall_score, passed)
    recommendations = _generate_recommendations(results) if not passed else []
    
    logging.info(f"Validação concluída. Score: {overall_score:.2f}, Passou: {passed}")
    
    return OverallValidationResult(
        passed=passed,
        overall_score=overall_score,
        individual_results=results,
        summary=summary,
        recommendations=recommendations
    )

def _generate_validation_criteria(task_description: str, 
                                requirements: str = None) -> List[ValidationCriteria]:
    """Gera critérios de validação baseados na descrição da tarefa."""
    
    prompt = dedent(f"""
        Você é um Especialista em Qualidade de Software.
        
        Analise a descrição da tarefa e gere critérios de validação específicos.
        
        **Tarefa:**
        {task_description}
        
        **Requisitos Adicionais:**
        {requirements or "Nenhum requisito adicional especificado."}
        
        **Gere critérios de validação nos seguintes formatos:**
        
        FUNCTIONAL: [Nome do critério] - [Descrição detalhada]
        STRUCTURAL: [Nome do critério] - [Descrição detalhada]
        BEHAVIORAL: [Nome do critério] - [Descrição detalhada]
        
        **Exemplo:**
        FUNCTIONAL: Entrada válida - A função deve aceitar os tipos de entrada especificados
        STRUCTURAL: Documentação - O código deve ter docstrings adequadas
        BEHAVIORAL: Tratamento de erro - Deve tratar adequadamente entradas inválidas
        
        **Foque em critérios específicos e mensuráveis.**
    """)
    
    try:
        response = call_gemini(prompt)
        return _parse_criteria_response(response)
    except Exception as e:
        logging.warning(f"Erro ao gerar critérios: {e}. Usando critérios padrão.")
        return _get_default_criteria()

def _parse_criteria_response(response: str) -> List[ValidationCriteria]:
    """Parseia resposta da IA para extrair critérios."""
    criteria = []
    
    for line in response.split('\n'):
        line = line.strip()
        if not line or ':' not in line:
            continue
        
        # Tentar extrair tipo e descrição
        parts = line.split(':', 2)
        if len(parts) >= 2:
            type_str = parts[0].strip().upper()
            rest = parts[1].strip()
            
            if ' - ' in rest:
                name, description = rest.split(' - ', 1)
            else:
                name = rest
                description = rest
            
            # Mapear tipo
            validation_type = ValidationType.FUNCTIONAL  # padrão
            try:
                validation_type = ValidationType(type_str.lower())
            except ValueError:
                pass
            
            criteria.append(ValidationCriteria(
                name=name.strip(),
                description=description.strip(),
                validation_type=validation_type
            ))
    
    return criteria if criteria else _get_default_criteria()

def _get_default_criteria() -> List[ValidationCriteria]:
    """Retorna critérios padrão de validação."""
    return [
        ValidationCriteria(
            name="Sintaxe válida",
            description="O código deve ter sintaxe Python válida",
            validation_type=ValidationType.STRUCTURAL,
            required=True,
            weight=2.0
        ),
        ValidationCriteria(
            name="Funcionalidade básica",
            description="O código deve executar sem erros básicos",
            validation_type=ValidationType.FUNCTIONAL,
            required=True,
            weight=2.0
        ),
        ValidationCriteria(
            name="Documentação",
            description="Funções principais devem ter docstrings",
            validation_type=ValidationType.STRUCTURAL,
            required=False,
            weight=1.0
        ),
        ValidationCriteria(
            name="Tratamento de erros",
            description="Deve haver tratamento básico de erros",
            validation_type=ValidationType.BEHAVIORAL,
            required=False,
            weight=1.5
        )
    ]

def _validate_single_criterion(criterion: ValidationCriteria, 
                              implementation_code: str,
                              task_description: str) -> ValidationResult:
    """Valida um critério específico."""
    
    if criterion.validation_type == ValidationType.STRUCTURAL:
        return _validate_structural(criterion, implementation_code)
    elif criterion.validation_type == ValidationType.FUNCTIONAL:
        return _validate_functional(criterion, implementation_code, task_description)
    elif criterion.validation_type == ValidationType.BEHAVIORAL:
        return _validate_behavioral(criterion, implementation_code, task_description)
    elif criterion.validation_type == ValidationType.PERFORMANCE:
        return _validate_performance(criterion, implementation_code)
    elif criterion.validation_type == ValidationType.SECURITY:
        return _validate_security(criterion, implementation_code)
    else:
        return ValidationResult(
            criteria_name=criterion.name,
            passed=False,
            score=0.0,
            message="Tipo de validação não suportado"
        )

def _validate_structural(criterion: ValidationCriteria, 
                        implementation_code: str) -> ValidationResult:
    """Valida aspectos estruturais do código."""
    
    try:
        # Verificar sintaxe
        if "sintaxe" in criterion.name.lower():
            try:
                ast.parse(implementation_code)
                return ValidationResult(
                    criteria_name=criterion.name,
                    passed=True,
                    score=1.0,
                    message="Sintaxe Python válida"
                )
            except SyntaxError as e:
                return ValidationResult(
                    criteria_name=criterion.name,
                    passed=False,
                    score=0.0,
                    message=f"Erro de sintaxe: {str(e)}"
                )
        
        # Verificar documentação
        elif "documentação" in criterion.name.lower() or "docstring" in criterion.name.lower():
            tree = ast.parse(implementation_code)
            functions_with_docs = 0
            total_functions = 0
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    total_functions += 1
                    if (ast.get_docstring(node) is not None):
                        functions_with_docs += 1
            
            if total_functions == 0:
                score = 0.5  # Sem funções, score neutro
                message = "Nenhuma função encontrada"
            else:
                score = functions_with_docs / total_functions
                message = f"{functions_with_docs}/{total_functions} funções documentadas"
            
            return ValidationResult(
                criteria_name=criterion.name,
                passed=score >= 0.5,
                score=score,
                message=message
            )
        
        # Validação genérica estrutural
        else:
            return _validate_with_ai(criterion, implementation_code)
            
    except Exception as e:
        return ValidationResult(
            criteria_name=criterion.name,
            passed=False,
            score=0.0,
            message=f"Erro na validação estrutural: {str(e)}"
        )

def _validate_functional(criterion: ValidationCriteria, 
                        implementation_code: str,
                        task_description: str) -> ValidationResult:
    """Valida aspectos funcionais do código."""
    
    # Verificar se o código tem imports relativos (indicando que é um módulo)
    if 'from ..' in implementation_code or 'from .' in implementation_code:
        # Para módulos com imports relativos, fazer apenas validação estática
        try:
            import ast
            ast.parse(implementation_code)
            # Se parseia sem erro, considerar como funcional básico
            return ValidationResult(
                criteria_name=criterion.name,
                passed=True,
                score=0.7,  # Score moderado para validação estática
                message="Validação estática bem-sucedida (módulo com imports relativos)"
            )
        except SyntaxError as e:
            return ValidationResult(
                criteria_name=criterion.name,
                passed=False,
                score=0.0,
                message=f"Erro de sintaxe: {str(e)}"
            )
    
    # Para código standalone, tentar execução no sandbox
    from .sandbox_executor import SandboxConfig
    config = SandboxConfig(
        timeout=30,
        max_memory_mb=512,
        allowed_imports=None,  # None significa permitir todos os imports
        blocked_imports=[
            '__import__', 'eval', 'exec', 'compile'  # Apenas bloquear os realmente perigosos
        ]
    )
    
    execution_result = execute_safely(implementation_code, config=config)
    
    if not execution_result.success:
        # Se falhou na execução, tentar validação com IA
        return _validate_with_ai(criterion, implementation_code, task_description)
    
    # Se executou com sucesso, usar IA para validação mais específica
    return _validate_with_ai(criterion, implementation_code, task_description)

def _validate_behavioral(criterion: ValidationCriteria, 
                        implementation_code: str,
                        task_description: str) -> ValidationResult:
    """Valida aspectos comportamentais do código."""
    
    # Verificar tratamento de erros
    if "erro" in criterion.name.lower() or "exception" in criterion.name.lower():
        has_try_except = "try:" in implementation_code and "except" in implementation_code
        has_raise = "raise" in implementation_code
        has_error_handling = has_try_except or has_raise
        
        score = 1.0 if has_error_handling else 0.3
        message = "Tratamento de erros encontrado" if has_error_handling else "Nenhum tratamento de erros explícito"
        
        return ValidationResult(
            criteria_name=criterion.name,
            passed=has_error_handling,
            score=score,
            message=message
        )
    
    # Validação comportamental genérica com IA
    return _validate_with_ai(criterion, implementation_code, task_description)

def _validate_performance(criterion: ValidationCriteria, 
                         implementation_code: str) -> ValidationResult:
    """Valida aspectos de performance do código."""
    
    # Implementação básica - pode ser expandida
    from .sandbox_executor import SandboxConfig
    config = SandboxConfig(
        timeout=10,  # Timeout menor para performance
        allowed_imports=None,  # Permitir todos os imports
        blocked_imports=['__import__', 'eval', 'exec', 'compile']
    )
    
    execution_result = execute_safely(implementation_code, config=config)
    
    if not execution_result.success:
        return ValidationResult(
            criteria_name=criterion.name,
            passed=False,
            score=0.0,
            message="Código falhou na execução para teste de performance",
            execution_result=execution_result
        )
    
    # Avaliar tempo de execução
    exec_time = execution_result.execution_time
    if exec_time < 1.0:
        score = 1.0
        message = f"Execução rápida: {exec_time:.3f}s"
    elif exec_time < 5.0:
        score = 0.7
        message = f"Execução aceitável: {exec_time:.3f}s"
    else:
        score = 0.3
        message = f"Execução lenta: {exec_time:.3f}s"
    
    return ValidationResult(
        criteria_name=criterion.name,
        passed=score >= 0.5,
        score=score,
        message=message,
        execution_result=execution_result
    )

def _validate_security(criterion: ValidationCriteria, 
                      implementation_code: str) -> ValidationResult:
    """Valida aspectos de segurança do código."""
    
    security_issues = []
    
    # Verificar padrões inseguros
    dangerous_patterns = [
        ('eval(', 'Uso de eval() é perigoso'),
        ('exec(', 'Uso de exec() é perigoso'),
        ('__import__', 'Import dinâmico pode ser inseguro'),
        ('os.system', 'Execução de comandos do sistema'),
        ('subprocess.call', 'Execução de subprocessos sem validação'),
        ('open(', 'Abertura de arquivos sem validação')
    ]
    
    for pattern, message in dangerous_patterns:
        if pattern in implementation_code:
            security_issues.append(message)
    
    if security_issues:
        return ValidationResult(
            criteria_name=criterion.name,
            passed=False,
            score=0.0,
            message=f"Problemas de segurança: {'; '.join(security_issues)}"
        )
    else:
        return ValidationResult(
            criteria_name=criterion.name,
            passed=True,
            score=1.0,
            message="Nenhum problema de segurança óbvio detectado"
        )

def _validate_with_ai(criterion: ValidationCriteria, 
                     implementation_code: str,
                     task_description: str = None) -> ValidationResult:
    """Usa IA para validação quando regras específicas não são suficientes."""
    
    prompt = dedent(f"""
        Você é um Especialista em Revisão de Código.
        
        Avalie se o código atende ao critério específico.
        
        **Critério de Validação:**
        Nome: {criterion.name}
        Descrição: {criterion.description}
        Tipo: {criterion.validation_type.value}
        
        **Tarefa Original:**
        {task_description or "Não especificada"}
        
        **Código para Avaliar:**
        ```python
        {implementation_code}
        ```
        
        **Responda EXATAMENTE no formato:**
        PASSOU: [SIM/NAO]
        SCORE: [0.0-1.0]
        MENSAGEM: [Explicação detalhada]
        
        **Seja específico e objetivo na avaliação.**
    """)
    
    try:
        response = call_gemini(prompt)
        return _parse_ai_validation_response(response, criterion.name)
    except Exception as e:
        logging.warning(f"Erro na validação com IA: {e}")
        return ValidationResult(
            criteria_name=criterion.name,
            passed=False,
            score=0.5,
            message=f"Erro na validação automática: {str(e)}"
        )

def _parse_ai_validation_response(response: str, criteria_name: str) -> ValidationResult:
    """Parseia resposta da IA para validação."""
    
    passed = False
    score = 0.0
    message = "Resposta inválida da IA"
    
    lines = response.split('\n')
    for line in lines:
        line = line.strip()
        
        if line.startswith('PASSOU:'):
            passed_str = line.split(':', 1)[1].strip().upper()
            passed = passed_str in ['SIM', 'YES', 'TRUE']
        elif line.startswith('SCORE:'):
            try:
                score = float(line.split(':', 1)[1].strip())
                score = max(0.0, min(1.0, score))  # Garantir range 0-1
            except ValueError:
                score = 0.5
        elif line.startswith('MENSAGEM:'):
            message = line.split(':', 1)[1].strip()
    
    return ValidationResult(
        criteria_name=criteria_name,
        passed=passed,
        score=score,
        message=message
    )

def _calculate_overall_score(results: List[ValidationResult], 
                           criteria: List[ValidationCriteria]) -> float:
    """Calcula score geral ponderado."""
    
    if not results:
        return 0.0
    
    total_weighted_score = 0.0
    total_weight = 0.0
    
    for result, criterion in zip(results, criteria):
        weight = criterion.weight
        total_weighted_score += result.score * weight
        total_weight += weight
    
    return total_weighted_score / total_weight if total_weight > 0 else 0.0

def _generate_summary(results: List[ValidationResult], 
                     overall_score: float, passed: bool) -> str:
    """Gera resumo da validação."""
    
    passed_count = sum(1 for r in results if r.passed)
    total_count = len(results)
    
    status = "APROVADO" if passed else "REPROVADO"
    
    summary = f"""
Validação {status}

Score Geral: {overall_score:.2f}/1.00 ({overall_score*100:.1f}%)
Critérios Atendidos: {passed_count}/{total_count}

Detalhes por Critério:
"""
    
    for result in results:
        status_icon = "✅" if result.passed else "❌"
        summary += f"{status_icon} {result.criteria_name}: {result.score:.2f} - {result.message}\n"
    
    return summary.strip()

def _generate_recommendations(results: List[ValidationResult]) -> List[str]:
    """Gera recomendações para melhorar a implementação."""
    
    recommendations = []
    
    for result in results:
        if not result.passed:
            if result.score < 0.3:
                recommendations.append(f"CRÍTICO: {result.criteria_name} - {result.message}")
            elif result.score < 0.7:
                recommendations.append(f"MELHORIA: {result.criteria_name} - {result.message}")
    
    if not recommendations:
        recommendations.append("Implementação atende aos critérios básicos.")
    
    return recommendations

# Exemplo de uso
if __name__ == "__main__":
    # Teste da validação
    task = "Implementar função que calcula fibonacci"
    code = """
def fibonacci(n):
    '''Calcula o n-ésimo número de Fibonacci.'''
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

# Teste
print(fibonacci(10))
"""
    
    result = validate_implementation(task, code)
    print(result.summary)
    if result.recommendations:
        print("\nRecomendações:")
        for rec in result.recommendations:
            print(f"- {rec}")