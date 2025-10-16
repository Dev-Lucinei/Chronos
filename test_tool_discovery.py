#!/usr/bin/env python3
"""
Script de teste para validar a descoberta automática de ferramentas do servidor MCP.

Este script testa se todas as ferramentas nos diretórios esperados são descobertas
corretamente pelo sistema de descoberta dinâmica.
"""

import requests
import json
import sys
from pathlib import Path
from typing import Dict, List, Set

def get_expected_tools() -> Dict[str, Set[str]]:
    """
    Obtém lista de ferramentas esperadas baseada nos arquivos Python nos diretórios.
    
    Returns:
        Dicionário com diretório -> conjunto de nomes de arquivos
    """
    expected_tools = {
        'tools': set(),
        'methodology': set()
    }
    
    # Escaneia diretório tools
    tools_dir = Path('src/agent_tools/tools')
    if tools_dir.exists():
        for py_file in tools_dir.glob('*.py'):
            if not py_file.name.startswith('__') and not py_file.name.startswith('test_'):
                expected_tools['tools'].add(py_file.stem)
    
    # Escaneia diretório methodology
    methodology_dir = Path('src/agent_tools/methodology')
    if methodology_dir.exists():
        for py_file in methodology_dir.glob('*.py'):
            if not py_file.name.startswith('__') and not py_file.name.startswith('test_'):
                expected_tools['methodology'].add(py_file.stem)
    
    return expected_tools

def get_discovered_tools(server_url: str = "http://localhost:8001") -> List[Dict]:
    """
    Obtém lista de ferramentas descobertas pelo servidor MCP.
    
    Args:
        server_url: URL do servidor MCP
        
    Returns:
        Lista de definições de ferramentas descobertas
    """
    try:
        response = requests.get(f"{server_url}/", timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao conectar com servidor MCP: {e}")
        return []

def get_server_health(server_url: str = "http://localhost:8001") -> Dict:
    """
    Obtém informações de saúde do servidor MCP.
    
    Args:
        server_url: URL do servidor MCP
        
    Returns:
        Dicionário com informações de saúde
    """
    try:
        response = requests.get(f"{server_url}/health", timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao obter saúde do servidor: {e}")
        return {}

def analyze_discovery_results():
    """
    Analisa os resultados da descoberta de ferramentas.
    """
    print("🔍 Testando Descoberta Automática de Ferramentas")
    print("=" * 60)
    
    # 1. Obtém ferramentas esperadas
    expected_tools = get_expected_tools()
    total_expected = sum(len(tools) for tools in expected_tools.values())
    
    print(f"\n📁 Ferramentas esperadas nos diretórios:")
    print(f"   tools/: {len(expected_tools['tools'])} arquivos")
    print(f"   methodology/: {len(expected_tools['methodology'])} arquivos")
    print(f"   Total esperado: {total_expected} arquivos")
    
    # Lista arquivos encontrados
    print(f"\n📋 Arquivos Python encontrados:")
    print("   tools/:")
    for tool in sorted(expected_tools['tools']):
        print(f"     - {tool}.py")
    
    print("   methodology/:")
    for tool in sorted(expected_tools['methodology']):
        print(f"     - {tool}.py")
    
    # 2. Obtém informações do servidor
    health_info = get_server_health()
    if not health_info:
        print("\n❌ Servidor MCP não está respondendo")
        return False
    
    print(f"\n🏥 Status do Servidor:")
    print(f"   Status: {health_info.get('status', 'N/A')}")
    print(f"   Versão: {health_info.get('server_version', 'N/A')}")
    print(f"   Ferramentas descobertas: {health_info.get('tools_discovered', 0)}")
    print(f"   Cache válido: {health_info.get('cache_valid', False)}")
    print(f"   Validação habilitada: {health_info.get('validation_enabled', False)}")
    
    # 3. Obtém ferramentas descobertas
    discovered_tools = get_discovered_tools()
    if not discovered_tools:
        print("\n❌ Nenhuma ferramenta foi descoberta")
        return False
    
    print(f"\n🔧 Ferramentas Descobertas: {len(discovered_tools)}")
    
    # 4. Analisa correspondência
    discovered_names = {tool['name'] for tool in discovered_tools}
    
    # Mapeia nomes de ferramentas descobertas para arquivos esperados
    tools_found_from_tools_dir = set()
    tools_found_from_methodology_dir = set()
    
    # Mapeamento mais específico baseado nos padrões conhecidos
    tool_mappings = {
        # tools/
        'architecture_tool': ['analyze_existing_architecture', 'propose_architecture'],
        'chat_tool': ['get_available_models', 'main', 'start_chat_session'],
        'context_tool': ['ensure_dir_exists', 'list_checkpoints', 'load_checkpoint', 'save_checkpoint'],
        'docs_tool': ['generate_api_documentation', 'generate_project_documentation'],
        'planning_tool': ['create_action_plan', 'create_technical_roadmap', 'estimate_project_complexity'],
        'quality_tool': ['analyze_code_quality'],
        'requirements_tool': ['create_requirements_spec'],
        'testing_tool': ['scaffold_test_file'],
        
        # methodology/
        'impact_analyzer': ['analyze_impact'],
        'self_correction_tool': ['auto_correct'],
        'sandbox_executor': ['create_safe_config', 'execute_safely'],
        'task_decomposition_tool': ['decompose_into_tasks'],
        'spec_tool': ['generate_spec'],
        'spec_generator': ['generate_spec'],
        'design_tool': ['propose_design'],
        'conductor': ['run_development_cycle'],
        'validation_tool': ['validate_implementation'],
        'impact_analysis_tool': ['analyze_impact_from_project', 'estimate_change_complexity']
    }
    
    for tool_name in discovered_names:
        # Verifica mapeamentos específicos
        for file_name, function_names in tool_mappings.items():
            if tool_name in function_names:
                if file_name in expected_tools['tools']:
                    tools_found_from_tools_dir.add(file_name)
                elif file_name in expected_tools['methodology']:
                    tools_found_from_methodology_dir.add(file_name)
    
    # 5. Relatório de resultados
    print(f"\n📊 Análise de Descoberta:")
    
    print(f"\n   Diretório tools/:")
    print(f"     Arquivos esperados: {len(expected_tools['tools'])}")
    print(f"     Ferramentas encontradas: {len(tools_found_from_tools_dir)}")
    
    missing_tools = expected_tools['tools'] - tools_found_from_tools_dir
    if missing_tools:
        print(f"     ❌ Não descobertas: {', '.join(sorted(missing_tools))}")
    else:
        print(f"     ✅ Todas as ferramentas foram descobertas")
    
    print(f"\n   Diretório methodology/:")
    print(f"     Arquivos esperados: {len(expected_tools['methodology'])}")
    print(f"     Ferramentas encontradas: {len(tools_found_from_methodology_dir)}")
    
    missing_methodology = expected_tools['methodology'] - tools_found_from_methodology_dir
    if missing_methodology:
        print(f"     ❌ Não descobertas: {', '.join(sorted(missing_methodology))}")
    else:
        print(f"     ✅ Todas as ferramentas foram descobertas")
    
    # 6. Lista algumas ferramentas descobertas como exemplo
    print(f"\n🔧 Exemplos de Ferramentas Descobertas:")
    for i, tool in enumerate(discovered_tools[:10]):
        print(f"   {i+1}. {tool['name']}")
        print(f"      Descrição: {tool['description'][:80]}...")
        if tool.get('parameters'):
            print(f"      Parâmetros: {len(tool['parameters'])}")
    
    if len(discovered_tools) > 10:
        print(f"   ... e mais {len(discovered_tools) - 10} ferramentas")
    
    # 7. Resultado final
    total_found = len(tools_found_from_tools_dir) + len(tools_found_from_methodology_dir)
    success_rate = (total_found / total_expected) * 100 if total_expected > 0 else 0
    
    print(f"\n🎯 Resultado Final:")
    print(f"   Taxa de descoberta: {success_rate:.1f}% ({total_found}/{total_expected})")
    
    if success_rate >= 80:
        print(f"   ✅ Descoberta automática funcionando corretamente!")
        return True
    else:
        print(f"   ❌ Descoberta automática precisa de ajustes")
        return False

def main():
    """Função principal do teste."""
    try:
        success = analyze_discovery_results()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Teste interrompido pelo usuário")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()