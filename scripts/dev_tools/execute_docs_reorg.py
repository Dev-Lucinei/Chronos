import shutil
import os
from pathlib import Path

def move_file(src, dst_dir):
    if not os.path.exists(src):
        print(f"⚠️  Origem não encontrada: {src}")
        return
    
    if not os.path.exists(dst_dir):
        os.makedirs(dst_dir, exist_ok=True)
        
    filename = os.path.basename(src)
    dst = os.path.join(dst_dir, filename)
    
    try:
        shutil.move(src, dst)
        print(f"✅ Movido: {src} -> {dst}")
    except Exception as e:
        print(f"❌ Erro ao mover {src}: {e}")

def main():
    # 1. Docs Executivos
    exec_docs = [
        "IMPLEMENTATION_SUMMARY_TASK_5_3.md",
        "IMPLEMENTATION_SUMMARY_TASK_6.md",
        "IMPLEMENTATION_SUMMARY_TASK_8.md",
        "STATUS_FINAL_PROJETO.md",
        "TASK_7_COMPLETION_SUMMARY.md"
    ]
    for s in exec_docs:
        move_file(s, "docs/executivo")

    # 2. Docs Técnicos
    tech_docs = [
        "TECHNICAL_ROADMAP.md",
        "action_plan.yaml"
    ]
    for s in tech_docs:
        move_file(s, "docs/tecnica")

    # 3. Docs Usuário/MCP
    user_docs = [
        "GUIA_CONFIGURACAO_MCP.md"
    ]
    for s in user_docs:
        move_file(s, "docs/usuario/mcp")

if __name__ == "__main__":
    main()
