#!/usr/bin/env python3
"""
Test runner para a suíte de testes do servidor MCP.

Este script executa todos os testes do servidor MCP de forma organizada,
fornecendo relatórios detalhados e estatísticas de cobertura.
"""

import sys
import os
import subprocess
import time
from pathlib import Path
from typing import List, Dict, Any

# Adiciona src ao path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root / "src"))

def run_command(cmd: List[str], cwd: Path = None) -> tuple[int, str, str]:
    """
    Executa um comando e retorna código de saída, stdout e stderr.
    
    Args:
        cmd: Comando a ser executado
        cwd: Diretório de trabalho
        
    Returns:
        Tupla (código_saída, stdout, stderr)
    """
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd or project_root,
            capture_output=True,
            text=True,
            timeout=300  # 5 minutos timeout
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "Timeout: Comando excedeu 5 minutos"
    except Exception as e:
        return -1, "", f"Erro ao executar comando: {e}"

def check_dependencies() -> bool:
    """
    Verifica se todas as dependências necessárias estão instaladas.
    
    Returns:
        True se todas as dependências estão disponíveis
    """
    print("🔍 Verificando dependências...")
    
    required_packages = [
        "pytest",
        "pytest-cov",
        "pytest-xdist",
        "psutil",
        "fastapi"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Pacotes faltando: {', '.join(missing_packages)}")
        print("💡 Execute: pip install " + " ".join(missing_packages))
        return False
    
    print("✅ Todas as dependências estão disponíveis")
    return True

def run_unit_tests() -> Dict[str, Any]:
    """
    Executa testes unitários.
    
    Returns:
        Dicionário com resultados dos testes
    """
    print("\n🧪 Executando testes unitários...")
    print("=" * 50)
    
    cmd = [
        sys.executable, "-m", "pytest",
        "tests/mcp_server/test_tool_registry_unit.py",
        "tests/mcp_server/test_tool_executor_unit.py",
        "-v",
        "--tb=short",
        "--durations=10"
    ]
    
    start_time = time.time()
    returncode, stdout, stderr = run_command(cmd)
    execution_time = time.time() - start_time
    
    return {
        "name": "Testes Unitários",
        "returncode": returncode,
        "stdout": stdout,
        "stderr": stderr,
        "execution_time": execution_time,
        "success": returncode == 0
    }

def run_integration_tests() -> Dict[str, Any]:
    """
    Executa testes de integração.
    
    Returns:
        Dicionário com resultados dos testes
    """
    print("\n🔗 Executando testes de integração...")
    print("=" * 50)
    
    cmd = [
        sys.executable, "-m", "pytest",
        "tests/mcp_server/test_integration_end_to_end.py",
        "-v",
        "--tb=short",
        "--durations=10"
    ]
    
    start_time = time.time()
    returncode, stdout, stderr = run_command(cmd)
    execution_time = time.time() - start_time
    
    return {
        "name": "Testes de Integração",
        "returncode": returncode,
        "stdout": stdout,
        "stderr": stderr,
        "execution_time": execution_time,
        "success": returncode == 0
    }

def run_coverage_tests() -> Dict[str, Any]:
    """
    Executa testes com cobertura de código.
    
    Returns:
        Dicionário com resultados dos testes e cobertura
    """
    print("\n📊 Executando testes com cobertura...")
    print("=" * 50)
    
    cmd = [
        sys.executable, "-m", "pytest",
        "tests/mcp_server/",
        "--cov=src/mcp_server",
        "--cov-report=term-missing",
        "--cov-report=html:htmlcov",
        "--cov-fail-under=70",
        "-v"
    ]
    
    start_time = time.time()
    returncode, stdout, stderr = run_command(cmd)
    execution_time = time.time() - start_time
    
    return {
        "name": "Testes com Cobertura",
        "returncode": returncode,
        "stdout": stdout,
        "stderr": stderr,
        "execution_time": execution_time,
        "success": returncode == 0
    }

def run_performance_tests() -> Dict[str, Any]:
    """
    Executa testes de performance básicos.
    
    Returns:
        Dicionário com resultados dos testes
    """
    print("\n⚡ Executando testes de performance...")
    print("=" * 50)
    
    # Executa testes de integração com foco em performance
    cmd = [
        sys.executable, "-m", "pytest",
        "tests/mcp_server/test_integration_end_to_end.py::TestMCPServerEndToEnd::test_concurrent_execution_safety",
        "tests/mcp_server/test_integration_end_to_end.py::TestMCPServerEndToEnd::test_resource_monitoring_integration",
        "-v",
        "--tb=short"
    ]
    
    start_time = time.time()
    returncode, stdout, stderr = run_command(cmd)
    execution_time = time.time() - start_time
    
    return {
        "name": "Testes de Performance",
        "returncode": returncode,
        "stdout": stdout,
        "stderr": stderr,
        "execution_time": execution_time,
        "success": returncode == 0
    }

def generate_report(results: List[Dict[str, Any]]) -> None:
    """
    Gera relatório final dos testes.
    
    Args:
        results: Lista com resultados de todos os testes
    """
    print("\n" + "=" * 60)
    print("📋 RELATÓRIO FINAL DOS TESTES")
    print("=" * 60)
    
    total_time = sum(r["execution_time"] for r in results)
    successful_tests = sum(1 for r in results if r["success"])
    total_tests = len(results)
    
    print(f"⏱️  Tempo total de execução: {total_time:.2f}s")
    print(f"✅ Testes bem-sucedidos: {successful_tests}/{total_tests}")
    print(f"📊 Taxa de sucesso: {(successful_tests/total_tests)*100:.1f}%")
    
    print("\n📝 Detalhes por categoria:")
    for result in results:
        status = "✅ PASSOU" if result["success"] else "❌ FALHOU"
        print(f"  {result['name']}: {status} ({result['execution_time']:.2f}s)")
        
        if not result["success"]:
            print(f"    Código de saída: {result['returncode']}")
            if result["stderr"]:
                print(f"    Erro: {result['stderr'][:200]}...")
    
    # Recomendações
    print("\n💡 Recomendações:")
    if successful_tests == total_tests:
        print("  🎉 Todos os testes passaram! O servidor MCP está funcionando corretamente.")
        print("  📚 Considere executar testes adicionais em ambiente de produção.")
    else:
        print("  🔧 Alguns testes falharam. Verifique os logs acima para detalhes.")
        print("  🐛 Execute testes individuais para debugging: pytest -v <arquivo_teste>")
    
    # Informações sobre cobertura
    coverage_result = next((r for r in results if "Cobertura" in r["name"]), None)
    if coverage_result and coverage_result["success"]:
        print("  📊 Relatório de cobertura HTML gerado em: htmlcov/index.html")

def main():
    """Função principal do test runner."""
    print("🚀 Iniciando suíte de testes do servidor MCP")
    print("=" * 60)
    
    # Verifica dependências
    if not check_dependencies():
        sys.exit(1)
    
    # Lista de testes a executar
    test_functions = [
        run_unit_tests,
        run_integration_tests,
        run_coverage_tests,
        run_performance_tests
    ]
    
    results = []
    
    # Executa cada categoria de teste
    for test_func in test_functions:
        try:
            result = test_func()
            results.append(result)
            
            # Mostra resultado imediato
            status = "✅ PASSOU" if result["success"] else "❌ FALHOU"
            print(f"\n{status} - {result['name']} ({result['execution_time']:.2f}s)")
            
            if not result["success"]:
                print("⚠️  Continuando com próximos testes...")
                
        except Exception as e:
            print(f"❌ Erro inesperado em {test_func.__name__}: {e}")
            results.append({
                "name": test_func.__name__,
                "returncode": -1,
                "stdout": "",
                "stderr": str(e),
                "execution_time": 0,
                "success": False
            })
    
    # Gera relatório final
    generate_report(results)
    
    # Código de saída
    all_passed = all(r["success"] for r in results)
    sys.exit(0 if all_passed else 1)

if __name__ == "__main__":
    main()