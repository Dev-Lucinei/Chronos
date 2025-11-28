#!/usr/bin/env python3
"""
Script para testes manuais com Gemini CLI.

Este script fornece comandos específicos para testar a integração
manualmente com o Gemini CLI real.
"""

import os
import sys
import json
import subprocess
import requests
from pathlib import Path
from typing import Dict, Any, Optional


def check_gemini_cli_installed() -> bool:
    """Verifica se o Gemini CLI está instalado."""
    try:
        result = subprocess.run(["gemini", "--version"], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✅ Gemini CLI encontrado: {result.stdout.strip()}")
            return True
        else:
            print("❌ Gemini CLI não está funcionando corretamente")
            return False
    except FileNotFoundError:
        print("❌ Gemini CLI não está instalado")
        print("   Instale com: npm install -g @google/generative-ai-cli")
        return False
    except subprocess.TimeoutExpired:
        print("❌ Gemini CLI não respondeu (timeout)")
        return False
    except Exception as e:
        print(f"❌ Erro ao verificar Gemini CLI: {e}")
        return False


def check_mcp_server_running(host: str = "localhost", port: int = 8000) -> bool:
    """Verifica se o servidor MCP está rodando."""
    try:
        response = requests.get(f"http://{host}:{port}/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ Servidor MCP está rodando")
            print(f"   Ferramentas descobertas: {health_data.get('tools_discovered', 0)}")
            return True
        else:
            print(f"❌ Servidor MCP retornou status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Servidor MCP não está acessível: {e}")
        print(f"   Inicie o servidor com: python start_mcp_server.py")
        return False


def list_available_tools(host: str = "localhost", port: int = 8000) -> Optional[list]:
    """Lista as ferramentas disponíveis no servidor MCP."""
    try:
        response = requests.get(f"http://{host}:{port}/", timeout=5)
        if response.status_code == 200:
            tools = response.json()
            print(f"✅ Ferramentas disponíveis ({len(tools)}):")
            for i, tool in enumerate(tools[:10], 1):  # Mostra apenas as primeiras 10
                print(
                    f"   {i}. {tool['name']} - {tool.get('description', 'Sem descrição')[:60]}..."
                )
            if len(tools) > 10:
                print(f"   ... e mais {len(tools) - 10} ferramentas")
            return tools
        else:
            print(f"❌ Erro ao listar ferramentas: status {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Erro ao listar ferramentas: {e}")
        return None


def test_gemini_cli_mcp_list() -> bool:
    """Testa o comando 'gemini mcp list' para listar servidores MCP."""
    print("🔍 Testando 'gemini mcp list'...")
    try:
        result = subprocess.run(
            ["gemini", "mcp", "list"], capture_output=True, text=True, timeout=30
        )

        if result.returncode == 0:
            output = result.stdout.strip()
            if "agent-tools-mcp" in output:
                print("✅ Servidor agent-tools-mcp encontrado na lista")
                print(f"   Output: {output}")
                return True
            else:
                print("❌ Servidor agent-tools-mcp não encontrado na lista")
                print(f"   Output: {output}")
                return False
        else:
            print(f"❌ Comando falhou com código {result.returncode}")
            print(f"   Stderr: {result.stderr}")
            return False

    except subprocess.TimeoutExpired:
        print("❌ Comando 'gemini mcp list' demorou muito para responder")
        return False
    except Exception as e:
        print(f"❌ Erro ao executar 'gemini mcp list': {e}")
        return False


def test_gemini_cli_tool_execution(tool_name: str = "planning_tool") -> bool:
    """Testa a execução de uma ferramenta via Gemini CLI."""
    print(f"🔧 Testando execução da ferramenta '{tool_name}' via Gemini CLI...")

    # Comando de teste simples
    test_prompt = f"Use a ferramenta {tool_name} para analisar um projeto de teste"

    try:
        # Executa comando gemini com prompt que deve usar a ferramenta MCP
        result = subprocess.run(
            [
                "gemini",
                "chat",
                "--prompt",
                test_prompt,
                "--max-tokens",
                "100",  # Limita resposta para teste rápido
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )

        if result.returncode == 0:
            output = result.stdout.strip()
            # Verifica se a resposta indica uso da ferramenta MCP
            if any(keyword in output.lower() for keyword in ["ferramenta", "mcp", "agent-tools"]):
                print("✅ Ferramenta executada via Gemini CLI")
                print(f"   Resposta (primeiras 200 chars): {output[:200]}...")
                return True
            else:
                print("⚠️  Gemini CLI respondeu, mas pode não ter usado a ferramenta MCP")
                print(f"   Resposta: {output[:200]}...")
                return False
        else:
            print(f"❌ Comando falhou com código {result.returncode}")
            print(f"   Stderr: {result.stderr}")
            return False

    except subprocess.TimeoutExpired:
        print("❌ Comando demorou muito para responder (timeout 60s)")
        return False
    except Exception as e:
        print(f"❌ Erro ao executar comando: {e}")
        return False


def generate_test_commands() -> None:
    """Gera comandos de teste que o usuário pode executar manualmente."""
    print("\n📋 COMANDOS PARA TESTE MANUAL")
    print("=" * 50)

    print("\n1. Verificar servidores MCP configurados:")
    print("   gemini mcp list")

    print("\n2. Testar ferramenta de planejamento:")
    print(
        '   gemini chat --prompt "Use a ferramenta planning_tool para criar um plano para um sistema de blog"'
    )

    print("\n3. Testar ferramenta de qualidade:")
    print(
        '   gemini chat --prompt "Use a ferramenta quality_tool para analisar o arquivo README.md"'
    )

    print("\n4. Testar ferramenta de arquitetura:")
    print(
        '   gemini chat --prompt "Use a ferramenta architecture_tool para projetar a arquitetura de uma API REST"'
    )

    print("\n5. Listar todas as ferramentas disponíveis:")
    print('   gemini chat --prompt "Quais ferramentas MCP estão disponíveis?"')

    print("\n6. Testar meta-ferramenta conductor:")
    print(
        '   gemini chat --prompt "Use a ferramenta conductor para executar um ciclo de desenvolvimento completo"'
    )

    print("\n💡 DICAS:")
    print("   - Certifique-se de que o servidor MCP está rodando (python start_mcp_server.py)")
    print("   - Use --verbose para ver mais detalhes da execução")
    print("   - Use --max-tokens para limitar o tamanho da resposta em testes")


def main():
    """Função principal para testes manuais."""
    print("🧪 Teste Manual de Integração Gemini CLI + MCP")
    print("=" * 50)

    # Verificações básicas
    print("\n1. Verificações básicas:")
    gemini_ok = check_gemini_cli_installed()
    server_ok = check_mcp_server_running()

    if not gemini_ok or not server_ok:
        print("\n❌ Pré-requisitos não atendidos. Corrija os problemas acima.")
        return False

    # Lista ferramentas disponíveis
    print("\n2. Ferramentas disponíveis:")
    tools = list_available_tools()

    if not tools:
        print("❌ Nenhuma ferramenta disponível")
        return False

    # Testa comandos básicos do Gemini CLI
    print("\n3. Testes básicos do Gemini CLI:")
    mcp_list_ok = test_gemini_cli_mcp_list()

    # Testa execução de ferramenta (se disponível)
    tool_execution_ok = False
    if tools and len(tools) > 0:
        # Procura por uma ferramenta conhecida para testar
        test_tools = ["planning_tool", "quality_tool", "architecture_tool"]
        available_tool_names = [t["name"] for t in tools]

        for tool_name in test_tools:
            if tool_name in available_tool_names:
                tool_execution_ok = test_gemini_cli_tool_execution(tool_name)
                break

        if not tool_execution_ok:
            print(
                f"⚠️  Nenhuma ferramenta de teste encontrada. Disponíveis: {', '.join(available_tool_names[:5])}"
            )

    # Gera comandos para teste manual
    generate_test_commands()

    # Resumo
    print("\n" + "=" * 50)
    print("📊 RESUMO DOS TESTES AUTOMÁTICOS")
    print("=" * 50)

    tests = [
        ("Gemini CLI instalado", gemini_ok),
        ("Servidor MCP rodando", server_ok),
        ("Ferramentas disponíveis", bool(tools)),
        ("Comando 'gemini mcp list'", mcp_list_ok),
        ("Execução de ferramenta", tool_execution_ok),
    ]

    passed = sum(1 for _, success in tests if success)
    total = len(tests)

    for test_name, success in tests:
        status = "✅" if success else "❌"
        print(f"{status} {test_name}")

    print(f"\nTestes aprovados: {passed}/{total}")

    if passed == total:
        print("\n🎉 INTEGRAÇÃO FUNCIONANDO!")
        print("✅ Você pode usar o Gemini CLI com as ferramentas MCP")
    else:
        print("\n⚠️  ALGUNS PROBLEMAS ENCONTRADOS")
        print("❌ Verifique os problemas acima")

    return passed == total


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Teste interrompido pelo usuário")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")
        sys.exit(1)
