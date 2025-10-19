#!/usr/bin/env python3
"""
CLI para consolidação automática de duplicatas.

Esta ferramenta permite executar consolidação de duplicatas com backups automáticos
e validação de integridade pós-consolidação.
"""

import argparse
import sys
import json
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from agent_tools.documentation.organizer import ContentOrganizer
from agent_tools.documentation.duplication_detector import DuplicationDetector
from agent_tools.documentation.consolidation_engine import ConsolidationEngine


def main():
    """Ponto de entrada principal da CLI."""
    parser = argparse.ArgumentParser(
        description="Consolidar duplicatas de documentação automaticamente",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  python consolidation_cli.py /caminho/projeto --dry-run
  python consolidation_cli.py . --execute --backup-dir ./backups
  python consolidation_cli.py . --rollback ./backups/backup_20241018_210000
        """
    )
    
    parser.add_argument(
        'project_path',
        help='Caminho para o diretório raiz do projeto'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Executar simulação sem fazer mudanças reais'
    )
    
    parser.add_argument(
        '--execute',
        action='store_true',
        help='Executar consolidação real (requer confirmação)'
    )
    
    parser.add_argument(
        '--rollback',
        help='Reverter consolidação usando diretório de backup especificado'
    )
    
    parser.add_argument(
        '--backup-dir',
        help='Diretório personalizado para backups'
    )
    
    parser.add_argument(
        '--threshold-consolidation',
        type=float,
        default=0.85,
        help='Threshold mínimo para consolidação (padrão: 0.85)'
    )
    
    parser.add_argument(
        '--output-plan',
        help='Salvar plano de consolidação em arquivo JSON'
    )
    
    parser.add_argument(
        '--load-plan',
        help='Carregar plano de consolidação de arquivo JSON'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Saída detalhada'
    )
    
    parser.add_argument(
        '--force',
        action='store_true',
        help='Pular confirmações (use com cuidado!)'
    )
    
    args = parser.parse_args()
    
    # Validar argumentos
    if args.execute and args.dry_run:
        print("❌ Erro: --execute e --dry-run são mutuamente exclusivos")
        sys.exit(1)
    
    if args.rollback:
        return handle_rollback(args)
    
    # Validar caminho do projeto
    project_path = Path(args.project_path)
    if not project_path.exists():
        print(f"❌ Erro: Caminho do projeto '{project_path}' não existe.")
        sys.exit(1)
    
    try:
        # Executar consolidação
        if args.load_plan:
            return execute_from_plan(args)
        else:
            return execute_full_analysis(args)
            
    except KeyboardInterrupt:
        print("\n⚠️ Operação cancelada pelo usuário.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erro durante execução: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def execute_full_analysis(args):
    """Executar análise completa e consolidação."""
    project_path = Path(args.project_path)
    
    # Passo 1: Analisar documentação
    if args.verbose:
        print(f"📊 Analisando documentação em: {project_path}")
    
    organizer = ContentOrganizer(str(project_path))
    inventory = organizer.analyze_existing_docs()
    
    if args.verbose:
        print(f"   ✅ Encontrados {inventory.total_files} documentos")
    
    # Passo 2: Detectar duplicações
    if args.verbose:
        print("🔍 Detectando duplicações...")
    
    detector = DuplicationDetector(str(project_path))
    detector.near_exact_threshold = args.threshold_consolidation
    report = detector.analyze_duplications(inventory)
    
    # Passo 3: Criar plano de consolidação
    if args.verbose:
        print("📋 Criando plano de consolidação...")
    
    engine = ConsolidationEngine(str(project_path))
    plan = engine.create_consolidation_plan(report)
    
    # Mostrar resumo do plano
    print("\n" + "="*60)
    print("📋 PLANO DE CONSOLIDAÇÃO")
    print("="*60)
    print(f"Operações planejadas: {len(plan.operations)}")
    print(f"Economia estimada: {plan.estimated_space_saved:,} bytes")
    print(f"Nível de risco: {plan.risk_level.upper()}")
    print(f"Diretório de backup: {plan.backup_directory}")
    
    if plan.operations:
        print(f"\n📝 OPERAÇÕES DETALHADAS:")
        print("-" * 60)
        for i, op in enumerate(plan.operations, 1):
            print(f"\n{i}. {op['type'].upper()} (Risco: {op['risk']})")
            print(f"   Alvo: {op['target_file']}")
            print(f"   Fontes: {len(op['source_files'])} arquivo(s)")
            for source in op['source_files']:
                print(f"     - {source}")
            print(f"   Motivo: {op['reason']}")
    else:
        print("\n✅ Nenhuma consolidação necessária!")
        return 0
    
    # Salvar plano se solicitado
    if args.output_plan:
        with open(args.output_plan, 'w', encoding='utf-8') as f:
            json.dump(plan.to_dict(), f, indent=2, ensure_ascii=False)
        print(f"\n💾 Plano salvo em: {args.output_plan}")
    
    # Executar consolidação
    if args.dry_run:
        print(f"\n🧪 SIMULAÇÃO (DRY RUN)")
        print("-" * 60)
        results = engine.execute_consolidation(plan, dry_run=True)
        print(f"\n✅ Simulação concluída: {len(results)} operações simuladas")
        
    elif args.execute:
        # Confirmar execução
        if not args.force:
            print(f"\n⚠️ ATENÇÃO: Esta operação irá:")
            print(f"   - Remover {sum(len(op['source_files']) for op in plan.operations)} arquivo(s)")
            print(f"   - Criar backups em {plan.backup_directory}")
            print(f"   - Consolidar conteúdo preservando seções únicas")
            
            response = input(f"\nDeseja continuar? (sim/não): ").lower().strip()
            if response not in ['sim', 's', 'yes', 'y']:
                print("❌ Operação cancelada.")
                return 1
        
        print(f"\n🚀 EXECUTANDO CONSOLIDAÇÃO")
        print("-" * 60)
        results = engine.execute_consolidation(plan, dry_run=False)
        
        # Validar resultados
        validation = engine.validate_consolidation(results)
        
        print(f"\n📊 RESULTADOS DA CONSOLIDAÇÃO")
        print("-" * 60)
        print(f"Operações executadas: {validation['total_operations']}")
        print(f"Sucessos: {validation['successful_operations']}")
        print(f"Falhas: {validation['failed_operations']}")
        print(f"Arquivos removidos: {validation['total_files_removed']}")
        print(f"Backups criados: {validation['total_backups_created']}")
        print(f"Integridade: {'✅ OK' if validation['overall_success'] else '❌ PROBLEMAS'}")
        
        if not validation['overall_success']:
            print(f"\n⚠️ PROBLEMAS DE INTEGRIDADE DETECTADOS:")
            for check in validation['integrity_checks']:
                if check['status'] != 'valid':
                    print(f"   - {check['file']}: {check['status']}")
            
            print(f"\n🔄 Para reverter: python {sys.argv[0]} {args.project_path} --rollback {plan.backup_directory}")
        
        return 0 if validation['overall_success'] else 1
    
    else:
        print(f"\n💡 Para executar:")
        print(f"   Simulação: python {sys.argv[0]} {args.project_path} --dry-run")
        print(f"   Execução:  python {sys.argv[0]} {args.project_path} --execute")
        return 0


def execute_from_plan(args):
    """Executar consolidação a partir de plano salvo."""
    project_path = Path(args.project_path)
    
    # Carregar plano
    try:
        with open(args.load_plan, 'r', encoding='utf-8') as f:
            plan_data = json.load(f)
    except Exception as e:
        print(f"❌ Erro ao carregar plano: {e}")
        return 1
    
    print(f"📋 Carregando plano de: {args.load_plan}")
    print(f"Operações: {plan_data.get('total_operations', 0)}")
    
    # Recriar objeto do plano
    from agent_tools.documentation.consolidation_engine import ConsolidationPlan
    plan = ConsolidationPlan()
    plan.operations = plan_data['operations']
    plan.backup_directory = plan_data['backup_directory']
    plan.estimated_space_saved = plan_data['estimated_space_saved']
    plan.risk_level = plan_data['risk_level']
    
    # Executar
    engine = ConsolidationEngine(str(project_path))
    
    if args.dry_run:
        results = engine.execute_consolidation(plan, dry_run=True)
        print(f"✅ Simulação do plano concluída")
    elif args.execute:
        if not args.force:
            response = input(f"Executar plano com {len(plan.operations)} operações? (sim/não): ").lower().strip()
            if response not in ['sim', 's', 'yes', 'y']:
                print("❌ Operação cancelada.")
                return 1
        
        results = engine.execute_consolidation(plan, dry_run=False)
        validation = engine.validate_consolidation(results)
        
        print(f"✅ Plano executado: {validation['successful_operations']}/{validation['total_operations']} sucessos")
        return 0 if validation['overall_success'] else 1
    
    return 0


def handle_rollback(args):
    """Lidar com operação de rollback."""
    project_path = Path(args.project_path)
    backup_dir = args.rollback
    
    if not Path(backup_dir).exists():
        print(f"❌ Diretório de backup não encontrado: {backup_dir}")
        return 1
    
    print(f"🔄 ROLLBACK DE CONSOLIDAÇÃO")
    print(f"Projeto: {project_path}")
    print(f"Backup: {backup_dir}")
    
    if not args.force:
        response = input(f"\nIsto irá restaurar arquivos do backup. Continuar? (sim/não): ").lower().strip()
        if response not in ['sim', 's', 'yes', 'y']:
            print("❌ Rollback cancelado.")
            return 1
    
    engine = ConsolidationEngine(str(project_path))
    success = engine.rollback_consolidation(backup_dir)
    
    if success:
        print("✅ Rollback concluído com sucesso!")
        return 0
    else:
        print("❌ Rollback falhou!")
        return 1


if __name__ == '__main__':
    sys.exit(main())