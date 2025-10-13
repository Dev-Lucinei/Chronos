#!/usr/bin/env python3
"""
Script de teste para o sistema de otimização.
"""

import sys
import os

# Adicionar o diretório atual ao Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Testa se todas as importações funcionam."""
    print("Testando importações do sistema de otimização...")
    
    try:
        from agent_tools.optimization.models import OptimizationConfig, DataContext, VolumeCategory
        print("✓ optimization.models importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar optimization.models: {e}")
        assert False, f"Falha ao importar optimization.models: {e}"
    
    try:
        from agent_tools.optimization.config import load_optimization_config
        print("✓ optimization.config importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar optimization.config: {e}")
        assert False, f"Falha ao importar optimization.config: {e}"
    
    try:
        from agent_tools.optimization.resource_monitor import ResourceMonitor
        print("✓ optimization.resource_monitor importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar optimization.resource_monitor: {e}")
        assert False, f"Falha ao importar optimization.resource_monitor: {e}"
    
    try:
        from agent_tools.optimization.cache_manager import CacheManager
        print("✓ optimization.cache_manager importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar optimization.cache_manager: {e}")
        assert False, f"Falha ao importar optimization.cache_manager: {e}"
    
    try:
        from agent_tools.optimization.processing_strategies import ProcessingStrategy
        print("✓ optimization.processing_strategies importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar optimization.processing_strategies: {e}")
        assert False, f"Falha ao importar optimization.processing_strategies: {e}"
    
    try:
        from agent_tools.optimization.data_volume_manager import DataVolumeManager
        print("✓ optimization.data_volume_manager importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar optimization.data_volume_manager: {e}")
        assert False, f"Falha ao importar optimization.data_volume_manager: {e}"
    
    assert True

def test_basic_functionality():
    """Testa funcionalidade básica do sistema."""
    print("\nTestando funcionalidade básica...")
    
    try:
        from agent_tools.optimization.config import load_optimization_config
        from agent_tools.optimization.models import DataContext, VolumeCategory
        from pathlib import Path
        
        # Carregar configuração
        config = load_optimization_config()
        print(f"✓ Configuração carregada: {config.small_volume_threshold} chars")
        
        # Criar contexto de dados de teste
        test_files = [Path("test.py")]
        data_context = DataContext(
            files=test_files,
            total_size=1000,
            file_types={'.py': 1},
            estimated_tokens=250
        )
        print(f"✓ DataContext criado: {len(data_context.files)} arquivos")
        
        # Testar geração de chave de cache
        cache_key = data_context.get_cache_key()
        print(f"✓ Chave de cache gerada: {cache_key[:8]}...")
        
        assert True
        
    except Exception as e:
        print(f"✗ Erro no teste básico: {e}")
        import traceback
        traceback.print_exc()
        assert False, f"Falha no teste básico: {e}"

def main():
    """Função principal de teste."""
    print("=== Teste do Sistema de Otimização ===\n")
    
    # Testar importações
    if not test_imports():
        print("\n❌ Falha nos testes de importação")
        return 1
    
    # Testar funcionalidade básica
    if not test_basic_functionality():
        print("\n❌ Falha nos testes de funcionalidade")
        return 1
    
    print("\n✅ Todos os testes passaram!")
    print("\nSistema de otimização está funcionando corretamente.")
    print("Para usar o sistema, execute o agente normalmente.")
    print("O sistema será ativado automaticamente para volumes > 50k caracteres.")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())