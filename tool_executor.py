import subprocess
import sys
import os

class ToolExecutor:
    """
    Responsável por executar scripts de ferramentas como subprocessos e capturar suas saídas.
    """
    def __init__(self, venv_python_path: str):
        self.venv_python_path = venv_python_path
        print(f"DEBUG: ToolExecutor inicializado com Python do venv: {self.venv_python_path}", file=sys.stderr)

    def execute_tool(self, tool_script_path: str, args: dict) -> tuple[str, str, int]:
        """
        Executa um script de ferramenta Python com os argumentos fornecidos.

        Args:
            tool_script_path: O caminho absoluto ou relativo para o script da ferramenta (ex: 'quality_tool.py').
            args: Um dicionário de argumentos a serem passados para o script. As chaves devem corresponder
                  aos nomes dos argumentos esperados pelo script (ex: 'file_path').

        Returns:
            Uma tupla contendo (stdout, stderr, exit_code).
        """
        command = [self.venv_python_path, tool_script_path]

        # Converte o dicionário de argumentos em uma lista de strings para o subprocesso
        for key, value in args.items():
            # Assume que argumentos são passados como --key value ou apenas value para posicionais
            # Para simplificar, vamos passar apenas argumentos posicionais por enquanto
            # Uma implementação mais robusta precisaria de um parser de argumentos mais inteligente
            if value is not None:
                command.append(str(value))

        print(f"DEBUG: Executando comando da ferramenta: {command}", file=sys.stderr)
        try:
            # Captura stdout e stderr
            result = subprocess.run(
                command,
                capture_output=True,
                text=True, # Decodifica stdout/stderr como texto
                encoding='utf-8',
                errors='replace', # Substitui caracteres problemáticos em vez de falhar
                check=False # Não levanta exceção para códigos de saída diferentes de zero
            )
            stdout = result.stdout.strip() if result.stdout else ""
            stderr = result.stderr.strip() if result.stderr else ""
            exit_code = result.returncode

            print(f"DEBUG: Ferramenta '{tool_script_path}' executada. Exit Code: {exit_code}", file=sys.stderr)
            if stdout: print(f"DEBUG: STDOUT da ferramenta: {stdout[:200]}...", file=sys.stderr) # Limita para logs
            if stderr: print(f"DEBUG: STDERR da ferramenta: {stderr[:200]}...", file=sys.stderr) # Limita para logs

            return stdout, stderr, exit_code
        except FileNotFoundError:
            return "", f"Erro: Interpretador Python não encontrado em {self.venv_python_path}", 1
        except Exception as e:
            return "", f"Erro ao executar a ferramenta {tool_script_path}: {e}", 1
