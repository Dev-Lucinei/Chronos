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
    # 1. Docs Remanescentes
    docs = [
        "AUTO_COMMIT_ORGANIZER_README.md",
        "COMMIT_AUTOMATION_SUMMARY.md",
        "EXEMPLO_MENSAGENS_MELHORADAS.md"
    ]
    for s in docs:
        move_file(s, "docs/tecnica")

    # 2. Scripts Remanescentes
    scripts = [
        "auto_commit_changes.py",
        "auto_commit_organizer.py"
    ]
    for s in scripts:
        move_file(s, "scripts/dev_tools")

    # 3. Testes Remanescentes
    tests = [
        "test_ai_fallback.py",
        "test_chat.py",
        "test_gemini_direct.py",
        "test_mcp_tools.py"
    ]
    for s in tests:
        move_file(s, "tests/integration")

if __name__ == "__main__":
    main()
