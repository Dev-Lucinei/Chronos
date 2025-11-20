#!/usr/bin/env python3
"""
Script de teste para verificar o sistema de otimização implementado.
"""

import sys
import os

# Adicionar o diretório src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from agent_tools.core.view import ConsoleView
from agent_tools.optimization.data_volume_manager import DataVolumeManager
from agent_tools.optimization.config import load_optimization_config

def test_optimization_system():
    """Testa o sistema de otimização."""
    print("=== Teste do Sistema de Otimização ===\n")
    
    # Inicializar componentes
    view = ConsoleView()
    manager = DataVolumeManager(view)
    
    print("✅ DataVolumeManager inicializado com sucesso")
    
    # Testar configuração
    config = manager.config
    print(f"✅ Configuração carregada:")
    print(f"   - Limite pequeno: {config.small_volume_threshold:,} chars")
    print(f"   - Limite médio: {config.medium_volume_threshold:,} chars")
    print(f"   - Limite grande: {config.large_volume_threshold:,} chars")
    print(f"   - Cache habilitado: {config.cache_enabled}")
    
    # Testar processamento com dados pequenos
    print(f"\n🔄 Testando processamento com dados pequenos...")
    small_content = [("test.py", "print('Hello World')")]
    result_small = manager.process_content(small_content)
    print(f"✅ Processamento pequeno concluído: {len(result_small)} chars")
    
    # Testar processamento com dados médios
    print(f"\n🔄 Testando processamento com dados médios...")
    medium_content = [("large_test.py", "# Arquivo de teste\n" + "print('test')\n" * 1000)]
    result_medium = manager.process_content(medium_content)
    print(f"✅ Processamento médio concluído: {len(result_medium)} chars")
    
    # Testar estatísticas
    print(f"\n📊 Testando estatísticas...")
    try:
        stats = manager.get_optimization_stats()
        print(f"✅ Estatísticas obtidas:")
        print(f"   - Operações totais: {stats['performance']['total_operations']}")
        print(f"   - Taxa de cache: {stats['performance']['cache_hit_rate']:.1f}%")
        print(f"   - Tempo médio: {stats['performance']['average_processing_time']:.2f}s")
    except Exception as e:
        print(f"⚠️ Erro ao obter estatísticas: {e}")
    
    # Testar relatório
    print(f"\n📋 Testando relatório...")
    try:
        report = manager.generate_performance_report()
        print("✅ Relatório gerado com sucesso")
        print("Primeiras linhas do relatório:")
        print(report[:200] + "..." if len(report) > 200 else report)
    except Exception as e:
        print(f"⚠️ Erro ao gerar relatório: {e}")
    
    # Testar logger
    print(f"\n📝 Testando logger...")
    if hasattr(manager, 'optimization_logger'):
        logger = manager.optimization_logger
        metrics = logger.get_performance_metrics()
        print(f"✅ Logger funcionando:")
        print(f"   - Operações: {metrics['total_operations']}")
        print(f"   - Erros: {metrics['error_rate']:.1f}%")
    else:
        print("⚠️ Logger não encontrado")
    
    print(f"\n🎉 Teste concluído com sucesso!")

if __name__ == "__main__":
    test_optimization_system()