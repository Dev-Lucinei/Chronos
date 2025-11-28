"""
Duplication reporting system for generating detailed reports and visualizations.

This module provides comprehensive reporting capabilities for duplication detection results,
including detailed reports with paths and line numbers, severity categorization, and
similarity matrix visualizations.
"""

import json
import os
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import csv

from .duplication_detector import (
    DuplicationDetector,
    DuplicationMatch,
    DuplicationGroup,
    DuplicationSeverity,
)


@dataclass
class DuplicationReport:
    """Comprehensive duplication analysis report."""

    project_root: str
    scan_timestamp: datetime = field(default_factory=datetime.now)
    total_files_scanned: int = 0
    exact_duplicates: List[Duplicati]
