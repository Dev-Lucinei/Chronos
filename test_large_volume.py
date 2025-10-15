#!/usr/bin/env python3
"""
Teste com volume grande para verificar estratégias avançadas.
"""

import sys
import os

# Adicionar o diretório src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from agent_tools.core.view import ConsoleView
from agent_tools.optimization.data_volume_manager import DataVolumeManager

def test_large_volume():
    """Testa o sistema com volume grande."""
    print("=== Teste com Volume Grande ===\n")
    
    # Inicializar componentes
    view = ConsoleView()
    manager = DataVolumeManager(view)
    
    # Criar conteúdo grande (> 50k chars para acionar otimização)
    large_code = """
def fibonacci(n):
    '''Calcula o n-ésimo número de Fibonacci.'''
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

def factorial(n):
    '''Calcula o fatorial de n.'''
    if n <= 1:
        return 1
    return n * factorial(n-1)

class Calculator:
    '''Calculadora simples.'''
    
    def add(self, a, b):
        return a + b
    
    def subtract(self, a, b):
        return a - b
    
    def multiply(self, a, b):
        return a * b
    
    def divide(self, a, b):
        if b == 0:
            raise ValueError("Divisão por zero")
        return a / b

""" * 500  # Repetir 500 vezes para criar volume grande
    
    large_content = [
        ("calculator.py", large_code),
        ("utils.py", large_code[:len(large_code)//2]),
        ("tests.py", large_code[:len(large_code)//3])
    ]
    
    total_size = sum(len(content) for _, content in large_content)
    print(f"📊 Volume de teste: {total_size:,} chars ({len(large_content)} arquivos)")
    
    # Processar com otimização
    print(f"\n🚀 Processando com otimização automática...")
    result = manager.process_content(large_content)
    
    print(f"✅ Processamento concluído!")
    print(f"   - Tamanho original: {total_size:,} chars")
    print(f"   - Tamanho processado: {len(result):,} chars")
    print(f"   - Taxa de compressão: {len(result)/total_size:.1%}")
    
    # Mostrar estatísticas finais
    print(f"\n📈 Estatísticas finais:")
    stats = manager.get_optimization_stats()
    perf = stats['performance']
    print(f"   - Total de operações: {perf['total_operations']}")
    print(f"   - Tempo médio: {perf['average_processing_time']:.3f}s")
    print(f"   - Throughput: {perf['throughput_bytes_per_second']:.0f} bytes/s")
    
    if perf['strategy_usage']:
        print(f"   - Estratégias usadas:")
        for strategy, count in perf['strategy_usage'].items():
            print(f"     • {strategy}: {count}x")

if __name__ == "__main__":
    test_large_volume()