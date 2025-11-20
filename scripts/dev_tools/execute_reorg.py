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
    root = Path(".")
    
    # 1. Scripts MCP
    mcp_scripts = [
        "mcp_config.py",
        "mcp_server.py",
        "mcp_server_fixed_issues.py",
        "configurar_mcp.py",
        "start_mcp_server.py"
    ]
    for s in mcp_scripts:
        move_file(s, "scripts/mcp")

    # 2. Scripts de Documentação
    doc_scripts = [
        "portal_final.py",
        "run_documentation_portal.py",
        "start_documentation_portal.py"
    ]
    for s in doc_scripts:
        move_file(s, "scripts/documentation")

    # 3. Scripts de GUI
    gui_scripts = [
        "start_gui.py"
    ]
    for s in gui_scripts:
        move_file(s, "scripts/gui")

    # 4. Scripts de Teste/Validação (Raiz -> Tests)
    test_scripts = [
        "test_api_endpoints.py",
        "test_discovery_manual.py",
        "test_mcp_vscode.py",
        "test_search_endpoint.py"
    ]
    for s in test_scripts:
        move_file(s, "tests/integration")
        
    validation_scripts = [
        "validate_error_detector.py",
        "validate_portability_detection.py",
        "validate_syntax_corrector.py"
    ]
    for s in validation_scripts:
        move_file(s, "tests/validation")

    # 5. Scripts de Desenvolvimento (Raiz -> scripts/dev_tools)
    dev_scripts = [
        "check_project.py",
        "debug_syntax_corrector.py",
        "fix_real_errors.py",
        "dummy_test.py"
    ]
    for s in dev_scripts:
        move_file(s, "scripts/dev_tools")

    # 6. Configs JSON (Raiz -> config/ide)
    configs = [
        "claude_desktop_config.json",
        "cline_mcp_config.json",
        "cline_mcp_settings.json",
        "continue_config.json"
    ]
    for s in configs:
        move_file(s, "config/ide")

if __name__ == "__main__":
    main()
