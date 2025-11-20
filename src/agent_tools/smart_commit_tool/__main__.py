"""
Entry point for Smart Commit Tool CLI

Permite executar o módulo diretamente:
    python -m agent_tools.smart_commit_tool [options]
"""

import argparse
import sys
from pathlib import Path

from .core import (GitAnalyzer, PatternAnalyzer, CommitCategorizer, 
                   MessageGenerator, CommitExecutor)
from .config import SmartCommitConfig
from .ui import UIFeedback
from .models import CommitPlan


class SmartCommitTool:
    """Ferramenta principal do Smart Commit System."""
    
    def __init__(self, repo_path=None, config_path=None, dry_run=False, auto_commit=False, verbose=True):
        self.repo_path = repo_path or str(Path.cwd())
        self.dry_run = dry_run
        self.auto_commit = auto_commit
        
        self.config = SmartCommitConfig(config_path)
        self.analyzer = GitAnalyzer(self.repo_path)
        self.pattern_analyzer = PatternAnalyzer()
        self.categorizer = CommitCategorizer()
        
        gemini_key = self.config.get_gemini_api_key()
        use_ai = self.config.is_ai_enabled()
        self.message_generator = MessageGenerator(gemini_key, use_ai)
        
        self.executor = CommitExecutor(self.repo_path, dry_run)
        self.ui = UIFeedback(verbose)
    
    def run(self) -> int:
        """Executa o fluxo completo."""
        try:
            # Fase 1: Análise
            self.ui.print_header("🔍 Analisando Repositório")
            changes = self.analyzer.get_changes()
            
            total = len(changes.modified) + len(changes.added) + len(changes.deleted)
            if total == 0:
                self.ui.print_info("Nenhuma mudança detectada.")
                return 0
            
            commits = self.analyzer.get_commit_history(50)
            patterns = self.pattern_analyzer.analyze_commit_history(commits)
            
            # Fase 2: Categorização
            self.ui.print_header("📋 Categorizando")
            all_changes = changes.modified + changes.added + changes.deleted
            categorized = self.categorizer.categorize(all_changes)
            groups = self.categorizer.group_related_changes(categorized)
            groups = self.categorizer.merge_groups(groups, self.config.get_max_files_per_commit())
            
            self.ui.show_analysis_summary(total, len(groups))
            self.ui.show_groups_table(groups)
            
            # Fase 3: Geração
            self.ui.print_header("✍️ Gerando Mensagens")
            messages = self.message_generator.generate_batch(groups, patterns)
            self.ui.show_messages_preview(groups, messages)
            
            plans = [CommitPlan(g, m, [f.path for f in g.files], i) 
                    for i, (g, m) in enumerate(zip(groups, messages))]
            
            # Fase 4: Execução
            if self.dry_run:
                self.ui.show_dry_run_message()
                return 0
            
            if not self.auto_commit and not self.ui.confirm_execution(len(plans)):
                self.ui.print_info("Cancelado.")
                return 0
            
            self.ui.print_header("🚀 Executando")
            with self.ui.show_execution_progress(len(plans)) as progress:
                task = progress.add_task("Commits...", total=len(plans))
                result = self.executor.execute_batch(plans)
                progress.update(task, advance=len(plans))
            
            self.ui.show_batch_result(result)
            return 0 if result.failed == 0 else 1
        
        except Exception as e:
            self.ui.print_error(f"Erro: {e}")
            return 1


def main(args=None):
    """Ponto de entrada CLI."""
    parser = argparse.ArgumentParser(description="Smart Commit Tool")
    parser.add_argument('--repo', help='Caminho do repositório')
    parser.add_argument('--config', help='Arquivo de configuração')
    parser.add_argument('--dry-run', action='store_true', help='Simula sem executar')
    parser.add_argument('--auto', action='store_true', help='Sem confirmação')
    parser.add_argument('--quiet', action='store_true', help='Modo silencioso')
    
    parsed = parser.parse_args(args)
    
    tool = SmartCommitTool(
        repo_path=parsed.repo,
        config_path=parsed.config,
        dry_run=parsed.dry_run,
        auto_commit=parsed.auto,
        verbose=not parsed.quiet
    )
    
    return tool.run()


if __name__ == "__main__":
    sys.exit(main())
