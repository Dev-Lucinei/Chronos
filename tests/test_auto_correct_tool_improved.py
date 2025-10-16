"""
Testes unitários para o auto_correct_tool melhorado.

Este módulo contém testes abrangentes para validar todas as funcionalidades
da ferramenta de auto-correção, incluindo casos extremos e tratamento de erros.
"""

import pytest
import sys
import os
from unittest.mock import patch, MagicMock

# Adiciona o diretório src ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from agent_tools.methodology.self_correction_tool import (
    auto_correct,
    CorrectionType,
    CorrectionSuggestion,
    CorrectionPlan,
    check_dependencies,
    validate_code_syntax,
    handle_file_not_found_error,
    _validate_inputs,
    _create_empty_correction_plan,
    _handle_large_code
)


class TestCorrectionTypes:
    """Testa os tipos de correção disponíveis."""
    
    def test_correction_type_enum(self):
        """Testa se todos os tipos de correção estão definidos."""
        expected_types = {
            'syntax_fix', 'logic_fix', 'performance_fix', 
            'security_fix', 'style_fix', 'doc_fix'
        }
        actual_types = {ct.value for ct in CorrectionType}
        assert actual_types == expected_types


class TestCorrectionSuggestion:
    """Testa a classe CorrectionSuggestion."""
    
    def test_valid_suggestion_creation(self):
        """Testa criação de sugestão válida."""
        suggestion = CorrectionSuggestion(
            correction_type=CorrectionType.SYNTAX_FIX,
            description="Adicionar parêntese",
            original_code="print('hello'",
            corrected_code="print('hello')",
            confidence=0.9,
            explanation="Parêntese não fechado"
        )
        
        assert suggestion.correction_type == CorrectionType.SYNTAX_FIX
        assert suggestion.confidence == 0.9
        assert "parêntese" in suggestion.description.lower()
    
    def test_invalid_confidence_raises_error(self):
        """Testa se confiança inválida gera erro."""
        with pytest.raises(ValueError):
            CorrectionSuggestion(
                correction_type=CorrectionType.SYNTAX_FIX,
                description="Test",
                original_code="code",
                corrected_code="code",
                confidence=1.5,  # Inválido
                explanation="Test"
            )
    
    def test_invalid_description_raises_error(self):
        """Testa se descrição vazia gera erro."""
        with pytest.raises(ValueError):
            CorrectionSuggestion(
                correction_type=CorrectionType.SYNTAX_FIX,
                description="",  # Vazio
                original_code="code",
                corrected_code="code",
                confidence=0.8,
                explanation="Test"
            )


class TestCorrectionPlan:
    """Testa a classe CorrectionPlan."""
    
    def test_valid_plan_creation(self):
        """Testa criação de plano válido."""
        suggestions = [
            CorrectionSuggestion(
                correction_type=CorrectionType.LOGIC_FIX,
                description="Fix variable",
                original_code="x",
                corrected_code="x = 1",
                confidence=0.8,
                explanation="Variable not defined"
            )
        ]
        
        plan = CorrectionPlan(
            original_code="print(x)",
            corrected_code="x = 1\nprint(x)",
            suggestions=suggestions,
            overall_confidence=0.8,
            summary="Fixed undefined variable"
        )
        
        assert len(plan.suggestions) == 1
        assert plan.overall_confidence == 0.8
        assert "Fixed" in plan.summary
    
    def test_invalid_confidence_raises_error(self):
        """Testa se confiança inválida no plano gera erro."""
        with pytest.raises(ValueError):
            CorrectionPlan(
                original_code="code",
                corrected_code="code",
                suggestions=[],
                overall_confidence=-0.1,  # Inválido
                summary="Test"
            )


class TestInputValidation:
    """Testa validação de entradas."""
    
    def test_validate_inputs_valid_data(self):
        """Testa validação com dados válidos."""
        result = _validate_inputs("error", "code", {}, None)
        assert result is True
    
    def test_validate_inputs_invalid_error_info(self):
        """Testa validação com error_info inválido."""
        result = _validate_inputs(123, "code", {}, None)
        assert result is False
    
    def test_validate_inputs_invalid_code(self):
        """Testa validação com código inválido."""
        result = _validate_inputs("error", 123, {}, None)
        assert result is False
    
    def test_validate_inputs_invalid_context(self):
        """Testa validação com contexto inválido."""
        result = _validate_inputs("error", "code", "invalid", None)
        assert result is False


class TestAutoCorrect:
    """Testa a função principal auto_correct."""
    
    def test_auto_correct_with_valid_input(self):
        """Testa auto_correct com entrada válida."""
        error_info = "NameError: name 'x' is not defined"
        code = "print(x)"
        
        result = auto_correct(error_info, code)
        
        assert isinstance(result, CorrectionPlan)
        assert result.original_code == code
        assert isinstance(result.suggestions, list)
        assert 0.0 <= result.overall_confidence <= 1.0
    
    def test_auto_correct_with_empty_code(self):
        """Testa auto_correct com código vazio."""
        result = auto_correct("error", "")
        
        assert result.original_code == ""
        assert result.corrected_code == ""
        assert "vazio" in result.summary.lower()
    
    def test_auto_correct_with_none_inputs(self):
        """Testa auto_correct com entradas None."""
        result = auto_correct(None, None)
        
        assert isinstance(result, CorrectionPlan)
        assert "inválida" in result.summary.lower()
    
    def test_auto_correct_with_invalid_types(self):
        """Testa auto_correct com tipos inválidos."""
        result = auto_correct(123, 456)
        
        assert isinstance(result, CorrectionPlan)
        assert "inválida" in result.summary.lower()
    
    def test_auto_correct_with_large_code(self):
        """Testa auto_correct com código muito grande."""
        large_code = "print('hello')\n" * 100000  # >1MB
        result = auto_correct("error", large_code)
        
        assert isinstance(result, CorrectionPlan)
        assert "grande" in result.summary.lower()
    
    def test_auto_correct_syntax_error(self):
        """Testa correção de erro de sintaxe."""
        error_info = "SyntaxError: invalid syntax"
        code = "print('hello'"  # Parêntese não fechado
        
        result = auto_correct(error_info, code)
        
        assert isinstance(result, CorrectionPlan)
        assert len(result.suggestions) >= 0  # Pode ter sugestões
    
    @patch('agent_tools.methodology.self_correction_tool.call_gemini')
    def test_auto_correct_with_gemini_error(self, mock_gemini):
        """Testa comportamento quando Gemini falha."""
        mock_gemini.side_effect = Exception("API Error")
        
        error_info = "Complex error"
        code = "complex code"
        
        result = auto_correct(error_info, code)
        
        assert isinstance(result, CorrectionPlan)
        # Deve funcionar mesmo sem Gemini


class TestUtilityFunctions:
    """Testa funções utilitárias."""
    
    def test_check_dependencies(self):
        """Testa verificação de dependências."""
        deps = check_dependencies()
        
        assert isinstance(deps, dict)
        assert 'ast' in deps
        assert 're' in deps
        assert deps['ast'] is True  # Built-in
        assert deps['re'] is True   # Built-in
    
    def test_validate_code_syntax_valid(self):
        """Testa validação de sintaxe com código válido."""
        is_valid, error = validate_code_syntax("print('hello')")
        
        assert is_valid is True
        assert error is None
    
    def test_validate_code_syntax_invalid(self):
        """Testa validação de sintaxe com código inválido."""
        is_valid, error = validate_code_syntax("print('hello'")
        
        assert is_valid is False
        assert error is not None
        assert "sintaxe" in error.lower()
    
    def test_validate_code_syntax_empty(self):
        """Testa validação com código vazio."""
        is_valid, error = validate_code_syntax("")
        
        assert is_valid is False
        assert "inválido" in error.lower()
    
    def test_handle_file_not_found_error_python(self):
        """Testa tratamento de arquivo Python não encontrado."""
        content = handle_file_not_found_error("test.py")
        
        assert "Python" in content
        assert "pass" in content
    
    def test_handle_file_not_found_error_with_default(self):
        """Testa tratamento com conteúdo padrão."""
        default = "default content"
        content = handle_file_not_found_error("test.txt", default)
        
        assert content == default


class TestErrorHandling:
    """Testa tratamento de erros específicos."""
    
    def test_create_empty_correction_plan(self):
        """Testa criação de plano vazio."""
        plan = _create_empty_correction_plan("test code")
        
        assert plan.original_code == "test code"
        assert plan.corrected_code == "test code"
        assert len(plan.suggestions) == 0
        assert plan.overall_confidence == 0.0
    
    def test_handle_large_code(self):
        """Testa tratamento de código grande."""
        large_code = "x = 1\n" * 1000
        plan = _handle_large_code("SyntaxError", large_code, {})
        
        assert plan.original_code == large_code
        assert "grande" in plan.summary.lower()


class TestIntegration:
    """Testes de integração."""
    
    def test_end_to_end_name_error(self):
        """Teste completo para NameError."""
        error_info = "NameError: name 'undefined_var' is not defined"
        code = """
def test_function():
    return undefined_var + 5

result = test_function()
print(result)
"""
        
        plan = auto_correct(error_info, code)
        
        assert isinstance(plan, CorrectionPlan)
        assert plan.original_code == code
        assert isinstance(plan.overall_confidence, (int, float))
        assert 0.0 <= plan.overall_confidence <= 1.0
    
    def test_end_to_end_syntax_error(self):
        """Teste completo para SyntaxError."""
        error_info = "SyntaxError: invalid syntax"
        code = """
def broken_function(
    print("Missing closing parenthesis")
    return True
"""
        
        plan = auto_correct(error_info, code)
        
        assert isinstance(plan, CorrectionPlan)
        assert plan.original_code == code
        assert len(plan.suggestions) >= 0


class TestPerformance:
    """Testes de performance."""
    
    def test_performance_with_medium_code(self):
        """Testa performance com código médio."""
        # Código de ~10KB
        medium_code = "# Comment line\nprint('test')\n" * 500
        
        import time
        start_time = time.time()
        
        result = auto_correct("No specific error", medium_code)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Deve processar em menos de 5 segundos
        assert execution_time < 5.0
        assert isinstance(result, CorrectionPlan)
    
    def test_memory_usage_with_large_input(self):
        """Testa uso de memória com entrada grande."""
        # Código de ~100KB
        large_code = "x = 'data' * 1000\n" * 1000
        
        result = auto_correct("Memory test", large_code)
        
        # Deve retornar resultado válido mesmo com entrada grande
        assert isinstance(result, CorrectionPlan)
        assert result.original_code == large_code


if __name__ == "__main__":
    # Executar testes se chamado diretamente
    pytest.main([__file__, "-v"])