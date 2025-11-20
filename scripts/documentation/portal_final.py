#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent_tools.documentation.web_portal import DocumentationWebPortal
from agent_tools.documentation.models import DocumentationInventory

def main():
    try:
        print("Carregando inventario...")
        inventory = DocumentationInventory.load_from_file("docs_inventory.json")
        print(f"Documentos carregados: {inventory.total_files}")
        
        print("Iniciando portal...")
        portal = DocumentationWebPortal(base_path="docs", inventory=inventory)
    except FileNotFoundError:
        print("Inventario nao encontrado, criando portal sem inventario...")
        portal = DocumentationWebPortal(base_path="docs")
    
    print("Portal disponivel em: http://localhost:8003")
    print("Pressione Ctrl+C para parar")
    
    try:
        portal.start_server(host="127.0.0.1", port=8003)
    except KeyboardInterrupt:
        print("\nPortal encerrado")

if __name__ == "__main__":
    main()