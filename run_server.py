#!/usr/bin/env python3
"""
Script de conveniência para iniciar o servidor backend (API).
Execute este script para habilitar a interface gráfica (Web UI).
"""
import sys
import os
import uvicorn

# Adicionar src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

if __name__ == "__main__":
    print("🚀 Iniciando servidor backend na porta 8000...")
    print("📂 Documentação da API disponível em: http://localhost:8000/docs")
    
    # Importar e executar o servidor
    # Equivalente a: uvicorn src.backend.main:app --reload --host 0.0.0.0 --port 8000
    uvicorn.run("src.backend.main:app", host="0.0.0.0", port=8000, reload=True)
