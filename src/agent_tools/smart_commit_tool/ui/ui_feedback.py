"""
UI Feedback - Interface de feedback para usuário

Fornece feedback visual claro usando rich library para progress bars,
tabelas formatadas e mensagens coloridas.
"""

from typing import List, Optional

from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.panel import Panel
from rich.text import Text

from ..models import CommitGroup, CommitMessage, CommitResult, BatchResult


class UIFeedback:
    """
    Gerenciador de feedback visual para o usuário.
    
    Usa rich library para criar interfaces CLI atraentes.
    """
    
    def __init__(self, verbose: bool = True):
        """
        Inicializa o feedback UI.
        
        Args:
            verbose: Se deve mostrar mensagens detalhadas
        """
        self.console = Console()
        self.verbose = verbose
    
    def print_header(self, title: str) -> None:
        """Imprime cabeçalho formatado."""
        self.console.print(f"\n[bold cyan]{title}[/bold cyan]\n")
    
    def print_success(self, message: str) -> None:
        """Imprime mensagem de sucesso."""
        self.console.print(f"[green]✓[/green] {message}")
    
    def print_error(self, message: str) -> None:
        """Imprime mensagem de erro."""
        self.console.print(f"[red]✗[/red] {message}")
    
    def print_warning(self, message: str) -> None:
        """Imprime mensagem de aviso."""
        self.console.print(f"[yellow]⚠[/yellow] {message}")
    
    def print_info(self, message: str) -> None:
        """Imprime mensagem informativa."""
        if self.verbose:
            self.console.print(f"[blue]ℹ[/blue] {message}")
    
    def show_analysis_summary(self, total_files: int, groups: int) -> None:
        """Mostra resumo da análise."""
        self.print_header("📊 Análise Concluída")
        self.console.print(f"  Arquivos modificados: [bold]{total_files}[/bold]")
        self.console.print(f"  Grupos de commit: [bold]{groups}[/bold]\n")
    
    def show_groups_table(self, groups: List[CommitGroup]) -> None:
        """Mostra tabela de grupos de commits."""
        table = Table(title="Grupos de Commits Identificados", show_header=True)
        table.add_column("Tipo", style="cyan", width=12)
        table.add_column("Arquivos", justify="right", style="magenta")
        table.add_column("Prioridade", justify="center", style="yellow")
        table.add_column("Relacionamento", style="green")
        
        for idx, group in enumerate(groups, 1):
            table.add_row(
                group.commit_type.value,
                str(len(group.files)),
                str(group.priority),
                group.related_by
            )
        
        self.console.print(table)
        self.console.print()
    
    def show_messages_preview(
        self,
        groups: List[CommitGroup],
        messages: List[CommitMessage]
    ) -> None:
        """Mostra preview das mensagens geradas."""
        self.print_header("📝 Mensagens Geradas")
        
        for idx, (group, message) in enumerate(zip(groups, messages), 1):
            panel_title = f"Commit {idx}: {group.commit_type.value}"
            
            content = Text()
            content.append(f"Subject: ", style="bold")
            content.append(f"{message.subject}\n", style="cyan")
            
            if message.body:
                content.append(f"\nBody:\n", style="bold")
                content.append(f"{message.body}\n", style="dim")
            
            content.append(f"\nArquivos ({len(group.files)}): ", style="bold")
            file_list = ", ".join([f.path for f in group.files[:3]])
            if len(group.files) > 3:
                file_list += f" ... (+{len(group.files) - 3})"
            content.append(file_list, style="green")
            
            panel = Panel(content, title=panel_title, border_style="blue")
            self.console.print(panel)
    
    def confirm_execution(self, count: int) -> bool:
        """
        Solicita confirma do usuário para executar commits.
        
        Args:
            count: Número de commits a executar
            
        Returns:
            bool: True se usuário confirmou
        """
        self.console.print()
        response = self.console.input(
            f"[bold yellow]Executar {count} commit(s)? (s/n): [/bold yellow]"
        )
        return response.lower() in ['s', 'sim', 'y', 'yes']
    
    def show_execution_progress(self, total: int):
        """
        Retorna contexto de progresso para execução.
        
        Use com 'with' statement:
        with ui.show_execution_progress(5) as progress:
            task = progress.add_task("Executando...", total=5)
            ...
        """
        return Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            console=self.console
        )
    
    def show_batch_result(self, result: BatchResult) -> None:
        """Mostra resultado da execução em lote."""
        self.print_header("✨ Execução Concluída")
        
        # Resumo
        self.console.print(f"  Total de commits: [bold]{result.total_commits}[/bold]")
        self.console.print(f"  Bem-sucedidos: [green]{result.successful}[/green]")
        self.console.print(f"  Falhados: [red]{result.failed}[/red]")
        self.console.print(f"  Duração: [yellow]{result.duration:.2f}s[/yellow]\n")
        
        # Detalhes dos commits
        if result.results:
            table = Table(title="Detalhes dos Commits", show_header=True)
            table.add_column("#", justify="right", style="cyan")
            table.add_column("Status", justify="center")
            table.add_column("Hash", style="magenta", width=12)
            table.add_column("Mensagem", style="white")
            
            for idx, commit_result in enumerate(result.results, 1):
                status = "[green]✓[/green]" if commit_result.success else "[red]✗[/red]"
                commit_hash = commit_result.commit_hash[:8] if commit_result.commit_hash else "N/A"
                message = commit_result.message[:50] + "..." if len(commit_result.message) > 50 else commit_result.message
                
                table.add_row(str(idx), status, commit_hash, message)
            
            self.console.print(table)
        
        # Erros
        if result.failed > 0:
            self.console.print("\n[bold red]Erros:[/bold red]")
            for idx, commit_result in enumerate(result.results, 1):
                if not commit_result.success and commit_result.error:
                    self.console.print(f"  Commit {idx}: {commit_result.error}")
    
    def show_dry_run_message(self) -> None:
        """Mostra mensagem de dry-run."""
        panel = Panel(
            "[yellow]Modo DRY-RUN ativo. Nenhum commit será executado.[/yellow]",
            title="⚠️ Aviso",
            border_style="yellow"
        )
        self.console.print(panel)
