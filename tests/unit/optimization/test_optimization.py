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
        from agent_tools.optimization_models import OptimizationConfig, DataContext, VolumeCategory
        print("✓ optimization_models importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar optimization_models: {e}")
        return False
    
    try:
        from agent_tools.optimization_config import load_optimization_config
        print("✓ optimization_config importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar optimization_config: {e}")
        return False
    
    try:
        from agent_tools.resource_monitor import ResourceMonitor
        print("✓ resource_monitor importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar resource_monitor: {e}")
        return False
    
    try:
        from agent_tools.cache_manager import CacheManager
        print("✓ cache_manager importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar cache_manager: {e}")
        return False
    
    try:
        from agent_tools.processing_strategies import ProcessingStrategy
        print("✓ processing_strategies importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar processing_strategies: {e}")
        return False
    
    try:
        from agent_tools.data_volume_manager import DataVolumeManager
        print("✓ data_volume_manager importado com sucesso")
    except Exception as e:
        print(f"✗ Erro ao importar data_volume_manager: {e}")
        return False
    
    return True

def test_basic_functionality():
    """Testa funcionalidade básica do sistema."""
    print("\nTestando funcionalidade básica...")
    
    try:
        from agent_tools.optimization_config import load_optimization_config
        from agent_tools.optimization_models import DataContext, VolumeCategory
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
        
        return True
        
    except Exception as e:
        print(f"✗ Erro no teste básico: {e}")
        import traceback
        traceback.print_exc()
        return False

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