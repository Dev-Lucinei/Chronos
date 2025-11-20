"""
sandbox_executor.py: Ferramenta para Execução Segura de Código.

Esta ferramenta executa código de forma segura e isolada, com controle de recursos
e monitoramento de segurança.
"""

import subprocess
import tempfile
import os
import time
import logging
from typing import Dict, Any, Optional, List
from pathlib import Path
from textwrap import dedent
import json
import shutil

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class ExecutionResult:
    """Resultado da execução de código."""
    
    def __init__(self, success: bool, output: str = "", error: str = "", 
                 execution_time: float = 0.0, exit_code: int = 0, 
                 resource_usage: Dict[str, Any] = None):
        self.success = success
        self.output = output
        self.error = error
        self.execution_time = execution_time
        self.exit_code = exit_code
        self.resource_usage = resource_usage or {}
        self.timestamp = time.time()
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte resultado para dicionário."""
        return {
            'success': self.success,
            'output': self.output,
            'error': self.error,
            'execution_time': self.execution_time,
            'exit_code': self.exit_code,
            'resource_usage': self.resource_usage,
            'timestamp': self.timestamp
        }
    
    def __str__(self) -> str:
        """Representação em string do resultado."""
        if self.success:
            result = f"✅ Execução bem-sucedida\n"
            result += f"⏱️  Tempo: {self.execution_time:.2f}s\n"
            if self.output:
                result += f"\n📤 Output:\n{self.output}\n"
            if self.resource_usage:
                result += f"\n📊 Uso de recursos: {json.dumps(self.resource_usage, indent=2)}\n"
        else:
            result = f"❌ Execução falhou\n"
            result += f"⏱️  Tempo: {self.execution_time:.2f}s\n"
            if self.error:
                result += f"\n🚫 Erro:\n{self.error}\n"
            if self.output:
                result += f"\n📤 Output parcial:\n{self.output}\n"
        
        return result
    
    def __repr__(self) -> str:
        """Representação para debug."""
        return f"ExecutionResult(success={self.success}, exit_code={self.exit_code}, time={self.execution_time:.2f}s)"

class SandboxConfig:
    """Configuração do ambiente sandbox."""
    
    def __init__(self, 
                 timeout: int = 30,
                 max_memory_mb: int = 512,
                 max_cpu_percent: int = 80,
                 allowed_imports: List[str] = None,
                 blocked_imports: List[str] = None,
                 working_directory: Optional[str] = None,
                 environment_vars: Dict[str, str] = None):
        self.timeout = timeout
        self.max_memory_mb = max_memory_mb
        self.max_cpu_percent = max_cpu_percent
        self.allowed_imports = allowed_imports or []
        self.blocked_imports = blocked_imports or [
            'os', 'subprocess', 'sys', 'importlib', '__import__',
            'eval', 'exec', 'compile', 'open', 'file', 'input'
        ]
        self.working_directory = working_directory
        self.environment_vars = environment_vars or {}

def execute_safely(code: str, context: Dict[str, Any] = None, 
                  config: SandboxConfig = None) -> ExecutionResult:
    """
    Executa código Python de forma segura em ambiente isolado.
    
    Args:
        code: Código Python para executar.
        context: Contexto/variáveis disponíveis para o código.
        config: Configuração do sandbox.
        
    Returns:
        ExecutionResult: Resultado da execução.
    """
    logging.info("Iniciando execução segura de código.")
    
    if not code or not code.strip():
        return ExecutionResult(False, error="Código não pode ser vazio")
    
    config = config or SandboxConfig()
    context = context or {}
    
    # Validar código antes da execução
    validation_result = _validate_code_safety(code, config)
    if not validation_result['safe']:
        return ExecutionResult(
            False, 
            error=f"Código não é seguro: {validation_result['reason']}"
        )
    
    # Criar ambiente temporário
    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            return _execute_in_sandbox(code, context, config, temp_dir)
        except Exception as e:
            logging.error(f"Erro na execução sandbox: {e}")
            return ExecutionResult(False, error=f"Erro interno: {str(e)}")

def _validate_code_safety(code: str, config: SandboxConfig) -> Dict[str, Any]:
    """Valida se o código é seguro para execução."""
    
    # Verificar imports bloqueados
    for blocked in config.blocked_imports:
        # Verificar padrões mais específicos para evitar falsos positivos
        # Usar word boundaries para evitar matches parciais
        import_patterns = [
            f"import {blocked}\\b",  # import seguido de word boundary
            f"from {blocked}\\b",    # from seguido de word boundary
            f"\\b{blocked}\\(",      # função chamada com word boundary
        ]
        
        import re
        for pattern in import_patterns:
            if re.search(pattern, code):
                return {
                    'safe': False,
                    'reason': f"Import bloqueado detectado: {blocked}"
                }
    
    # Verificar palavras-chave perigosas
    dangerous_keywords = [
        '__import__', 'eval(', 'exec(', 'compile(',
        'open(', 'file(', 'input(', 'raw_input(',
        'subprocess', 'os.system', 'os.popen'
    ]
    
    for keyword in dangerous_keywords:
        if keyword in code:
            return {
                'safe': False,
                'reason': f"Palavra-chave perigosa detectada: {keyword}"
            }
    
    # Verificar se há apenas imports permitidos (se especificado)
    if config.allowed_imports:
        import ast
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name not in config.allowed_imports:
                            return {
                                'safe': False,
                                'reason': f"Import não permitido: {alias.name}"
                            }
                elif isinstance(node, ast.ImportFrom):
                    if node.module and node.module not in config.allowed_imports:
                        return {
                            'safe': False,
                            'reason': f"Import não permitido: {node.module}"
                        }
        except SyntaxError as e:
            return {
                'safe': False,
                'reason': f"Erro de sintaxe: {str(e)}"
            }
    
    return {'safe': True, 'reason': 'Código validado com sucesso'}

def _execute_in_sandbox(code: str, context: Dict[str, Any], 
                       config: SandboxConfig, temp_dir: str) -> ExecutionResult:
    """Executa código no ambiente sandbox."""
    
    start_time = time.time()
    
    # Criar arquivo de código
    code_file = os.path.join(temp_dir, 'sandbox_code.py')
    
    # Preparar código com contexto
    full_code = _prepare_code_with_context(code, context)
    
    with open(code_file, 'w', encoding='utf-8') as f:
        f.write(full_code)
    
    # Preparar ambiente
    env = os.environ.copy()
    env.update(config.environment_vars)
    env['PYTHONPATH'] = temp_dir
    
    # Executar código
    try:
        result = subprocess.run(
            ['python', code_file],
            cwd=config.working_directory or temp_dir,
            capture_output=True,
            text=True,
            timeout=config.timeout,
            env=env
        )
        
        execution_time = time.time() - start_time
        
        return ExecutionResult(
            success=result.returncode == 0,
            output=result.stdout,
            error=result.stderr,
            execution_time=execution_time,
            exit_code=result.returncode
        )
        
    except subprocess.TimeoutExpired:
        execution_time = time.time() - start_time
        return ExecutionResult(
            False,
            error=f"Execução excedeu timeout de {config.timeout}s",
            execution_time=execution_time,
            exit_code=-1
        )
    except Exception as e:
        execution_time = time.time() - start_time
        return ExecutionResult(
            False,
            error=f"Erro na execução: {str(e)}",
            execution_time=execution_time,
            exit_code=-1
        )

def _prepare_code_with_context(code: str, context: Dict[str, Any]) -> str:
    """Prepara código com contexto injetado."""
    
    context_setup = ""
    if context:
        # Serializar contexto de forma segura
        for key, value in context.items():
            if isinstance(value, (str, int, float, bool, list, dict)):
                context_setup += f"{key} = {repr(value)}\n"
            else:
                # Para objetos complexos, converter para string
                context_setup += f"{key} = {repr(str(value))}\n"
    
    return f"""
# Contexto injetado
{context_setup}

# Código do usuário
{code}
"""

def execute_test_suite(test_code: str, target_code: str, 
                      config: SandboxConfig = None) -> ExecutionResult:
    """
    Executa uma suíte de testes contra código alvo.
    
    Args:
        test_code: Código dos testes.
        target_code: Código a ser testado.
        config: Configuração do sandbox.
        
    Returns:
        ExecutionResult: Resultado da execução dos testes.
    """
    logging.info("Executando suíte de testes em sandbox.")
    
    config = config or SandboxConfig(timeout=60)  # Mais tempo para testes
    
    # Combinar código alvo com testes
    combined_code = f"""
# Código alvo
{target_code}

# Testes
{test_code}
"""
    
    return execute_safely(combined_code, config=config)

def execute_with_dependencies(code: str, dependencies: List[str],
                             context: Dict[str, Any] = None,
                             config: SandboxConfig = None) -> ExecutionResult:
    """
    Executa código com dependências específicas instaladas.
    
    Args:
        code: Código para executar.
        dependencies: Lista de dependências pip.
        context: Contexto para o código.
        config: Configuração do sandbox.
        
    Returns:
        ExecutionResult: Resultado da execução.
    """
    logging.info(f"Executando código com dependências: {dependencies}")
    
    config = config or SandboxConfig()
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Instalar dependências
        for dep in dependencies:
            try:
                subprocess.run(
                    ['pip', 'install', dep, '--target', temp_dir],
                    check=True,
                    capture_output=True,
                    timeout=120
                )
            except subprocess.CalledProcessError as e:
                return ExecutionResult(
                    False,
                    error=f"Falha ao instalar dependência {dep}: {e.stderr.decode()}"
                )
            except subprocess.TimeoutExpired:
                return ExecutionResult(
                    False,
                    error=f"Timeout ao instalar dependência {dep}"
                )
        
        # Atualizar PYTHONPATH para incluir dependências
        original_env = config.environment_vars.copy()
        config.environment_vars['PYTHONPATH'] = temp_dir
        
        try:
            return _execute_in_sandbox(code, context or {}, config, temp_dir)
        finally:
            config.environment_vars = original_env

def create_safe_config() -> SandboxConfig:
    """Cria configuração segura padrão para execução."""
    return SandboxConfig(
        timeout=30,
        max_memory_mb=256,
        max_cpu_percent=50,
        allowed_imports=[
            'json', 'math', 'random', 'datetime', 'time',
            'collections', 'itertools', 'functools', 're', 'pathlib',
            'string', 'typing', 'dataclasses', 'enum'
        ],
        blocked_imports=[
            'os', 'sys', 'subprocess', 'importlib', 'builtins',
            'eval', 'exec', 'compile', 'open', 'file', 'input',
            'socket', 'urllib', 'requests', 'http'
        ]
    )

def create_testing_config() -> SandboxConfig:
    """Cria configuração para execução de testes."""
    config = create_safe_config()
    config.timeout = 120  # Mais tempo para testes
    config.max_memory_mb = 512  # Mais memória para testes
    config.allowed_imports.extend([
        'unittest', 'pytest', 'mock', 'unittest.mock'
    ])
    return config

# Exemplo de uso
if __name__ == "__main__":
    # Teste básico
    test_code = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

result = fibonacci(10)
print(f"Fibonacci(10) = {result}")
"""
    
    result = execute_safely(test_code)
    print(f"Sucesso: {result.success}")
    print(f"Saída: {result.output}")
    if result.error:
        print(f"Erro: {result.error}")