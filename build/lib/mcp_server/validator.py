"""
validator.py: Sistema de validação de metadados de ferramentas.

Este módulo implementa validação robusta de ferramentas descobertas,
verificando compatibilidade com protocolo MCP e estrutura de dados.
"""

import re
import logging
from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass
from enum import Enum

from .models import ToolDefinition, ToolParameter

logger = logging.getLogger(__name__)


class ValidationSeverity(Enum):
    """Níveis de severidade para problemas de validação."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class ValidationIssue:
    """Representa um problema encontrado durante a validação."""

    severity: ValidationSeverity
    code: str
    message: str
    field: Optional[str] = None
    suggestion: Optional[str] = None


@dataclass
class ValidationResult:
    """Resultado da validação de uma ferramenta."""

    tool_name: str
    is_valid: bool
    is_mcp_compatible: bool
    issues: List[ValidationIssue]
    score: float  # 0.0 a 1.0, onde 1.0 é perfeito


class ToolValidator:
    """Validador de metadados de ferramentas para compatibilidade MCP."""

    def __init__(self):
        """Inicializa o validador com regras de validação."""
        self._reserved_names = {
            "list",
            "help",
            "version",
            "status",
            "health",
            "ping",
            "admin",
            "config",
            "settings",
            "debug",
            "test",
        }

        self._valid_parameter_types = {"string", "integer", "number", "boolean", "array", "object"}

        self._name_pattern = re.compile(r"^[a-zA-Z][a-zA-Z0-9_]*$")
        self._description_min_length = 10
        self._description_max_length = 500

    def validate_tool(self, tool_def: ToolDefinition, tool_func: Any = None) -> ValidationResult:
        """
        Valida uma ferramenta completa.

        Args:
            tool_def: Definição da ferramenta
            tool_func: Função executável (opcional)

        Returns:
            Resultado da validação
        """
        issues = []

        # Validação básica de estrutura
        issues.extend(self._validate_basic_structure(tool_def))

        # Validação de nome
        issues.extend(self._validate_name(tool_def.name))

        # Validação de descrição
        issues.extend(self._validate_description(tool_def.description))

        # Validação de parâmetros
        issues.extend(self._validate_parameters(tool_def.parameters))

        # Validação de compatibilidade MCP
        mcp_issues = self._validate_mcp_compatibility(tool_def)
        issues.extend(mcp_issues)

        # Validação de função executável
        if tool_func:
            issues.extend(self._validate_executable_function(tool_def, tool_func))

        # Calcula score e determina validade
        score = self._calculate_score(issues)
        is_valid = not any(
            issue.severity in [ValidationSeverity.ERROR, ValidationSeverity.CRITICAL]
            for issue in issues
        )
        is_mcp_compatible = not any(
            issue.code.startswith("MCP_")
            and issue.severity in [ValidationSeverity.ERROR, ValidationSeverity.CRITICAL]
            for issue in mcp_issues
        )

        return ValidationResult(
            tool_name=tool_def.name,
            is_valid=is_valid,
            is_mcp_compatible=is_mcp_compatible,
            issues=issues,
            score=score,
        )

    def validate_tools_batch(
        self, tools: Dict[str, Tuple[ToolDefinition, Any]]
    ) -> Dict[str, ValidationResult]:
        """
        Valida um lote de ferramentas.

        Args:
            tools: Dicionário de ferramentas {nome: (definição, função)}

        Returns:
            Dicionário de resultados de validação
        """
        results = {}

        # Validação individual
        for tool_name, (tool_def, tool_func) in tools.items():
            try:
                result = self.validate_tool(tool_def, tool_func)
                results[tool_name] = result
            except Exception as e:
                logger.error(f"Erro ao validar ferramenta {tool_name}: {e}")
                results[tool_name] = ValidationResult(
                    tool_name=tool_name,
                    is_valid=False,
                    is_mcp_compatible=False,
                    issues=[
                        ValidationIssue(
                            severity=ValidationSeverity.CRITICAL,
                            code="VALIDATION_ERROR",
                            message=f"Erro durante validação: {e}",
                        )
                    ],
                    score=0.0,
                )

        # Validação de duplicatas
        duplicate_issues = self._validate_duplicates(tools)
        for tool_name, issues in duplicate_issues.items():
            if tool_name in results:
                results[tool_name].issues.extend(issues)
                # Recalcula score
                results[tool_name].score = self._calculate_score(results[tool_name].issues)

        return results

    def _validate_basic_structure(self, tool_def: ToolDefinition) -> List[ValidationIssue]:
        """Valida estrutura básica da definição."""
        issues = []

        if not tool_def.name:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.CRITICAL,
                    code="MISSING_NAME",
                    message="Nome da ferramenta é obrigatório",
                    field="name",
                )
            )

        if not tool_def.description:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.ERROR,
                    code="MISSING_DESCRIPTION",
                    message="Descrição da ferramenta é obrigatória",
                    field="description",
                    suggestion="Adicione uma descrição clara do que a ferramenta faz",
                )
            )

        if tool_def.parameters is None:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.WARNING,
                    code="MISSING_PARAMETERS",
                    message="Lista de parâmetros não definida",
                    field="parameters",
                    suggestion="Defina uma lista vazia se a ferramenta não tem parâmetros",
                )
            )

        return issues

    def _validate_name(self, name: str) -> List[ValidationIssue]:
        """Valida o nome da ferramenta."""
        issues = []

        if not name:
            return issues  # Já tratado em _validate_basic_structure

        # Verifica padrão de nomenclatura
        if not self._name_pattern.match(name):
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.ERROR,
                    code="INVALID_NAME_FORMAT",
                    message=f"Nome '{name}' não segue padrão válido (deve começar com letra, apenas letras, números e _)",
                    field="name",
                    suggestion="Use apenas letras, números e underscore, começando com letra",
                )
            )

        # Verifica nomes reservados
        if name.lower() in self._reserved_names:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.ERROR,
                    code="RESERVED_NAME",
                    message=f"Nome '{name}' é reservado pelo sistema",
                    field="name",
                    suggestion="Escolha um nome diferente que não seja reservado",
                )
            )

        # Verifica comprimento
        if len(name) < 2:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.ERROR,
                    code="NAME_TOO_SHORT",
                    message=f"Nome '{name}' é muito curto (mínimo 2 caracteres)",
                    field="name",
                )
            )
        elif len(name) > 50:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.WARNING,
                    code="NAME_TOO_LONG",
                    message=f"Nome '{name}' é muito longo (recomendado máximo 50 caracteres)",
                    field="name",
                    suggestion="Use um nome mais conciso",
                )
            )

        return issues

    def _validate_description(self, description: str) -> List[ValidationIssue]:
        """Valida a descrição da ferramenta."""
        issues = []

        if not description:
            return issues  # Já tratado em _validate_basic_structure

        # Verifica comprimento
        if len(description) < self._description_min_length:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.WARNING,
                    code="DESCRIPTION_TOO_SHORT",
                    message=f"Descrição muito curta ({len(description)} chars, mínimo recomendado {self._description_min_length})",
                    field="description",
                    suggestion="Adicione mais detalhes sobre o que a ferramenta faz",
                )
            )
        elif len(description) > self._description_max_length:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.WARNING,
                    code="DESCRIPTION_TOO_LONG",
                    message=f"Descrição muito longa ({len(description)} chars, máximo recomendado {self._description_max_length})",
                    field="description",
                    suggestion="Torne a descrição mais concisa",
                )
            )

        # Verifica qualidade da descrição
        if description.lower().strip() in ["ferramenta", "função", "método", "tool", "function"]:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.WARNING,
                    code="GENERIC_DESCRIPTION",
                    message="Descrição é muito genérica",
                    field="description",
                    suggestion="Descreva especificamente o que a ferramenta faz",
                )
            )

        # Verifica se termina com ponto
        if not description.strip().endswith("."):
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.INFO,
                    code="DESCRIPTION_NO_PERIOD",
                    message="Descrição não termina com ponto",
                    field="description",
                    suggestion="Adicione um ponto final para melhor formatação",
                )
            )

        return issues

    def _validate_parameters(self, parameters: List[ToolParameter]) -> List[ValidationIssue]:
        """Valida os parâmetros da ferramenta."""
        issues = []

        if not parameters:
            return issues

        param_names = set()

        for i, param in enumerate(parameters):
            # Valida estrutura do parâmetro
            if not param.name:
                issues.append(
                    ValidationIssue(
                        severity=ValidationSeverity.ERROR,
                        code="MISSING_PARAM_NAME",
                        message=f"Parâmetro {i} não tem nome",
                        field=f"parameters[{i}].name",
                    )
                )
                continue

            # Verifica duplicatas
            if param.name in param_names:
                issues.append(
                    ValidationIssue(
                        severity=ValidationSeverity.ERROR,
                        code="DUPLICATE_PARAM_NAME",
                        message=f"Parâmetro '{param.name}' está duplicado",
                        field=f"parameters[{i}].name",
                    )
                )
            param_names.add(param.name)

            # Valida nome do parâmetro
            if not self._name_pattern.match(param.name):
                issues.append(
                    ValidationIssue(
                        severity=ValidationSeverity.ERROR,
                        code="INVALID_PARAM_NAME",
                        message=f"Nome do parâmetro '{param.name}' não é válido",
                        field=f"parameters[{i}].name",
                        suggestion="Use apenas letras, números e underscore",
                    )
                )

            # Valida tipo do parâmetro
            if param.type not in self._valid_parameter_types:
                issues.append(
                    ValidationIssue(
                        severity=ValidationSeverity.ERROR,
                        code="INVALID_PARAM_TYPE",
                        message=f"Tipo '{param.type}' não é válido para parâmetro '{param.name}'",
                        field=f"parameters[{i}].type",
                        suggestion=f"Use um dos tipos válidos: {', '.join(self._valid_parameter_types)}",
                    )
                )

            # Valida descrição do parâmetro
            if not param.description:
                issues.append(
                    ValidationIssue(
                        severity=ValidationSeverity.WARNING,
                        code="MISSING_PARAM_DESCRIPTION",
                        message=f"Parâmetro '{param.name}' não tem descrição",
                        field=f"parameters[{i}].description",
                        suggestion="Adicione uma descrição clara do parâmetro",
                    )
                )
            elif len(param.description) < 5:
                issues.append(
                    ValidationIssue(
                        severity=ValidationSeverity.INFO,
                        code="SHORT_PARAM_DESCRIPTION",
                        message=f"Descrição do parâmetro '{param.name}' é muito curta",
                        field=f"parameters[{i}].description",
                        suggestion="Adicione mais detalhes sobre o parâmetro",
                    )
                )

        return issues

    def _validate_mcp_compatibility(self, tool_def: ToolDefinition) -> List[ValidationIssue]:
        """Valida compatibilidade com protocolo MCP."""
        issues = []

        # Verifica se o nome é compatível com MCP
        if not tool_def.name or not tool_def.name.replace("_", "").isalnum():
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.ERROR,
                    code="MCP_INVALID_NAME",
                    message=f"Nome '{tool_def.name}' não é compatível com MCP",
                    field="name",
                    suggestion="Use apenas letras, números e underscore",
                )
            )

        # Verifica se tem descrição (obrigatório no MCP)
        if not tool_def.description:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.ERROR,
                    code="MCP_MISSING_DESCRIPTION",
                    message="Descrição é obrigatória para compatibilidade MCP",
                    field="description",
                )
            )

        # Verifica parâmetros MCP
        if tool_def.parameters:
            for param in tool_def.parameters:
                if param.type not in self._valid_parameter_types:
                    issues.append(
                        ValidationIssue(
                            severity=ValidationSeverity.ERROR,
                            code="MCP_INVALID_PARAM_TYPE",
                            message=f"Tipo '{param.type}' do parâmetro '{param.name}' não é suportado pelo MCP",
                            field="parameters",
                            suggestion=f"Use um dos tipos MCP válidos: {', '.join(self._valid_parameter_types)}",
                        )
                    )

        # Verifica se a ferramenta pode ser serializada para JSON
        try:
            import json

            json.dumps(
                {
                    "name": tool_def.name,
                    "description": tool_def.description,
                    "parameters": [
                        {"name": p.name, "type": p.type, "description": p.description}
                        for p in (tool_def.parameters or [])
                    ],
                }
            )
        except (TypeError, ValueError) as e:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.ERROR,
                    code="MCP_NOT_SERIALIZABLE",
                    message=f"Ferramenta não pode ser serializada para JSON: {e}",
                    suggestion="Verifique se todos os campos contêm dados serializáveis",
                )
            )

        return issues

    def _validate_executable_function(
        self, tool_def: ToolDefinition, tool_func: Any
    ) -> List[ValidationIssue]:
        """Valida a função executável da ferramenta."""
        issues = []

        if not callable(tool_func):
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.ERROR,
                    code="NOT_CALLABLE",
                    message="Função da ferramenta não é executável",
                    suggestion="Verifique se a função foi carregada corretamente",
                )
            )
            return issues

        # Verifica se a função tem docstring
        if not getattr(tool_func, "__doc__", None):
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.WARNING,
                    code="MISSING_DOCSTRING",
                    message="Função não tem docstring",
                    suggestion="Adicione uma docstring para melhor documentação",
                )
            )

        # Verifica assinatura da função
        try:
            import inspect

            sig = inspect.signature(tool_func)

            # Compara parâmetros da assinatura com metadados
            if tool_def.parameters:
                sig_params = set(sig.parameters.keys())
                meta_params = set(p.name for p in tool_def.parameters)

                missing_in_sig = meta_params - sig_params
                missing_in_meta = sig_params - meta_params

                if missing_in_sig:
                    issues.append(
                        ValidationIssue(
                            severity=ValidationSeverity.WARNING,
                            code="PARAM_MISMATCH_SIGNATURE",
                            message=f"Parâmetros nos metadados não estão na assinatura: {', '.join(missing_in_sig)}",
                            suggestion="Sincronize os metadados com a assinatura da função",
                        )
                    )

                if missing_in_meta:
                    issues.append(
                        ValidationIssue(
                            severity=ValidationSeverity.INFO,
                            code="PARAM_MISMATCH_METADATA",
                            message=f"Parâmetros na assinatura não estão nos metadados: {', '.join(missing_in_meta)}",
                            suggestion="Adicione metadados para todos os parâmetros",
                        )
                    )

        except Exception as e:
            issues.append(
                ValidationIssue(
                    severity=ValidationSeverity.WARNING,
                    code="SIGNATURE_INSPECTION_ERROR",
                    message=f"Não foi possível inspecionar assinatura da função: {e}",
                )
            )

        return issues

    def _validate_duplicates(
        self, tools: Dict[str, Tuple[ToolDefinition, Any]]
    ) -> Dict[str, List[ValidationIssue]]:
        """Valida duplicatas entre ferramentas."""
        issues_by_tool = {}

        # Agrupa por nome (case-insensitive)
        name_groups = {}
        for tool_name, (tool_def, _) in tools.items():
            key = tool_def.name.lower()
            if key not in name_groups:
                name_groups[key] = []
            name_groups[key].append(tool_name)

        # Identifica duplicatas
        for name_key, tool_names in name_groups.items():
            if len(tool_names) > 1:
                for tool_name in tool_names:
                    if tool_name not in issues_by_tool:
                        issues_by_tool[tool_name] = []

                    issues_by_tool[tool_name].append(
                        ValidationIssue(
                            severity=ValidationSeverity.ERROR,
                            code="DUPLICATE_TOOL_NAME",
                            message=f"Nome da ferramenta '{name_key}' está duplicado em: {', '.join(tool_names)}",
                            field="name",
                            suggestion="Use nomes únicos para cada ferramenta",
                        )
                    )

        return issues_by_tool

    def _calculate_score(self, issues: List[ValidationIssue]) -> float:
        """Calcula score de qualidade baseado nos problemas encontrados."""
        if not issues:
            return 1.0

        # Pesos por severidade
        weights = {
            ValidationSeverity.INFO: 0.05,
            ValidationSeverity.WARNING: 0.15,
            ValidationSeverity.ERROR: 0.4,
            ValidationSeverity.CRITICAL: 0.8,
        }

        total_penalty = sum(weights.get(issue.severity, 0.5) for issue in issues)

        # Score entre 0.0 e 1.0
        score = max(
            0.0, 1.0 - (total_penalty / 5.0)
        )  # Normaliza para máximo de 5 pontos de penalidade

        return round(score, 3)

    def generate_validation_report(self, results: Dict[str, ValidationResult]) -> str:
        """
        Gera relatório de validação em formato texto.

        Args:
            results: Resultados de validação

        Returns:
            Relatório formatado
        """
        if not results:
            return "Nenhuma ferramenta para validar."

        total_tools = len(results)
        valid_tools = sum(1 for r in results.values() if r.is_valid)
        mcp_compatible = sum(1 for r in results.values() if r.is_mcp_compatible)
        avg_score = sum(r.score for r in results.values()) / total_tools

        report = []
        report.append("=" * 60)
        report.append("RELATÓRIO DE VALIDAÇÃO DE FERRAMENTAS")
        report.append("=" * 60)
        report.append(f"Total de ferramentas: {total_tools}")
        report.append(f"Ferramentas válidas: {valid_tools} ({valid_tools/total_tools*100:.1f}%)")
        report.append(
            f"Compatíveis com MCP: {mcp_compatible} ({mcp_compatible/total_tools*100:.1f}%)"
        )
        report.append(f"Score médio: {avg_score:.3f}")
        report.append("")

        # Agrupa por status
        valid = []
        invalid = []

        for tool_name, result in sorted(results.items()):
            if result.is_valid:
                valid.append((tool_name, result))
            else:
                invalid.append((tool_name, result))

        # Ferramentas válidas
        if valid:
            report.append("✅ FERRAMENTAS VÁLIDAS:")
            report.append("-" * 30)
            for tool_name, result in valid:
                mcp_status = "✅ MCP" if result.is_mcp_compatible else "⚠️ MCP"
                report.append(f"  {tool_name} (Score: {result.score:.3f}) {mcp_status}")

                if result.issues:
                    for issue in result.issues:
                        icon = {"info": "ℹ️", "warning": "⚠️", "error": "❌", "critical": "🚨"}
                        report.append(f"    {icon.get(issue.severity.value, '•')} {issue.message}")
            report.append("")

        # Ferramentas inválidas
        if invalid:
            report.append("❌ FERRAMENTAS INVÁLIDAS:")
            report.append("-" * 30)
            for tool_name, result in invalid:
                report.append(f"  {tool_name} (Score: {result.score:.3f})")

                for issue in result.issues:
                    icon = {"info": "ℹ️", "warning": "⚠️", "error": "❌", "critical": "🚨"}
                    report.append(f"    {icon.get(issue.severity.value, '•')} {issue.message}")
                    if issue.suggestion:
                        report.append(f"      💡 {issue.suggestion}")
            report.append("")

        report.append("=" * 60)

        return "\n".join(report)
