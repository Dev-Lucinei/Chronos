import os
import shutil
from pathlib import Path
from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class FileNode(BaseModel):
    name: str
    path: str
    type: str  # 'file' or 'directory'
    children: Optional[List["FileNode"]] = None
    size: Optional[int] = None


class FileSystemService:
    def __init__(self, root_path: str):
        self.root_path = Path(root_path).resolve()

    def list_files(self, relative_path: str = "") -> List[FileNode]:
        target_path = (self.root_path / relative_path).resolve()

        # Security check: ensure we don't go outside root
        if not str(target_path).startswith(str(self.root_path)):
            raise ValueError("Access denied: Path outside workspace")

        # Import standard exclusion lists
        try:
            from ...agent_tools.utils.utils import DEFAULT_EXCLUDED_DIRS, DEFAULT_EXCLUDED_FILES
        except ImportError:
            # Fallback if import fails (e.g. circular dependency or path issue)
            DEFAULT_EXCLUDED_DIRS = {
                "venv",
                "__pycache__",
                ".git",
                ".checkpoints",
                "node_modules",
                ".vscode",
            }
            DEFAULT_EXCLUDED_FILES = {".env"}

        nodes = []
        if not target_path.exists():
            return nodes

        for item in target_path.iterdir():
            # Ignore hidden files/dirs and standard exclusions
            if (
                item.name.startswith(".")
                or item.name in DEFAULT_EXCLUDED_DIRS
                or item.name in DEFAULT_EXCLUDED_FILES
            ):
                continue

            node = FileNode(
                name=item.name,
                path=str(item.relative_to(self.root_path)).replace("\\", "/"),
                type="directory" if item.is_dir() else "file",
                size=item.stat().st_size if item.is_file() else None,
            )
            nodes.append(node)

        # Sort: directories first, then files
        nodes.sort(key=lambda x: (x.type != "directory", x.name.lower()))
        return nodes

    def read_file(self, relative_path: str) -> str:
        target_path = (self.root_path / relative_path).resolve()
        if not str(target_path).startswith(str(self.root_path)):
            raise ValueError("Access denied")

        if not target_path.is_file():
            raise ValueError("Not a file")

        try:
            return target_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return "Binary file content not displayed"

    def write_file(self, relative_path: str, content: str):
        target_path = (self.root_path / relative_path).resolve()
        if not str(target_path).startswith(str(self.root_path)):
            raise ValueError("Access denied")

        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(content, encoding="utf-8")

    def create_directory(self, relative_path: str):
        target_path = (self.root_path / relative_path).resolve()
        if not str(target_path).startswith(str(self.root_path)):
            raise ValueError("Access denied")
        target_path.mkdir(parents=True, exist_ok=True)

    def delete_item(self, relative_path: str):
        target_path = (self.root_path / relative_path).resolve()
        if not str(target_path).startswith(str(self.root_path)):
            raise ValueError("Access denied")

        if target_path.is_dir():
            shutil.rmtree(target_path)
        else:
            target_path.unlink()
