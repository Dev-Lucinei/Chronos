import os
import asyncio
import logging
from typing import Dict
from fastapi import WebSocket, WebSocketDisconnect
from winpty import PtyProcess

logger = logging.getLogger(__name__)

class TerminalManager:
    def __init__(self):
        self.active_terminals: Dict[str, PtyProcess] = {}

    async def create_terminal(self, terminal_id: str, rows: int = 24, cols: int = 80):
        """Creates a new terminal session."""
        try:
            # Spawn PowerShell by default on Windows
            process = PtyProcess.spawn(
                ["powershell.exe"],
                dimensions=(rows, cols),
                cwd=os.getcwd()
            )
            self.active_terminals[terminal_id] = process
            logger.info(f"Terminal {terminal_id} created.")
            return process
        except Exception as e:
            logger.error(f"Failed to create terminal: {e}")
            raise

    def resize_terminal(self, terminal_id: str, rows: int, cols: int):
        if terminal_id in self.active_terminals:
            self.active_terminals[terminal_id].set_winsize(rows, cols)

    def write_to_terminal(self, terminal_id: str, data: str):
        if terminal_id in self.active_terminals:
            self.active_terminals[terminal_id].write(data)

    def close_terminal(self, terminal_id: str):
        if terminal_id in self.active_terminals:
            process = self.active_terminals.pop(terminal_id)
            process.terminate()
            logger.info(f"Terminal {terminal_id} closed.")

    async def read_from_terminal(self, terminal_id: str, websocket: WebSocket):
        """Reads output from the terminal and sends it to the WebSocket."""
        process = self.active_terminals.get(terminal_id)
        if not process:
            return

        loop = asyncio.get_event_loop()
        
        try:
            while process.isalive():
                # Read is blocking, so run in executor
                output = await loop.run_in_executor(None, process.read, 1024)
                if output:
                    await websocket.send_text(output)
                else:
                    await asyncio.sleep(0.01)
        except Exception as e:
            logger.error(f"Error reading from terminal {terminal_id}: {e}")
        finally:
            self.close_terminal(terminal_id)

terminal_manager = TerminalManager()
