"""
Script de teste manual para ScriptDiscovery
"""

from pathlib import Path
from src.agent_tools.script_testing.script_discovery import ScriptDiscovery


def main():
    print("=" * 60)
    print("Teste Manual - ScriptDiscovery")
    print("=" * 60)
    
    # Criar instância do descobridor
    discovery = ScriptDiscovery()
    
    # Descobrir scripts no diretório atual
    root_dir = Path.cwd()
    print(f"\nBuscando scripts Python em: {root_dir}")
    print(f"Diretórios excluídos: {', '.join(sorted(discovery.get_exclude_dirs()))}")
    print("\n" + "-" * 60)
    
    try:
        scripts = discovery.discover(root_dir)
        
        print(f"\n✓ Encontrados {len(scripts)} scripts Python:\n")
        
        for i, script in enumerate(scripts, 1):
            # Mostrar caminho relativo para melhor legibilidade
            try:
                rel_path = script.relative_to(root_dir)
            except ValueError:
                rel_path = script
            
            print(f"{i:3d}. {rel_path}")
        
        print("\n" + "=" * 60)
        print(f"Total: {len(scripts)} scripts descobertos")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Erro ao descobrir scripts: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
