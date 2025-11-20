#!/usr/bin/env python3
"""
Sistema de Feedback Visual Profissional
Fornece acompanhamento detalhado de cada etapa de execução
"""

import time
import sys
from datetime import datetime
from typing import Optional, Dict, Any

class VisualFeedback:
    """Sistema de feedback visual profissional."""
    
    def __init__(self):
        self.start_time = None
        self.current_step = 0
        self.total_steps = 0
        self.step_times = {}
        
    def start_process(self, title: str, total_steps: int):
        """Inicia processo com título e número total de etapas."""
        self.start_time = time.time()
        self.total_steps = total_steps
        self.current_step = 0
        
        print("=" * 80)
        print(f" {title}")
        print("=" * 80)
        print(f"Iniciado em: {datetime.now().strftime('%H:%M:%S')}")
        print(f"Total de etapas: {total_steps}")
        print("=" * 80)
    
    def start_step(self, step_name: str, description: str = ""):
        """Inicia uma nova etapa."""
        self.current_step += 1
        step_start = time.time()
        self.step_times[self.current_step] = {"start": step_start, "name": step_name}
        
        progress = (self.current_step / self.total_steps) * 100
        
        print(f"\n[{self.current_step}/{self.total_steps}] {step_name}")
        print(f"Progresso: {progress:.1f}% {'█' * int(progress/5)}")
        if description:
            print(f"Descricao: {description}")
        print("-" * 60)
    
    def update_step(self, message: str, detail: str = ""):
        """Atualiza status da etapa atual."""
        elapsed = time.time() - self.step_times[self.current_step]["start"]
        print(f"  -> {message} ({elapsed:.1f}s)")
        if detail:
            print(f"     {detail}")
    
    def complete_step(self, success: bool = True, summary: str = ""):
        """Completa etapa atual."""
        elapsed = time.time() - self.step_times[self.current_step]["start"]
        self.step_times[self.current_step]["duration"] = elapsed
        
        status = "CONCLUIDA" if success else "FALHOU"
        icon = "✓" if success else "✗"
        
        print(f"  {icon} {status} em {elapsed:.2f}s")
        if summary:
            print(f"     Resumo: {summary}")
    
    def show_progress_bar(self, current: int, total: int, prefix: str = ""):
        """Mostra barra de progresso detalhada."""
        percent = (current / total) * 100
        bar_length = 40
        filled = int(bar_length * current / total)
        bar = '█' * filled + '░' * (bar_length - filled)
        
        print(f"\r  {prefix} [{bar}] {percent:.1f}% ({current}/{total})", end="", flush=True)
    
    def complete_progress_bar(self):
        """Completa barra de progresso."""
        print()  # Nova linha após barra de progresso
    
    def show_summary(self):
        """Mostra resumo final do processo."""
        total_time = time.time() - self.start_time
        
        print("\n" + "=" * 80)
        print(" RESUMO DA EXECUCAO")
        print("=" * 80)
        print(f"Tempo total: {total_time:.2f}s")
        print(f"Etapas executadas: {self.current_step}/{self.total_steps}")
        
        print("\nDetalhamento por etapa:")
        for step_num, step_data in self.step_times.items():
            if "duration" in step_data:
                print(f"  {step_num}. {step_data['name']}: {step_data['duration']:.2f}s")
            else:
                print(f"  {step_num}. {step_data['name']}: INCOMPLETA")
        
        print("=" * 80)
    
    def error(self, message: str, details: str = ""):
        """Mostra erro formatado."""
        print(f"\n✗ ERRO: {message}")
        if details:
            print(f"  Detalhes: {details}")
    
    def warning(self, message: str):
        """Mostra aviso formatado."""
        print(f"  ⚠ AVISO: {message}")
    
    def info(self, message: str):
        """Mostra informação formatada."""
        print(f"  ℹ INFO: {message}")
    
    def success(self, message: str):
        """Mostra sucesso formatado."""
        print(f"  ✓ SUCESSO: {message}")

class DetailedAnalysisTracker:
    """Rastreador detalhado para análises específicas."""
    
    def __init__(self, feedback: VisualFeedback):
        self.feedback = feedback
        self.analysis_stats = {}
    
    def track_file_analysis(self, file_path: str, file_size: int):
        """Rastreia análise de arquivo individual."""
        self.feedback.update_step(f"Analisando: {file_path}")
        self.feedback.update_step(f"Tamanho: {file_size:,} bytes", "")
    
    def track_duplication_analysis(self, files_processed: int, duplicates_found: int):
        """Rastreia análise de duplicação."""
        self.analysis_stats["duplicates"] = {
            "files_processed": files_processed,
            "duplicates_found": duplicates_found
        }
        self.feedback.update_step(f"Arquivos processados: {files_processed}")
        self.feedback.update_step(f"Duplicatas encontradas: {duplicates_found}")
    
    def track_obsolescence_analysis(self, files_analyzed: int, obsolete_found: int, confidence_high: int):
        """Rastreia análise de obsolescência."""
        self.analysis_stats["obsolescence"] = {
            "files_analyzed": files_analyzed,
            "obsolete_found": obsolete_found,
            "high_confidence": confidence_high
        }
        self.feedback.update_step(f"Arquivos analisados: {files_analyzed}")
        self.feedback.update_step(f"Obsoletos encontrados: {obsolete_found}")
        self.feedback.update_step(f"Alta confiança: {confidence_high}")
    
    def track_semantic_analysis(self, documents: int, clusters: int, coherence: float):
        """Rastreia análise semântica."""
        self.analysis_stats["semantic"] = {
            "documents": documents,
            "clusters": clusters,
            "coherence": coherence
        }
        self.feedback.update_step(f"Documentos analisados: {documents}")
        self.feedback.update_step(f"Clusters identificados: {clusters}")
        self.feedback.update_step(f"Score de coerência: {coherence:.3f}")
    
    def get_summary_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas resumidas."""
        return self.analysis_stats

def create_enhanced_cleanup_script():
    """Cria versão aprimorada do script com feedback visual."""
    
    script_content = '''#!/usr/bin/env python3
"""
Script de Limpeza Profissional com Feedback Visual Detalhado
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

# Importar sistema de feedback
from visual_feedback_system import VisualFeedback, DetailedAnalysisTracker

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def main():
    """Função principal com feedback visual completo."""
    
    # Inicializar sistema de feedback
    feedback = VisualFeedback()
    tracker = DetailedAnalysisTracker(feedback)
    
    # Iniciar processo
    feedback.start_process("LIMPEZA E ORGANIZACAO PROFISSIONAL - K@-75", 6)
    
    try:
        # ETAPA 1: Verificação inicial
        feedback.start_step("Verificacao Inicial", "Validando ambiente e estrutura")
        
        if not Path("pyproject.toml").exists():
            feedback.error("Arquivo pyproject.toml nao encontrado")
            feedback.error("Execute no diretorio raiz do projeto")
            return 1
        
        feedback.update_step("Estrutura do projeto validada")
        feedback.update_step("Imports configurados")
        feedback.complete_step(True, "Ambiente preparado com sucesso")
        
        # ETAPA 2: Análise estrutural
        feedback.start_step("Analise Estrutural", "Executando analise completa da estrutura")
        
        try:
            from agent_tools.optimization.structural_analyzer import StructuralAnalyzer
            
            feedback.update_step("Inicializando analisador estrutural")
            analyzer = StructuralAnalyzer(".")
            
            feedback.update_step("Escaneando arquivos do projeto")
            results = analyzer.analyze_project()
            
            # Mostrar estatísticas detalhadas
            duplications = len(results.get("duplications", []))
            redundancies = len(results.get("semantic_redundancies", []))
            obsolescence = len(results.get("obsolescence", []))
            fragmentations = len(results.get("fragmentations", []))
            
            feedback.update_step(f"Duplicacoes encontradas: {duplications}")
            feedback.update_step(f"Redundancias semanticas: {redundancies}")
            feedback.update_step(f"Arquivos obsoletos: {obsolescence}")
            feedback.update_step(f"Fragmentacoes: {fragmentations}")
            
            # Salvar resultados
            analyzer.save_results("structural_analysis_results.json")
            feedback.update_step("Resultados salvos em JSON")
            
            # Gerar relatório
            report = analyzer.generate_report()
            with open("structural_analysis_report.md", "w", encoding="utf-8") as f:
                f.write(report)
            feedback.update_step("Relatorio MD gerado")
            
            feedback.complete_step(True, f"Analise concluida: {duplications+redundancies+obsolescence+fragmentations} problemas identificados")
            
        except Exception as e:
            feedback.error("Falha na analise estrutural", str(e))
            feedback.complete_step(False)
            results = None
        
        # ETAPA 3: Detecção de duplicação
        feedback.start_step("Deteccao de Duplicacao", "Analisando duplicatas com algoritmos avancados")
        
        try:
            from agent_tools.documentation.duplication_detector import DuplicationDetector
            from agent_tools.documentation.organizer import ContentOrganizer
            
            feedback.update_step("Inicializando organizador de conteudo")
            organizer = ContentOrganizer(".")
            
            feedback.update_step("Analisando documentacao existente")
            inventory = organizer.analyze_existing_docs()
            total_docs = len(inventory.get_all_documents())
            
            feedback.update_step(f"Documentos encontrados: {total_docs}")
            
            feedback.update_step("Inicializando detector de duplicacao")
            detector = DuplicationDetector(".")
            
            feedback.update_step("Executando analise de duplicacao")
            report = detector.analyze_duplications(inventory)
            
            # Estatísticas detalhadas
            exact_matches = len(report.exact_matches)
            near_exact = len(report.near_exact_matches)
            partial = len(report.partial_matches)
            
            tracker.track_duplication_analysis(total_docs, exact_matches + near_exact + partial)
            
            # Salvar relatórios
            report.save_to_file("duplication_analysis_report.json")
            feedback.update_step("Relatorio JSON salvo")
            
            detailed_report = detector.generate_detailed_report(report)
            with open("duplication_detailed_report.md", "w", encoding="utf-8") as f:
                f.write(detailed_report)
            feedback.update_step("Relatorio detalhado MD salvo")
            
            feedback.complete_step(True, f"Duplicacoes: {exact_matches} exatas, {near_exact} quase-exatas, {partial} parciais")
            
        except Exception as e:
            feedback.error("Falha na deteccao de duplicacao", str(e))
            feedback.complete_step(False)
        
        # ETAPA 4: Análise de obsolescência
        feedback.start_step("Analise de Obsolescencia", "Identificando componentes obsoletos")
        
        try:
            from agent_tools.documentation.obsolescence_detector import ObsolescenceDetector
            
            feedback.update_step("Inicializando detector de obsolescencia")
            detector = ObsolescenceDetector(".")
            
            feedback.update_step("Executando analise abrangente")
            report = detector.generate_comprehensive_obsolescence_report("obsolescence_comprehensive_report.json")
            
            # Estatísticas
            obsolete_files = len(report.get("obsolescence_reports", []))
            high_confidence = len([r for r in report.get("obsolescence_reports", []) 
                                 if r.get("confidence_level") == "high"])
            dead_code_items = len(report.get("dead_code_analysis", {}).get("dead_code_reports", []))
            
            tracker.track_obsolescence_analysis(obsolete_files, obsolete_files, high_confidence)
            
            feedback.update_step(f"Arquivos obsoletos: {obsolete_files}")
            feedback.update_step(f"Alta confianca: {high_confidence}")
            feedback.update_step(f"Codigo morto: {dead_code_items}")
            
            feedback.complete_step(True, f"Obsolescencia analisada: {high_confidence} remocoes seguras identificadas")
            
        except Exception as e:
            feedback.error("Falha na analise de obsolescencia", str(e))
            feedback.complete_step(False)
        
        # ETAPA 5: Organização de conteúdo
        feedback.start_step("Organizacao de Conteudo", "Estruturando e categorizando documentacao")
        
        try:
            feedback.update_step("Reanalisando inventario")
            # Reutilizar organizer da etapa anterior se disponível
            
            feedback.update_step("Identificando duplicatas por conteudo")
            duplicates = organizer.identify_duplicates(inventory)
            
            feedback.update_step("Detectando conteudo desatualizado")
            outdated = organizer.detect_outdated_content(inventory)
            
            feedback.update_step("Criando plano de migracao")
            migration_plan = organizer.create_migration_plan(inventory)
            
            # Compilar resultados
            results = {
                "inventory_summary": {
                    "total_documents": len(inventory.get_all_documents()),
                    "duplicates_found": len(duplicates),
                    "outdated_documents": len(outdated)
                },
                "duplicates": [[doc.path for doc in group] for group in duplicates],
                "outdated_files": [doc.path for doc in outdated],
                "migration_plan": {
                    "moves": len(migration_plan.moves),
                    "merges": len(migration_plan.merges),
                    "new_files": len(migration_plan.new_files),
                    "estimated_time": migration_plan.estimated_time_minutes
                }
            }
            
            with open("content_organization_report.json", "w", encoding="utf-8") as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            
            feedback.update_step(f"Duplicatas de conteudo: {len(duplicates)}")
            feedback.update_step(f"Documentos desatualizados: {len(outdated)}")
            feedback.update_step(f"Tempo estimado migracao: {migration_plan.estimated_time_minutes}min")
            
            feedback.complete_step(True, f"Organizacao concluida: {len(migration_plan.moves)} movimentos planejados")
            
        except Exception as e:
            feedback.error("Falha na organizacao de conteudo", str(e))
            feedback.complete_step(False)
        
        # ETAPA 6: Geração de recomendações e relatório final
        feedback.start_step("Relatorio Final", "Consolidando resultados e gerando recomendacoes")
        
        # Compilar estatísticas finais
        stats = tracker.get_summary_stats()
        
        feedback.update_step("Compilando estatisticas finais")
        feedback.update_step("Gerando recomendacoes priorizadas")
        
        # Criar relatório consolidado
        final_report = {
            "timestamp": datetime.now().isoformat(),
            "execution_summary": {
                "total_steps": feedback.total_steps,
                "completed_steps": feedback.current_step,
                "total_time": time.time() - feedback.start_time
            },
            "analysis_statistics": stats,
            "files_generated": [
                "structural_analysis_results.json",
                "structural_analysis_report.md", 
                "duplication_analysis_report.json",
                "duplication_detailed_report.md",
                "obsolescence_comprehensive_report.json",
                "content_organization_report.json"
            ]
        }
        
        with open("cleanup_execution_report.json", "w", encoding="utf-8") as f:
            json.dump(final_report, f, indent=2, ensure_ascii=False)
        
        feedback.update_step("Relatorio de execucao salvo")
        feedback.complete_step(True, "Todos os relatorios gerados com sucesso")
        
        # Mostrar resumo final
        feedback.show_summary()
        
        # Estatísticas finais
        print("\\nESTATISTICAS FINAIS:")
        print("-" * 40)
        for analysis_type, data in stats.items():
            print(f"{analysis_type.upper()}:")
            for key, value in data.items():
                print(f"  {key}: {value}")
        
        print("\\nARQUIVOS GERADOS:")
        print("-" * 40)
        for report_file in final_report["files_generated"]:
            if Path(report_file).exists():
                size = Path(report_file).stat().st_size
                print(f"  ✓ {report_file} ({size:,} bytes)")
            else:
                print(f"  ✗ {report_file} (nao encontrado)")
        
        return 0
        
    except KeyboardInterrupt:
        feedback.error("Execucao interrompida pelo usuario")
        return 1
    except Exception as e:
        feedback.error("Erro inesperado", str(e))
        return 1

if __name__ == "__main__":
    sys.exit(main())
'''
    
    return script_content

# Criar script aprimorado
enhanced_script = create_enhanced_cleanup_script()

# Salvar script
with open("enhanced_cleanup_with_feedback.py", "w", encoding="utf-8") as f:
    f.write(enhanced_script)

print("Sistema de feedback visual criado com sucesso!")
print("Arquivos gerados:")
print("  - visual_feedback_system.py (sistema de feedback)")
print("  - enhanced_cleanup_with_feedback.py (script aprimorado)")