"""
Progress Feedback Module - Visual feedback for CLI operations.

This module provides enhanced visual feedback for long-running operations
in the CLI, including progress bars, spinners, and status messages.
"""

import sys
import time
import threading
from typing import Optional, List
from datetime import datetime


class ProgressBar:
    """
    Animated progress bar for CLI.
    
    Example:
        with ProgressBar("Processing files", total=100) as pb:
            for i in range(100):
                pb.update(i + 1)
                time.sleep(0.1)
    """
    
    def __init__(self, description: str = "Progress", total: int = 100, width: int = 40):
        """
        Initialize progress bar.
        
        Args:
            description: Description of the operation
            total: Total number of steps
            width: Width of the progress bar in characters
        """
        self.description = description
        self.total = total
        self.width = width
        self.current = 0
        self.start_time = None
        
    def __enter__(self):
        """Context manager entry."""
        self.start_time = time.time()
        self.update(0)
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if exc_type is None:
            self.update(self.total)
            print()  # New line after completion
        
    def update(self, current: int, status: str = None):
        """
        Update progress bar.
        
        Args:
            current: Current progress value
            status: Optional status message
        """
        self.current = current
        percentage = (current / self.total) * 100
        filled = int((current / self.total) * self.width)
        bar = '█' * filled + '░' * (self.width - filled)
        
        # Calculate elapsed time and ETA
        if self.start_time:
            elapsed = time.time() - self.start_time
            if current > 0:
                eta = (elapsed / current) * (self.total - current)
                time_str = f" | {elapsed:.1f}s / ETA: {eta:.1f}s"
            else:
                time_str = f" | {elapsed:.1f}s"
        else:
            time_str = ""
        
        # Build status line
        status_str = f" - {status}" if status else ""
        
        # Print progress bar
        sys.stdout.write(f'\r{self.description}: [{bar}] {percentage:.1f}%{time_str}{status_str}')
        sys.stdout.flush()


class Spinner:
    """
    Animated spinner for indeterminate operations.
    
    Example:
        with Spinner("Loading data"):
            time.sleep(5)
    """
    
    FRAMES = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
    
    def __init__(self, description: str = "Processing", show_time: bool = True):
        """
        Initialize spinner.
        
        Args:
            description: Description of the operation
            show_time: Whether to show elapsed time
        """
        self.description = description
        self.show_time = show_time
        self.running = False
        self.thread = None
        self.start_time = None
        
    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()
        if exc_type is None:
            print(f"\r{self.description}: ✅ Concluído!{' ' * 20}")
        else:
            print(f"\r{self.description}: ❌ Erro!{' ' * 20}")
        
    def start(self):
        """Start the spinner animation."""
        self.running = True
        self.start_time = time.time()
        self.thread = threading.Thread(target=self._animate)
        self.thread.daemon = True
        self.thread.start()
        
    def stop(self):
        """Stop the spinner animation."""
        self.running = False
        if self.thread:
            self.thread.join()
            
    def _animate(self):
        """Animation loop."""
        frame_idx = 0
        while self.running:
            frame = self.FRAMES[frame_idx % len(self.FRAMES)]
            
            if self.show_time and self.start_time:
                elapsed = time.time() - self.start_time
                time_str = f" ({elapsed:.1f}s)"
            else:
                time_str = ""
            
            sys.stdout.write(f'\r{frame} {self.description}{time_str}...')
            sys.stdout.flush()
            
            frame_idx += 1
            time.sleep(0.1)


class StageProgress:
    """
    Multi-stage progress indicator.
    
    Example:
        stages = ["Analyzing", "Processing", "Generating"]
        with StageProgress(stages) as sp:
            for stage in stages:
                sp.next_stage()
                time.sleep(2)
    """
    
    def __init__(self, stages: List[str]):
        """
        Initialize stage progress.
        
        Args:
            stages: List of stage names
        """
        self.stages = stages
        self.current_stage = 0
        self.start_time = None
        
    def __enter__(self):
        """Context manager entry."""
        self.start_time = time.time()
        self._display()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if exc_type is None:
            self.current_stage = len(self.stages)
            self._display()
            print()
        
    def next_stage(self, status: str = None):
        """
        Move to next stage.
        
        Args:
            status: Optional status message for current stage
        """
        if self.current_stage < len(self.stages):
            self.current_stage += 1
            self._display(status)
            
    def _display(self, status: str = None):
        """Display current progress."""
        stages_display = []
        for i, stage in enumerate(self.stages):
            if i < self.current_stage:
                stages_display.append(f"✅ {stage}")
            elif i == self.current_stage:
                stages_display.append(f"🔄 {stage}")
            else:
                stages_display.append(f"⏳ {stage}")
        
        # Calculate progress
        progress = (self.current_stage / len(self.stages)) * 100
        
        # Elapsed time
        if self.start_time:
            elapsed = time.time() - self.start_time
            time_str = f" | {elapsed:.1f}s"
        else:
            time_str = ""
        
        # Status
        status_str = f" - {status}" if status else ""
        
        # Print
        print(f"\r📊 Progresso: {progress:.0f}%{time_str}{status_str}")
        for stage_display in stages_display:
            print(f"   {stage_display}")
        
        # Move cursor up to overwrite on next update
        if self.current_stage < len(self.stages):
            sys.stdout.write(f'\033[{len(stages_display) + 1}A')
            sys.stdout.flush()


class StatusMessage:
    """
    Simple status message with icons.
    
    Example:
        StatusMessage.info("Processing data...")
        StatusMessage.success("Done!")
        StatusMessage.error("Failed!")
    """
    
    @staticmethod
    def info(message: str):
        """Display info message."""
        print(f"ℹ️  {message}")
        
    @staticmethod
    def success(message: str):
        """Display success message."""
        print(f"✅ {message}")
        
    @staticmethod
    def error(message: str):
        """Display error message."""
        print(f"❌ {message}")
        
    @staticmethod
    def warning(message: str):
        """Display warning message."""
        print(f"⚠️  {message}")
        
    @staticmethod
    def progress(message: str):
        """Display progress message."""
        print(f"🔄 {message}")
        
    @staticmethod
    def step(step_num: int, total: int, message: str):
        """Display step message."""
        print(f"📍 [{step_num}/{total}] {message}")


# Convenience functions
def with_progress(description: str, total: int = 100):
    """
    Decorator for functions that report progress.
    
    Example:
        @with_progress("Processing items", total=10)
        def process_items(progress_callback):
            for i in range(10):
                # Do work
                progress_callback(i + 1)
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            with ProgressBar(description, total) as pb:
                def progress_callback(current, status=None):
                    pb.update(current, status)
                return func(progress_callback, *args, **kwargs)
        return wrapper
    return decorator


def with_spinner(description: str):
    """
    Decorator for functions with indeterminate duration.
    
    Example:
        @with_spinner("Loading data")
        def load_data():
            time.sleep(5)
            return data
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            with Spinner(description):
                return func(*args, **kwargs)
        return wrapper
    return decorator


# Example usage
if __name__ == "__main__":
    print("=== Progress Feedback Examples ===\n")
    
    # Example 1: Progress Bar
    print("1. Progress Bar:")
    with ProgressBar("Processing files", total=50) as pb:
        for i in range(50):
            pb.update(i + 1, f"File {i+1}")
            time.sleep(0.05)
    print()
    
    # Example 2: Spinner
    print("\n2. Spinner:")
    with Spinner("Loading data"):
        time.sleep(3)
    print()
    
    # Example 3: Stage Progress
    print("\n3. Stage Progress:")
    stages = ["Analyzing", "Processing", "Generating", "Finalizing"]
    with StageProgress(stages) as sp:
        for i, stage in enumerate(stages):
            time.sleep(1)
            sp.next_stage(f"Completed {stage}")
    print()
    
    # Example 4: Status Messages
    print("\n4. Status Messages:")
    StatusMessage.info("Starting process...")
    time.sleep(0.5)
    StatusMessage.progress("Processing data...")
    time.sleep(0.5)
    StatusMessage.success("Process completed!")
    time.sleep(0.5)
    StatusMessage.warning("Warning: Some items skipped")
    time.sleep(0.5)
    StatusMessage.error("Error: Connection failed")
