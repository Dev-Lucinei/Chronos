#!/usr/bin/env python3
"""
Script Consolidado de Análise Estrutural e Arquitetural
Executa scripts/run_comprehensive_analysis.py (subprocess) + ArchitectureAnalyzer
"""

import sys
import json
import time
import subprocess
import os
from pathlib import Path
from datetime import datetime

# Adicionar src ao path para importar módulos novos
current_dir = Path(__file__).parent
src_path = current_dir.parent / "src"
sys.path.insert(0, str(src_path))

try:
    from agent_tools.documentation.architecture_analysis import ArchitectureAnalyzer
except ImportError as e:
    print(f"Erro de importação da análise arquitetural: {e}")
    sys.exit(1)

def run_full_analysis():
    print("🚀 Iniciando Análise Completa (Estrutural + Arquitetural)")
    print("=" * 80)
    
    start_time = time.time()
    
    # 1. Executar Análise Abrangente (Legacy Script via Subprocess)
    print("\n📦 MÓDULO 1: Análise Abrangente (Manutenibilidade, Refatoração, Roadmap)")
    print("   Executando scripts/run_comprehensive_analysis.py...")
    
    try:
        # Executar como processo separado para garantir isolamento de ambiente
        # Forçar encoding UTF-8 para evitar erros com emojis no Windows
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        
        # Adicionar src ao PYTHONPATH para garantir que o script legado encontre os módulos
        src_absolute_path = str(Path("src").resolve())
        current_pythonpath = env.get("PYTHONPATH", "")
        env["PYTHONPATH"] = f"{src_absolute_path}{os.pathsep}{current_pythonpath}"
        
        result = subprocess.run(
            [sys.executable, "scripts/run_comprehensive_analysis.py"],
            capture_output=True,
            text=True,
            check=False, # Não falhar imediatamente, verificar output
            env=env,
            encoding='utf-8' # Forçar leitura do output como utf-8
        )
        
        print(result.stdout)
        if result.returncode != 0:
            print(f"⚠️  Erro ao executar análise abrangente: {result.stderr}")
        
    except Exception as e:
        print(f"❌ Falha crítica ao invocar subprocesso: {e}")

    # Carregar resultados do JSON gerado pelo script legado
    comprehensive_results = {}
    try:
        with open("comprehensive_analysis_results.json", "r", encoding="utf-8") as f:
            comprehensive_results = json.load(f)
        print("✅ Resultados da análise abrangente carregados.")
    except FileNotFoundError:
        print("⚠️  Arquivo comprehensive_analysis_results.json não encontrado. Usando dados vazios.")
        comprehensive_results = {
            "overall_metrics": {"project_health_score": 0, "total_issues_identified": 0},
            "executive_summary": {
                "key_findings": {
                    "consolidated_roi_percentage": 0,
                    "total_estimated_effort_hours": 0
                },
                "immediate_actions": []
            }
        }

    # 2. Executar Análise Arquitetural (Novo)
    print("\n🏛️  MÓDULO 2: Análise Arquitetural (MVP, SOLID, Layers)")
    arch_analyzer = ArchitectureAnalyzer(project_root="src/agent_tools")
    arch_report = arch_analyzer.analyze()
    
    # 3. Consolidar Resultados
    print("\n🔄 Consolidando Relatórios...")
    
    full_report = {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "execution_time": time.time() - start_time,
            "project": "Agent Tools Toolkit"
        },
        "comprehensive_analysis": comprehensive_results,
        "architecture_analysis": arch_report
    }
    
    # Salvar JSON
    output_json = "full_analysis_report.json"
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(full_report, f, indent=2, ensure_ascii=False)
    print(f"✅ Relatório JSON salvo em: {output_json}")
    
    # Gerar Markdown Consolidado
    _generate_markdown_report(full_report)
    
    return 0

def _generate_markdown_report(data: dict):
    output_md = "RELATORIO_REFATORACAO_ESTRUTURAL.md"
    
    comp = data['comprehensive_analysis']
    arch = data['architecture_analysis']
    
    # Extração segura de dados (lidando com possíveis estruturas diferentes ou vazias)
    metrics = comp.get('overall_metrics', {})
    summary = comp.get('executive_summary', {})
    findings = summary.get('key_findings', {})
    
    health_score = metrics.get('project_health_score', 0)
    roi = findings.get('consolidated_roi_percentage', 0)
    effort = findings.get('total_estimated_effort_hours', 0)
    
    with open(output_md, 'w', encoding='utf-8') as f:
        f.write("# 🏗️ Plano de Refatoração Estrutural e Arquitetural\n\n")
        
        f.write("## 1. Resumo Executivo do Débito Técnico\n")
        f.write(f"- **Score de Saúde Geral:** {health_score}/100\n")
        f.write(f"- **Score Arquitetural:** {arch['architecture_score']}/100\n")
        f.write(f"- **Total de Violações Arquiteturais:** {arch['total_violations']} ({arch['critical_violations']} críticas)\n")
        f.write(f"- **ROI Estimado de Refatoração:** {roi}%\n")
        f.write(f"- **Esforço Total Estimado:** {effort} horas\n\n")
        
        f.write("## 2. Lista de Hotspots (Pontos Críticos)\n")
        f.write("### Violações Arquiteturais Críticas\n")
        if arch.get('violations'):
            critical_violations = [v for v in arch['violations'] if v['severity'] == 'critical']
            if critical_violations:
                for v in critical_violations:
                    f.write(f"- 🔴 **{v['violation_type']}**: {v['description']}\n")
                    f.write(f"  - Arquivo: `{v['file_path']}:{v['line_number']}`\n")
            else:
                f.write("- Nenhuma violação crítica encontrada.\n")
        else:
            f.write("- Nenhuma violação encontrada.\n")
            
        f.write("\n### Arquivos com Baixa Manutenibilidade\n")
        f.write("*(Ver detalhes no JSON completo sob 'comprehensive_analysis.detailed_results.maintainability')*\n\n")
        
        f.write("## 3. Justificativa de ROI\n")
        f.write(f"**ROI Médio Estimado: {roi}%**\n")
        f.write("> O projeto apresenta um ROI significativo para refatoração, indicando que o esforço investido trará retornos rápidos em manutenibilidade e redução de bugs.\n\n")
        
        f.write("## 4. Ações de Refatoração Recomendadas\n")
        f.write("### Imediatas (Críticas)\n")
        
        immediate_actions = summary.get('immediate_actions', [])
        if isinstance(immediate_actions, list):
             for action in immediate_actions:
                 # Pode ser string ou dict dependendo da versão do script legado
                 if isinstance(action, str):
                     f.write(f"- [ ] {action}\n")
                 elif isinstance(action, dict):
                     f.write(f"- [ ] {action.get('action', 'Ação desconhecida')}\n")
        
        f.write("\n### Arquiteturais\n")
        if arch['critical_violations'] > 0:
            f.write("- [ ] Corrigir violações de dependência no Core (DIP)\n")
            f.write("- [ ] Remover importações de View dentro do Model (MVP)\n")
            f.write("- [ ] Garantir que Domínio não dependa de Infraestrutura\n")
        else:
            f.write("- Nenhuma ação arquitetural crítica necessária no momento.\n")
        
    print(f"✅ Relatório Markdown salvo em: {output_md}")

if __name__ == "__main__":
    run_full_analysis()
