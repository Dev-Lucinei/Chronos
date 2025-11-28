import os
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class SearchService:
    def __init__(self, root_dir: str):
        self.root_dir = os.path.abspath(root_dir)

    def search(self, query: str) -> List[Dict]:
        results = []
        if not query or len(query) < 2:
            return results

        try:
            for root, dirs, files in os.walk(self.root_dir):
                # Skip hidden directories and node_modules/venv
                dirs[:] = [
                    d
                    for d in dirs
                    if not d.startswith(".")
                    and d not in ["node_modules", "venv", "__pycache__", "dist", "build"]
                ]

                for file in files:
                    if file.startswith("."):
                        continue

                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                            lines = f.readlines()
                            for i, line in enumerate(lines):
                                if query.lower() in line.lower():
                                    # Calculate relative path for display
                                    rel_path = os.path.relpath(file_path, self.root_dir)
                                    results.append(
                                        {
                                            "file": file,
                                            "path": file_path,
                                            "relativePath": rel_path,
                                            "line": i + 1,
                                            "content": line.strip()[:200],  # Truncate long lines
                                        }
                                    )
                                    if len(results) >= 500:  # Hard limit
                                        return results
                    except Exception:
                        continue
        except Exception as e:
            logger.error(f"Search error: {e}")

        return results


search_service = SearchService(os.getcwd())
