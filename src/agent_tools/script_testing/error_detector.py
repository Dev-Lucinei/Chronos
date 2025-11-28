"""
ErrorDetector - Detecção de Erros de Runtime

Componente responsável pela detecção de erros de runtime através da execução
isolada de scripts Python em subprocess com timeout de segurança.
"""

import subprocess
import sys
import traceback
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Dict
from enum import Enum


class ErrorType(Enum):
    """Tipos de erros detectados durante execução."""

    TIMEOUT = "timeout"
    RUNTIME_ERROR = "runtime_error"
    IMPORT_ERROR = "import_error"
    SYNTAX_ERROR = "syntax_error"
    PERMISSION_ERROR = "permission_error"
    FILE_NOT_FOUND = "file_not_found"
    UNKNOWN = "unknown"


@dataclass
class RuntimeErrorInfo:
    """
    Representa um erro de runtime detectado durante execução.

    Attributes:
        error_type: Tipo do erro (ErrorType)
        exception_type: Nome da classe da exceção (ex: 'ValueError')
        error_message: Mensagem de erro
        traceback: Traceback completo do erro
        line_number: Número da linha onde o erro ocorreu (se disponível)
    """

    error_type: ErrorType
    exception_type: str
    error_message: str
    traceback: str
    line_number: Optional[int] = None

    def __str__(self) -> str:
        """Retorna representação legível do erro."""
        result = f"[{self.error_type.value}] {self.exception_type}: {self.error_message}"
        if self.line_number:
            result = f"Linha {self.line_number}: {result}"
        return result


@dataclass
class RuntimeErrorResult:
    """
    Resultado da execução e detecção de erros de um script Python.

    Attributes:
        path: Caminho do script executado
        success: True se a execução foi bem-sucedida
        exit_code: Código de saída do processo
        stdout: Saída padrão capturada
        stderr: Saída de erro capturada
        execution_time: Tempo de execução em segundos
        errors: Lista de erros detectados
        timed_out: True se a execução excedeu o timeout
    """

    path: Path
    success: bool
    exit_code: int
    stdout: str
    stderr: str
    execution_time: float
    errors: List[RuntimeErrorInfo] = field(default_factory=list)
    timed_out: bool = False

    def __str__(self) -> str:
        """Retorna representação legível do resultado."""
        status = "✓ Sucesso" if self.success else "✗ Falha"
        result = f"{self.path}: {status} (exit code: {self.exit_code}, tempo: {self.execution_time:.2f}s)"

        if self.timed_out:
            result += "\n  ⚠ TIMEOUT: Execução excedeu o limite de tempo"

        if self.errors:
            result += f"\n  {len(self.errors)} erro(s) detectado(s):"
            for error in self.errors:
                result += f"\n  - {error}"

        if self.stdout and not self.success:
            result += f"\n  Stdout: {self.stdout[:200]}..."

        if self.stderr and not self.success:
            result += f"\n  Stderr: {self.stderr[:200]}..."

        return result


class ErrorDetector:
    """
    Detector de erros de runtime através de execução isolada de scripts.

    Executa scripts Python em subprocess isolado, captura erros de runtime,
    e implementa timeout de segurança para prevenir execuções infinitas.
    """

    DEFAULT_TIMEOUT = 30  # segundos

    def __init__(self, timeout: int = DEFAULT_TIMEOUT):
        """
        Inicializa o ErrorDetector.

        Args:
            timeout: Timeout em segundos para execução de scripts (padrão: 30)
        """
        self.timeout = timeout

    def detect_runtime_errors(
        self, script_path: Path | str, timeout: Optional[int] = None
    ) -> RuntimeErrorResult:
        """
        Executa um script Python e detecta erros de runtime.

        Executa o script em um processo isolado, captura stdout, stderr,
        exit code, e detecta erros de runtime com timeout de segurança.

        Args:
            script_path: Caminho do script Python a executar
            timeout: Timeout customizado em segundos (usa padrão se None)

        Returns:
            RuntimeErrorResult com resultado da execução

        Raises:
            FileNotFoundError: Se o arquivo não existe
        """
        path = Path(script_path).resolve()

        # Verificar se o arquivo existe
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {path}")

        # Usar timeout customizado ou padrão
        exec_timeout = timeout if timeout is not None else self.timeout

        # Executar script em subprocess
        return self._execute_script(path, exec_timeout)

    def _execute_script(self, script_path: Path, timeout: int) -> RuntimeErrorResult:
        """
        Executa um script Python em subprocess isolado.

        Implementa execução usando subprocess.run(), captura stdout/stderr/exit_code,
        e isola o ambiente de execução.

        Args:
            script_path: Caminho do script a executar
            timeout: Timeout em segundos

        Returns:
            RuntimeErrorResult com resultado da execução
        """
        import time

        start_time = time.time()
        timed_out = False
        exit_code = 0
        stdout = ""
        stderr = ""
        errors = []

        try:
            # Executar script usando subprocess.run()
            result = subprocess.run(
                [sys.executable, str(script_path)],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=script_path.parent,  # Executar no diretório do script
                env=None,  # Herdar ambiente atual (isolamento básico)
                check=False,  # Não lançar exceção em exit code != 0
            )

            exit_code = result.returncode
            stdout = result.stdout
            stderr = result.stderr

            # Analisar stderr para detectar erros
            if exit_code != 0:
                errors = self._parse_stderr(stderr, script_path)

        except subprocess.TimeoutExpired as e:
            # Timeout excedido
            timed_out = True
            exit_code = -1
            stdout = e.stdout.decode("utf-8") if e.stdout else ""
            stderr = e.stderr.decode("utf-8") if e.stderr else ""

            # Criar erro de timeout
            errors.append(
                RuntimeErrorInfo(
                    error_type=ErrorType.TIMEOUT,
                    exception_type="TimeoutError",
                    error_message=f"Execução excedeu o timeout de {timeout} segundos",
                    traceback="",
                    line_number=None,
                )
            )

        except (OSError, PermissionError) as e:
            # Erro de sistema ou permissão durante execução
            exit_code = -1
            stderr = str(e)

            errors.append(
                RuntimeErrorInfo(
                    error_type=ErrorType.PERMISSION_ERROR
                    if isinstance(e, PermissionError)
                    else ErrorType.UNKNOWN,
                    exception_type=type(e).__name__,
                    error_message=str(e),
                    traceback=traceback.format_exc(),
                    line_number=None,
                )
            )

        execution_time = time.time() - start_time

        return RuntimeErrorResult(
            path=script_path,
            success=(exit_code == 0 and not timed_out),
            exit_code=exit_code,
            stdout=stdout,
            stderr=stderr,
            execution_time=execution_time,
            errors=errors,
            timed_out=timed_out,
        )

    def _parse_stderr(self, stderr: str, script_path: Path) -> List[RuntimeErrorInfo]:
        """
        Analisa stderr para extrair informações de erros.

        Captura tipo de exceção, mensagem e traceback do stderr,
        registra scripts com erro de runtime, e classifica tipos de erro.

        Args:
            stderr: Saída de erro capturada
            script_path: Caminho do script executado

        Returns:
            Lista de RuntimeErrorInfo detectados
        """
        errors = []

        if not stderr or not stderr.strip():
            return errors

        # Tentar extrair informações do traceback
        lines = stderr.strip().split("\n")

        # Procurar pela última linha que geralmente contém o tipo e mensagem do erro
        exception_line = None
        for line in reversed(lines):
            if ":" in line and not line.startswith(" "):
                exception_line = line
                break

        if exception_line:
            # Extrair tipo de exceção e mensagem
            parts = exception_line.split(":", 1)
            exception_type = parts[0].strip()
            error_message = parts[1].strip() if len(parts) > 1 else ""

            # Classificar tipo de erro
            error_type = self._classify_error_type(exception_type)

            # Tentar extrair número da linha
            line_number = self._extract_line_number(stderr, script_path)

            errors.append(
                RuntimeErrorInfo(
                    error_type=error_type,
                    exception_type=exception_type,
                    error_message=error_message,
                    traceback=stderr,
                    line_number=line_number,
                )
            )
        else:
            # Erro genérico se não conseguir parsear
            errors.append(
                RuntimeErrorInfo(
                    error_type=ErrorType.UNKNOWN,
                    exception_type="UnknownError",
                    error_message=stderr[:200],  # Primeiros 200 caracteres
                    traceback=stderr,
                    line_number=None,
                )
            )

        return errors

    def _classify_error_type(self, exception_type: str) -> ErrorType:
        """
        Classifica o tipo de erro baseado no nome da exceção.

        Args:
            exception_type: Nome da classe da exceção

        Returns:
            ErrorType correspondente
        """
        exception_type_lower = exception_type.lower()

        if "import" in exception_type_lower or "modulenotfound" in exception_type_lower:
            return ErrorType.IMPORT_ERROR
        elif "syntax" in exception_type_lower:
            return ErrorType.SYNTAX_ERROR
        elif "permission" in exception_type_lower:
            return ErrorType.PERMISSION_ERROR
        elif "filenotfound" in exception_type_lower or "ioerror" in exception_type_lower:
            return ErrorType.FILE_NOT_FOUND
        else:
            return ErrorType.RUNTIME_ERROR

    def _extract_line_number(self, traceback_text: str, script_path: Path) -> Optional[int]:
        """
        Extrai o número da linha do erro do traceback.

        Args:
            traceback_text: Texto do traceback
            script_path: Caminho do script executado

        Returns:
            Número da linha ou None se não encontrado
        """
        # Procurar por linhas no formato: File "path", line X
        script_name = script_path.name
        lines = traceback_text.split("\n")

        for line in lines:
            if "File" in line and script_name in line and "line" in line:
                # Extrair número da linha
                try:
                    # Formato: File "path", line 123
                    parts = line.split("line")
                    if len(parts) > 1:
                        line_num_str = parts[1].strip().split(",")[0].strip()
                        return int(line_num_str)
                except (ValueError, IndexError):
                    continue

        return None

    def detect_multiple(
        self, script_paths: List[Path | str], timeout: Optional[int] = None
    ) -> List[RuntimeErrorResult]:
        """
        Detecta erros de runtime em múltiplos scripts.

        Args:
            script_paths: Lista de caminhos de scripts a executar
            timeout: Timeout customizado em segundos (usa padrão se None)

        Returns:
            Lista de RuntimeErrorResult para cada script
        """
        results = []

        for script_path in script_paths:
            try:
                result = self.detect_runtime_errors(script_path, timeout)
                results.append(result)
            except FileNotFoundError as e:
                # Criar resultado de erro para arquivos não encontrados
                path = Path(script_path).resolve()
                error = RuntimeErrorInfo(
                    error_type=ErrorType.FILE_NOT_FOUND,
                    exception_type="FileNotFoundError",
                    error_message=str(e),
                    traceback="",
                    line_number=None,
                )
                results.append(
                    RuntimeErrorResult(
                        path=path,
                        success=False,
                        exit_code=-1,
                        stdout="",
                        stderr=str(e),
                        execution_time=0.0,
                        errors=[error],
                        timed_out=False,
                    )
                )

        return results

    def get_failed_scripts(self, results: List[RuntimeErrorResult]) -> List[Path]:
        """
        Filtra e retorna apenas os scripts que falharam na execução.

        Args:
            results: Lista de resultados de execução

        Returns:
            Lista de paths de scripts que falharam
        """
        return [result.path for result in results if not result.success]

    def get_successful_scripts(self, results: List[RuntimeErrorResult]) -> List[Path]:
        """
        Filtra e retorna apenas os scripts que executaram com sucesso.

        Args:
            results: Lista de resultados de execução

        Returns:
            Lista de paths de scripts bem-sucedidos
        """
        return [result.path for result in results if result.success]

    def get_timed_out_scripts(self, results: List[RuntimeErrorResult]) -> List[Path]:
        """
        Filtra e retorna apenas os scripts que excederam o timeout.

        Args:
            results: Lista de resultados de execução

        Returns:
            Lista de paths de scripts que excederam timeout
        """
        return [result.path for result in results if result.timed_out]

    def get_errors_by_type(
        self, results: List[RuntimeErrorResult]
    ) -> Dict[ErrorType, List[RuntimeErrorResult]]:
        """
        Agrupa resultados por tipo de erro.

        Args:
            results: Lista de resultados de execução

        Returns:
            Dicionário mapeando ErrorType para lista de resultados
        """
        errors_by_type: Dict[ErrorType, List[RuntimeErrorResult]] = {}

        for result in results:
            if not result.success:
                for error in result.errors:
                    if error.error_type not in errors_by_type:
                        errors_by_type[error.error_type] = []
                    errors_by_type[error.error_type].append(result)

        return errors_by_type
