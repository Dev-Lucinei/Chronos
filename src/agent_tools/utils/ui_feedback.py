"""
Módulo de feedback visual para as ferramentas do agente, utilizando a biblioteca Rich.
Fornece uma interface unificada para barras de progresso, spinners e logs coloridos.
"""

import sys
from typing import Optional, Any
from contextlib import contextmanager

try:
    from rich.console import Console
    from rich.progress import (
        Progress,
        SpinnerColumn,
        TextColumn,
        BarColumn,
        TaskProgressColumn,
        TimeElapsedColumn,
        TimeRemainingColumn
    )
    from rich.theme import Theme
    from rich.logging import RichHandler
    import logging
    
    HAS_RICH = True
except ImportError:
    HAS_RICH = False

# Tema personalizado para o Agent Tools
custom_theme = Theme({
    "info": "cyan",
    "warning": "yellow",
    "error": "bold red",
    "success": "bold green",
    "highlight": "magenta",
    "dim": "dim white"
})

class ProgressManager:
    """
    Gerenciador Singleton para feedback visual usando Rich.
    Gerencia console e barras de progresso de forma centralizada.
    """
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ProgressManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        if HAS_RICH:
            self.console = Console(theme=custom_theme)
            self._progress = None
        else:
            self.console = None
            
        self._initialized = True

    def print(self, text: str, style: str = None):
        """Imprime texto formatado no console."""
        if HAS_RICH:
            self.console.print(text, style=style)
        else:
            print(text)

    def log(self, message: str, level: str = "info"):
        """
        Loga uma mensagem sem quebrar a barra de progresso ativa.
        Levels: info, warning, error, success
        """
        if not HAS_RICH:
            prefix = {"info": "ℹ️", "warning": "⚠️", "error": "❌", "success": "✅"}.get(level, "")
            print(f"{prefix} {message}")
            return

        # Mapeamento de ícones e estilos
        icons = {
            "info": "ℹ️",
            "warning": "⚠️",
            "error": "❌",
            "success": "✅"
        }
        style = level  # O nome do nível corresponde ao estilo no tema
        
        icon = icons.get(level, "")
        formatted_msg = f"[{style}]{icon} {message}[/{style}]"
        
        if self._progress:
            self._progress.console.print(formatted_msg)
        else:
            self.console.print(formatted_msg)

    @contextmanager
    def progress(self, description: str = "Processando...", total: Optional[int] = None):
        """
        Context manager para criar e gerenciar uma barra de progresso.
        
        Args:
            description: Texto inicial da tarefa.
            total: Total de passos (None para spinner indeterminado).
        """
        if not HAS_RICH:
            print(f"⏳ {description}")
            yield FallbackTask()
            print("✅ Concluído.")
            return

        # Configuração das colunas da barra
        columns = [
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
        ]
        
        if total is not None:
            columns.extend([
                BarColumn(),
                TaskProgressColumn(),
                TimeElapsedColumn(),
                TimeRemainingColumn()
            ])
        else:
            columns.append(TimeElapsedColumn())

        self._progress = Progress(
            *columns,
            console=self.console,
            transient=True,  # Remove a barra ao finalizar
            expand=True
        )

        with self._progress:
            task_id = self._progress.add_task(description, total=total)
            yield RichTask(self._progress, task_id)
        
        self._progress = None

class RichTask:
    """Wrapper para uma tarefa do Rich Progress."""
    def __init__(self, progress_instance, task_id):
        self.progress = progress_instance
        self.task_id = task_id

    def update(self, advance: int = 0, description: str = None, total: int = None):
        """Atualiza o progresso da tarefa."""
        kwargs = {}
        if advance: kwargs['advance'] = advance
        if description: kwargs['description'] = description
        if total: kwargs['total'] = total
        
        self.progress.update(self.task_id, **kwargs)

class FallbackTask:
    """Fallback para quando o Rich não está disponível."""
    def update(self, advance: int = 0, description: str = None, total: int = None):
        if description:
            print(f"➡️ {description}")

# Instância global para uso fácil
ui = ProgressManager()
