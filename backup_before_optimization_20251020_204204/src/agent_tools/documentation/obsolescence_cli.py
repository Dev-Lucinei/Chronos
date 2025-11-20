#!/usr/bin/env python3
"""
CLI para sistema de detecção de obsolescência funcional.

Este módulo fornece interface de linha de comando para executar análises
de obsolescência com scoring de confiança e geração de relatórios.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

try:
    from .obsolescence_detector import ObsolescenceDetector
except ImportError:
    # For direct execution
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent))
    from obsolescence_detector import ObsolescenceDetector


def main():
    """Função principal do CLI."""
    parser = argparse.ArgumentParser(
        description="Sistema de Detecção de Obsolescência Funcional",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  %(prog)s /caminho/projeto --report obsolescence_report.json
  %(prog)s . --confidence-threshold 0.8 --format json
  %(prog)s /projeto --dead-code-only --output dead_code.json
        """
    )
    
    parser.add_argument(
        'project_path',
        help='Caminho para o diretório raiz do projeto'
    )
    
    parser.add_argument(
        '--report', '-r',
        help='Caminho para salvar o relatório completo (JSON)'
    )
    
    parser.add_argument(
        '--confidence-threshold', '-c',
        type=float,
        default=0.5,
        help='Threshold mínimo de confiança para incluir no relatório (padrão: 0.5)'
    )
    
    parser.add_argument(
        '--obsolescence-threshold', '-t',
        type=float,
        default=0.3,
        help='Threshold mínimo de obsolescência para incluir no relatório (padrão: 0.3)'
    )
    
    parser.add_argument(
        '--format', '-f',
        choices=['json', 'summary', 'detailed'],
        default='summary',
        help='Formato de saída (padrão: summary)'
    )
    
    parser.add_argument(
        '--dead-code-only',
        action='store_true',
        help='Executar apenas detecção de código morto'
    )
    
    parser.add_argument(
        '--output', '-o',
        help='Arquivo de saída para resultados'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Saída verbosa'
    )
    
    args = parser.parse_args()
    
    # Validar caminho do projeto
    project_path = Path(args.project_path)
    if not project_path.exists():
        print(f"Erro: Caminho do projeto não existe: {project_path}", file=sys.stderr)
        sys.exit(1)
    
    if not project_path.is_dir():
        print(f"Erro: Caminho deve ser um diretório: {project_path}", file=sys.stderr)
        sys.exit(1)
    
    try:
        # Inicializar detector
        detector = ObsolescenceDetector(str(project_path))
        
        if args.dead_code_only:
            # Executar apenas detecção de código morto
            results = detector.detect_dead_code_comprehensive()
            
            if args.format == 'json':
                output_json(results, args.output)
            else:
                print_dead_code_summary(results, args.verbose)
        else:
            # Executar análise completa de obsolescência
            if args.report:
                # Gerar relatório completo
                report = detector.generate_comprehensive_obsolescence_report(args.report)
                print(f"Relatório completo salvo em: {args.report}")
                
                if args.format != 'json':
                    print_obsolescence_summary(report, args.verbose)
            else:
                # Análise básica
                file_paths = detector._discover_project_files()
                reports = detector.analyze_project_obsolescence(file_paths)
                
                # Filtrar por thresholds
                filtered_reports = [
                    r for r in reports 
                    if (r.confidence_level >= args.confidence_threshold and 
                        r.obsolescence_score >= args.obsolescence_threshold)
                ]
                
                if args.format == 'json':
                    output_data = {
                        'reports': [r.to_dict() for r in filtered_reports],
                        'summary': {
                            'total_analyzed': len(file_paths),
                            'obsolete_found': len(filtered_reports),
                            'confidence_threshold': args.confidence_threshold,
                            'obsolescence_threshold': args.obsolescence_threshold
                        }
                    }
                    output_json(output_data, args.output)
                else:
                    print_reports_summary(filtered_reports, args.verbose)
    
    except Exception as e:
        print(f"Erro durante análise: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def output_json(data: dict, output_file: Optional[str] = None):
    """Saída em formato JSON."""
    json_str = json.dumps(data, indent=2, ensure_ascii=False)
    
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(json_str)
        print(f"Resultados salvos em: {output_file}")
    else:
        print(json_str)


def print_obsolescence_summary(report: dict, verbose: bool = False):
    """Imprime resumo do relatório de obsolescência."""
    summary = report['summary']
    
    print("\n" + "="*60)
    print("RELATÓRIO DE OBSOLESCÊNCIA FUNCIONAL")
    print("="*60)
    
    print(f"Arquivos analisados: {summary['total_files_analyzed']}")
    print(f"Arquivos obsoletos encontrados: {summary['obsolete_files_found']}")
    print(f"Remoções de alta confiança: {summary['high_confidence_removals']}")
    print(f"Remoções de média confiança: {summary['medium_confidence_removals']}")
    print(f"Items de código morto: {summary['dead_code_items']}")
    print(f"Esforço estimado de limpeza: {summary['estimated_cleanup_effort_hours']:.1f} horas")
    
    # Recomendações
    print("\nRECOMENDAÇÕES PRIORIZADAS:")
    for rec in report['recommendations']:
        priority_symbol = "🔴" if rec['priority'] == 'high' else "🟡" if rec['priority'] == 'medium' else "🟢"
        print(f"{priority_symbol} {rec['description']}")
        if verbose:
            print(f"   Esforço estimado: {rec['estimated_effort']:.1f} horas")
            print(f"   Arquivos exemplo: {', '.join(rec['files'][:3])}")
    
    # Avaliação de risco
    risk = report['risk_assessment']
    risk_symbol = "🔴" if risk['overall_risk_level'] == 'high' else "🟡" if risk['overall_risk_level'] == 'medium' else "🟢"
    print(f"\nNÍVEL DE RISCO: {risk_symbol} {risk['overall_risk_level'].upper()}")
    
    if verbose:
        print(f"Arquivos de alto risco: {risk['high_risk_files_count']}")
        print(f"Componentes críticos: {risk['critical_components_count']}")
        print(f"Abordagem recomendada: {risk['recommended_approach']}")


def print_dead_code_summary(results: dict, verbose: bool = False):
    """Imprime resumo de código morto."""
    summary = results['summary']
    
    print("\n" + "="*50)
    print("RELATÓRIO DE CÓDIGO MORTO")
    print("="*50)
    
    print(f"Arquivos analisados: {summary['total_files_analyzed']}")
    print(f"Items de código morto encontrados: {summary['dead_code_items_found']}")
    print(f"Remoções de alta confiança: {summary['high_confidence_removals']}")
    
    if verbose and results['dead_code_reports']:
        print("\nITEMS DE CÓDIGO MORTO (Top 10):")
        for item in results['dead_code_reports'][:10]:
            confidence_bar = "█" * int(item['confidence_score'] * 10)
            print(f"  {item['file_path']}:{item['line_number']}")
            print(f"    {item['dead_code_type']}: {item['item_name']}")
            print(f"    Confiança: {confidence_bar} {item['confidence_score']:.2f}")
            print(f"    Razão: {item['reason']}")
            print()


def print_reports_summary(reports: list, verbose: bool = False):
    """Imprime resumo dos relatórios de obsolescência."""
    if not reports:
        print("Nenhum arquivo obsoleto encontrado com os critérios especificados.")
        return
    
    print(f"\nEncontrados {len(reports)} arquivos potencialmente obsoletos:")
    print("-" * 60)
    
    for report in reports[:20]:  # Top 20
        obsolescence_bar = "█" * int(report.obsolescence_score * 10)
        confidence_bar = "█" * int(report.confidence_level * 10)
        
        print(f"\n📁 {report.file_path}")
        print(f"   Obsolescência: {obsolescence_bar} {report.obsolescence_score:.2f}")
        print(f"   Confiança:     {confidence_bar} {report.confidence_level:.2f}")
        
        if verbose:
            print(f"   Razões: {', '.join(report.reasons[:3])}")
            if report.replacement_suggestions:
                print(f"   Sugestões: {report.replacement_suggestions[0]}")
            if report.impact_analysis:
                risk = report.impact_analysis.get('risk_assessment', 'unknown')
                print(f"   Risco: {risk}")
    
    if len(reports) > 20:
        print(f"\n... e mais {len(reports) - 20} arquivos.")


if __name__ == '__main__':
    main()