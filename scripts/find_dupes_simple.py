#!/usr/bin/env python3
"""
Script Otimizado de Detecção de Duplicações
Analisa apenas arquivos Python em src/agent_tools/
"""

import hashlib
from pathlib import Path
from collections import defaultdict
import json


def hash_file(path):
    """Hash MD5 de arquivo."""
    try:
        with open(path, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()
    except:
        return None


# Analisar apenas src/agent_tools
root = Path("src/agent_tools")
hashes = defaultdict(list)

print(f"🔍 Analisando arquivos Python em {root}...")

for py_file in root.rglob("*.py"):
    if "__pycache__" in str(py_file):
        continue
    h = hash_file(py_file)
    if h:
        hashes[h].append(str(py_file))

# Filtrar duplicações
dups = {h: files for h, files in hashes.items() if len(files) > 1}

print(f"\n📊 Resultado:")
print(f"Total de arquivos analisados: {sum(len(files) for files in hashes.values())}")
print(f"Grupos de duplicação: {len(dups)}")
print(f"Arquivos duplicados: {sum(len(files) - 1 for files in dups.values())}")

if dups:
    print(f"\n🔥 Duplicações encontradas:\n")
    for i, (h, files) in enumerate(sorted(dups.items(), key=lambda x: len(x[1]), reverse=True), 1):
        print(f"{i}. {len(files)} arquivos idênticos:")
        for f in files:
            print(f"   • {f}")
        print()

# Salvar JSON
with open("duplicates_simple.json", "w") as f:
    json.dump({"groups": [{"files": files} for files in dups.values()]}, f, indent=2)

print(f"✅ Relatório salvo em duplicates_simple.json")
