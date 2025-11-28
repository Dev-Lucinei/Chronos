"""
Demonstração do SyntaxCorrector

Este script demonstra o uso do SyntaxCorrector para corrigir problemas
de sintaxe e formatação em scripts Python.
"""

import tempfile
from pathlib import Path

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agent_tools.script_testing import SyntaxCorrector


def create_problematic_script() -> Path:
    """
    Cria um script Python com vários problemas de formatação.

    Returns:
        Path para o arquivo temporário criado
    """
    # Código com múltiplos problemas:
    # - Tabs em vez de espaços
    # - Indentação inconsistente
    # - Aspas duplas em vez de simples
    # - Falta de espaçamento ao redor de operadores
    # - Falta de espaço após vírgulas
    problematic_code = '''def calculate_total(items,tax_rate,discount):
\t"""Calcula o total com impostos e desconto."""
\ttotal=0
\tfor item in items:
\t  price=item["price"]
\t  quantity=item["quantity"]
\t  subtotal=price*quantity
\t  total=total+subtotal
\t
\tif total>100:
\t\tdiscount_amount=total*discount
\t\ttotal=total-discount_amount
\t
\ttax=total*tax_rate
\tfinal_total=total+tax
\t
\treturn final_total


def process_order(order_data,customer_name):
\t"""Processa um pedido."""
\titems=order_data["items"]
\ttax_rate=order_data["tax_rate"]
\tdiscount=order_data["discount"]
\t
\ttotal=calculate_total(items,tax_rate,discount)
\t
\tif total>0:
\t\tprint("Pedido de "+customer_name+" processado com sucesso!")
\t\tprint("Total: $"+str(total))
\t\treturn True
\telse:
\t\tprint("Erro ao processar pedido")
\t\treturn False
'''

    # Criar arquivo temporário
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as f:
        temp_path = Path(f.name)
        f.write(problematic_code)

    return temp_path


def main():
    """Função principal de demonstração."""
    print("=" * 70)
    print("Demonstração do SyntaxCorrector")
    print("=" * 70)

    # Criar script com problemas
    print("\n1. Criando script Python com problemas de formatação...")
    script_path = create_problematic_script()
    print(f"   Script criado: {script_path}")

    # Ler código original
    original_code = script_path.read_text(encoding="utf-8")
    print("\n2. Código original:")
    print("-" * 70)
    print(original_code[:500] + "..." if len(original_code) > 500 else original_code)
    print("-" * 70)

    # Criar corretor
    print("\n3. Inicializando SyntaxCorrector...")
    corrector = SyntaxCorrector()

    # Aplicar correções
    print("\n4. Aplicando correções...")
    result = corrector.correct_syntax(script_path, backup=True)

    # Exibir resultados
    print("\n5. Resultados da correção:")
    print("-" * 70)
    print(result)
    print("-" * 70)

    # Exibir código corrigido
    corrected_code = script_path.read_text(encoding="utf-8")
    print("\n6. Código corrigido:")
    print("-" * 70)
    print(corrected_code)
    print("-" * 70)

    # Exibir estatísticas
    print("\n7. Estatísticas:")
    print(f"   • Linhas com indentação corrigida: {result.indentation_fixed}")
    print(f"   • Strings com aspas padronizadas: {result.quotes_standardized}")
    print(f"   • Linhas longas quebradas: {result.lines_broken}")
    print(f"   • Linhas com espaçamento corrigido: {result.spacing_fixed}")
    print(f"   • Total de correções: {len(result.corrections)}")

    # Exibir detalhes das correções
    if result.corrections:
        print("\n8. Detalhes das correções aplicadas:")
        print("-" * 70)
        for i, correction in enumerate(result.corrections[:10], 1):  # Mostrar primeiras 10
            print(f"\n   Correção {i}:")
            print(f"   {correction}")

        if len(result.corrections) > 10:
            print(f"\n   ... e mais {len(result.corrections) - 10} correções")

    # Verificar backup
    backup_path = script_path.with_suffix(script_path.suffix + ".backup")
    if backup_path.exists():
        print("\n9. Backup criado:")
        print(f"   {backup_path}")
        print("   (O código original foi preservado)")

    # Validação final
    print("\n10. Validação:")
    if result.syntax_valid_after:
        print("   ✓ Sintaxe válida após correções")
    else:
        print("   ✗ Erro de sintaxe após correções")

    print("\n" + "=" * 70)
    print("Demonstração concluída!")
    print("=" * 70)

    # Cleanup
    print("\nLimpando arquivos temporários...")
    script_path.unlink()
    if backup_path.exists():
        backup_path.unlink()
    print("Concluído!")


if __name__ == "__main__":
    main()
