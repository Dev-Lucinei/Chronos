#!/usr/bin/env python3
"""Script para testar e corrigir todos os scripts do projeto K@-75."""

import sys
import os
from pathlib import Path

# Adicionar o diretório do projeto ao path
project_root = Path(__file__).parent
spec_path = project_root / ".kiro" / "specs" / "teste-correcao-scripts"
sys.path.insert(0, str(spec_path))

from validation_system import ProjectFixer


def main():
    """Executar teste e correção do projeto."""
    project_path = str(project_root)
    
    print("=" * 60)
    print("SISTEMA DE TESTE E CORREÇÃO - PROJETO K@-75")
    print("=" * 60)
    print(f"Projeto: {project_path}")
    print()
    
    try:
        # Criar corretor do projeto
        fixer = ProjectFixer(project_path)
        
        # Executar análise
        print("[ANALISE] Analisando projeto...")
        analysis = fixer.analyze_project()
        
        # Gerar relatório
        print("[RELATORIO] Gerando relatório...")
        report = fixer.generate_report()
        
        # Exibir resultados
        print_analysis_results(report)
        
        # Perguntar se deve aplicar correções
        if report['project_summary']['total_errors'] > 0:
            print("\n" + "=" * 60)
            response = input("Deseja aplicar correções automáticas? (s/N): ").lower()
            
            if response in ['s', 'sim', 'y', 'yes']:
                print("\n[CORRECAO] Aplicando correções...")
                fix_results = fixer.fix_project(auto_fix=True)
                print_fix_results(fix_results)
        
        # Salvar relatório
        report_file = project_root / "project_analysis_report.json"
        save_report(report, report_file)
        
        print(f"\n[RELATORIO] Relatório completo salvo em: {report_file}")
        print("\n[SUCESSO] Análise concluída!")
        
    except Exception as e:
        print(f"[ERRO] Erro durante a execução: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


def print_analysis_results(report):
    """Exibir resultados da análise."""
    summary = report['project_summary']
    error_details = report['error_details']
    
    print("\n[RESULTADOS] ANALISE DO PROJETO")
    print("-" * 40)
    print(f"Scripts analisados: {summary['total_scripts']}")
    print(f"Scripts com erros: {summary['scripts_with_errors']}")
    print(f"Total de erros: {summary['total_errors']}")
    print(f"Dependências faltantes: {summary['missing_dependencies']}")
    print(f"Score de qualidade: {summary['quality_score']:.1f}/100")
    
    if error_details['by_type']:
        print("\n[ERROS] POR TIPO:")
        for error_type, count in error_details['by_type'].items():
            print(f"  - {error_type}: {count}")
    
    if error_details['by_severity']:
        print("\n[SEVERIDADE] DISTRIBUICAO:")
        for severity, count in error_details['by_severity'].items():
            print(f"  - {severity}: {count}")
    
    if report['recommendations']:
        print("\n[RECOMENDACOES]:")
        for rec in report['recommendations']:
            print(f"  - {rec}")


def print_fix_results(fix_results):
    """Exibir resultados das correções."""
    print("\n[CORRECOES] RESULTADOS")
    print("-" * 40)
    print(f"Correções aplicadas: {fix_results['corrections_applied']}")
    print(f"Arquivos modificados: {fix_results['files_modified']}")
    
    if fix_results['modified_files']:
        print("\n[ARQUIVOS] MODIFICADOS:")
        for file_path in fix_results['modified_files']:
            rel_path = Path(file_path).relative_to(project_root)
            print(f"  - {rel_path}")


def save_report(report, report_file):
    """Salvar relatório em arquivo JSON."""
    import json
    
    try:
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, default=str, ensure_ascii=False)
    except Exception as e:
        print(f"[AVISO] Erro ao salvar relatório: {e}")


if __name__ == "__main__":
    sys.exit(main())