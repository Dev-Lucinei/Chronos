import shutil
import os
from pathlib import Path

def move_file(src, dst_dir, new_name=None):
    if not os.path.exists(src):
        print(f"⚠️  Origem não encontrada: {src}")
        return
    
    if not os.path.exists(dst_dir):
        os.makedirs(dst_dir, exist_ok=True)
        
    filename = new_name if new_name else os.path.basename(src)
    dst = os.path.join(dst_dir, filename)
    
    try:
        shutil.move(src, dst)
        print(f"✅ Movido: {src} -> {dst}")
    except Exception as e:
        print(f"❌ Erro ao mover {src}: {e}")

def main():
    # 1. Consolidar Semantic Analysis
    # O vencedor é run_semantic_analysis_optimized_v2.py
    winner = "scripts/run_semantic_analysis_optimized_v2.py"
    move_file(winner, "scripts/dev_tools", "semantic_analysis.py")
    
    # Arquivar os perdedores
    losers = [
        "scripts/run_semantic_analysis.py",
        "scripts/run_semantic_analysis_fixed.py",
        "scripts/run_semantic_analysis_optimized.py",
        "scripts/run_semantic_analysis_with_optimization.py",
        "scripts/run_structural_analysis.py"
    ]
    for l in losers:
        move_file(l, "scripts/archive")

    # 2. Arquivar scripts PS1 antigos
    ps1_scripts = [
        "scripts/cleanup_old_structure.ps1",
        "scripts/move_agent_tools_remaining.ps1",
        "scripts/move_remaining_files.ps1",
        "scripts/reorganize_all.ps1",
        "scripts/reorganize_simple.ps1"
    ]
    for s in ps1_scripts:
        move_file(s, "scripts/archive")

    # 3. Arquivar outros scripts de raiz que foram movidos para scripts/ mas são obsoletos
    # (Se houver algum que identificamos como obsoleto, mas por enquanto movi todos para pastas apropriadas)
    
    # 4. Remover diretórios vazios se houver
    # (Opcional, mas bom para limpeza)

if __name__ == "__main__":
    main()
