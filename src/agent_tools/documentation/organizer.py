"""
Content organizer for analyzing and categorizing existing documentation.

This module provides the ContentOrganizer class that scans existing documentation,
categorizes content, identifies duplicates, and creates migration plans.
"""

import os
import re
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Set, Tuple, Optional
import hashlib

from .models import (
    DocumentInfo, DocumentationInventory, MigrationPlan,
    DocumentType, CategoryType, ValidationStatus
)


class ContentOrganizer:
    """Analyzes and organizes existing documentation."""
    
    def __init__(self, project_root: str):
        """Initialize with project root directory."""
        self.project_root = Path(project_root)
        self.supported_extensions = {'.md', '.txt', '.rst', '.html'}
        self.ignore_patterns = {
            r'\.git.*',
            r'\.pytest_cache.*',
            r'__pycache__.*',
            r'\.venv.*',
            r'venv.*',
            r'node_modules.*',
            r'\.optimization_cache.*'
        }
    
    def analyze_existing_docs(self) -> DocumentationInventory:
        """Scan and analyze all existing documentation."""
        inventory = DocumentationInventory()
        
        # Scan all files in project
        for file_path in self._scan_files():
            try:
                doc_info = self._analyze_file(file_path)
                if doc_info:
                    inventory.add_document(doc_info)
            except Exception as e:
                print(f"Warning: Could not analyze {file_path}: {e}")
        
        return inventory
    
    def _scan_files(self) -> List[Path]:
        """Scan project for documentation files."""
        files = []
        
        for root, dirs, filenames in os.walk(self.project_root):
            # Skip ignored directories
            dirs[:] = [d for d in dirs if not self._should_ignore(d)]
            
            for filename in filenames:
                file_path = Path(root) / filename
                
                # Check if file should be processed
                if (file_path.suffix.lower() in self.supported_extensions and
                    not self._should_ignore(str(file_path.relative_to(self.project_root)))):
                    files.append(file_path)
        
        return files
    
    def _should_ignore(self, path: str) -> bool:
        """Check if path should be ignored."""
        for pattern in self.ignore_patterns:
            if re.match(pattern, path):
                return True
        return False
    
    def _analyze_file(self, file_path: Path) -> Optional[DocumentInfo]:
        """Analyze a single file and extract information."""
        try:
            # Get file stats
            stat = file_path.stat()
            size = stat.st_size
            last_modified = datetime.fromtimestamp(stat.st_mtime)
            
            # Read file content for analysis
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Extract title
            title = self._extract_title(content, file_path.name)
            
            # Determine document type and category
            doc_type = self._determine_document_type(file_path, content)
            category = self._determine_category(file_path, doc_type, content)
            
            # Calculate quality score
            quality_score = self._calculate_quality_score(content, file_path)
            
            # Extract dependencies (links to other files)
            dependencies = self._extract_dependencies(content)
            
            return DocumentInfo(
                path=str(file_path.relative_to(self.project_root)),
                title=title,
                doc_type=doc_type,
                category=category,
                last_modified=last_modified,
                size=size,
                quality_score=quality_score,
                dependencies=tuple(dependencies),
                validation_status=ValidationStatus.NOT_VALIDATED
            )
            
        except Exception as e:
            print(f"Error analyzing {file_path}: {e}")
            return None
    
    def _extract_title(self, content: str, filename: str) -> str:
        """Extract title from document content."""
        lines = content.split('\n')
        
        # Look for markdown h1 title
        for line in lines[:10]:  # Check first 10 lines
            line = line.strip()
            if line.startswith('# '):
                return line[2:].strip()
        
        # Look for HTML title
        title_match = re.search(r'<title>(.*?)</title>', content, re.IGNORECASE)
        if title_match:
            return title_match.group(1).strip()
        
        # Use filename as fallback
        return filename.replace('_', ' ').replace('-', ' ').rsplit('.', 1)[0].title()
    
    def _determine_document_type(self, file_path: Path, content: str) -> DocumentType:
        """Determine document type based on path and content."""
        filename = file_path.name.lower()
        path_str = str(file_path).lower()
        content_lower = content.lower()
        
        # Check filename patterns
        if 'readme' in filename:
            return DocumentType.README
        elif 'changelog' in filename:
            return DocumentType.CHANGELOG
        elif 'requirements' in filename or 'requirement' in filename:
            return DocumentType.REQUIREMENTS
        elif 'design' in filename:
            return DocumentType.DESIGN
        elif 'tasks' in filename or 'task' in filename:
            return DocumentType.TASKS
        elif 'api' in filename or 'api' in path_str:
            return DocumentType.API
        elif 'architecture' in filename or 'arch' in filename:
            return DocumentType.ARCHITECTURE
        elif 'guide' in filename or 'tutorial' in filename:
            return DocumentType.USER_GUIDE if 'user' in filename else DocumentType.TUTORIAL
        elif 'troubleshoot' in filename or 'faq' in filename:
            return DocumentType.TROUBLESHOOTING
        elif 'roadmap' in filename:
            return DocumentType.ROADMAP
        elif 'template' in filename:
            return DocumentType.TEMPLATES
        elif 'guideline' in filename or 'contributing' in filename:
            return DocumentType.GUIDELINES
        
        # Check content patterns
        if 'api reference' in content_lower or 'endpoint' in content_lower:
            return DocumentType.API
        elif 'user story' in content_lower and 'acceptance criteria' in content_lower:
            return DocumentType.REQUIREMENTS
        elif 'architecture' in content_lower and 'component' in content_lower:
            return DocumentType.ARCHITECTURE
        elif 'implementation plan' in content_lower or 'task list' in content_lower:
            return DocumentType.TASKS
        elif 'executive summary' in content_lower or 'status report' in content_lower:
            return DocumentType.EXECUTIVE_REPORT
        elif 'how to' in content_lower or 'step by step' in content_lower:
            return DocumentType.USER_GUIDE
        
        return DocumentType.MISC
    
    def _determine_category(self, file_path: Path, doc_type: DocumentType, content: str) -> CategoryType:
        """Determine document category."""
        path_str = str(file_path).lower()
        
        # Check path-based categorization
        if '/docs/technical/' in path_str or '/technical/' in path_str:
            return CategoryType.TECHNICAL
        elif '/docs/user/' in path_str or '/user/' in path_str:
            return CategoryType.USER
        elif '/docs/specs/' in path_str or '/specs/' in path_str or '/.kiro/specs/' in path_str:
            return CategoryType.SPECS
        elif '/docs/executive/' in path_str or '/executive/' in path_str:
            return CategoryType.EXECUTIVE
        elif '/docs/contributing/' in path_str or '/contributing/' in path_str:
            return CategoryType.CONTRIBUTING
        
        # Type-based categorization
        if doc_type in [DocumentType.API, DocumentType.ARCHITECTURE, DocumentType.IMPLEMENTATION]:
            return CategoryType.TECHNICAL
        elif doc_type in [DocumentType.USER_GUIDE, DocumentType.TUTORIAL, DocumentType.TROUBLESHOOTING]:
            return CategoryType.USER
        elif doc_type in [DocumentType.REQUIREMENTS, DocumentType.DESIGN, DocumentType.TASKS]:
            return CategoryType.SPECS
        elif doc_type in [DocumentType.EXECUTIVE_REPORT, DocumentType.SUMMARY, DocumentType.ROADMAP]:
            return CategoryType.EXECUTIVE
        elif doc_type in [DocumentType.GUIDELINES, DocumentType.TEMPLATES, DocumentType.PROCESSES]:
            return CategoryType.CONTRIBUTING
        
        return CategoryType.MISC
    
    def _calculate_quality_score(self, content: str, file_path: Path) -> float:
        """Calculate a quality score for the document."""
        score = 0.0
        
        # Length score (0-20 points)
        length = len(content)
        if length > 1000:
            score += 20
        elif length > 500:
            score += 15
        elif length > 200:
            score += 10
        elif length > 50:
            score += 5
        
        # Structure score (0-30 points)
        lines = content.split('\n')
        has_title = any(line.strip().startswith('#') for line in lines[:5])
        has_sections = len([line for line in lines if line.strip().startswith('#')]) > 1
        has_lists = any('- ' in line or '* ' in line or re.match(r'^\d+\.', line.strip()) 
                       for line in lines)
        
        if has_title:
            score += 10
        if has_sections:
            score += 10
        if has_lists:
            score += 10
        
        # Content quality score (0-30 points)
        sentences = len([s for s in content.split('.') if len(s.strip()) > 10])
        if sentences > 20:
            score += 30
        elif sentences > 10:
            score += 20
        elif sentences > 5:
            score += 10
        
        # Formatting score (0-20 points)
        has_code_blocks = '```' in content or '    ' in content
        has_links = '[' in content and '](' in content
        has_emphasis = '*' in content or '_' in content
        
        if has_code_blocks:
            score += 7
        if has_links:
            score += 7
        if has_emphasis:
            score += 6
        
        return min(score, 100.0)
    
    def _extract_dependencies(self, content: str) -> List[str]:
        """Extract file dependencies from content."""
        dependencies = []
        
        # Find markdown links to local files
        link_pattern = r'\[.*?\]\(([^)]+)\)'
        for match in re.finditer(link_pattern, content):
            link = match.group(1)
            if not link.startswith(('http://', 'https://', 'mailto:')):
                dependencies.append(link)
        
        # Find relative file references
        file_pattern = r'(?:\.\/|\.\.\/|[a-zA-Z0-9_-]+\/)*[a-zA-Z0-9_-]+\.[a-zA-Z]{2,4}'
        for match in re.finditer(file_pattern, content):
            file_ref = match.group(0)
            if file_ref.endswith(('.md', '.txt', '.rst', '.html')):
                dependencies.append(file_ref)
        
        return list(set(dependencies))  # Remove duplicates
    
    def identify_duplicates(self, inventory: DocumentationInventory) -> List[List[DocumentInfo]]:
        """Identify potential duplicate documents."""
        duplicates = []
        all_docs = inventory.get_all_documents()
        
        # Group by content hash for exact duplicates
        content_hashes = {}
        for doc in all_docs:
            try:
                file_path = self.project_root / doc.path
                if file_path.exists():
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    content_hash = hashlib.md5(content.encode()).hexdigest()
                    
                    if content_hash not in content_hashes:
                        content_hashes[content_hash] = []
                    content_hashes[content_hash].append(doc)
            except Exception:
                continue
        
        # Find groups with multiple documents
        for docs in content_hashes.values():
            if len(docs) > 1:
                duplicates.append(docs)
        
        # Group by similar titles
        title_groups = {}
        for doc in all_docs:
            normalized_title = re.sub(r'[^a-zA-Z0-9]', '', doc.title.lower())
            if len(normalized_title) > 5:  # Only consider meaningful titles
                if normalized_title not in title_groups:
                    title_groups[normalized_title] = []
                title_groups[normalized_title].append(doc)
        
        for docs in title_groups.values():
            if len(docs) > 1:
                # Check if not already in duplicates by comparing paths
                doc_paths = {doc.path for doc in docs}
                if not any(doc_paths == {d.path for d in dup_group} for dup_group in duplicates):
                    duplicates.append(docs)
        
        return duplicates
    
    def create_migration_plan(self, inventory: DocumentationInventory) -> MigrationPlan:
        """Create a migration plan for reorganizing documentation."""
        plan = MigrationPlan()
        
        # Create new directory structure files
        self._add_structure_files(plan)
        
        # Plan moves for existing documents
        for doc in inventory.get_all_documents():
            target_path = self._get_target_path(doc)
            if target_path != doc.path:
                plan.add_move(
                    source=doc.path,
                    target=target_path,
                    reason=f"Move {doc.doc_type.value} to {doc.category.value} category"
                )
        
        # Identify and plan merges for duplicates
        duplicates = self.identify_duplicates(inventory)
        for dup_group in duplicates:
            if len(dup_group) > 1:
                # Choose the best document as target
                target_doc = max(dup_group, key=lambda d: d.quality_score)
                source_docs = [d for d in dup_group if d != target_doc]
                
                plan.add_merge(
                    sources=[d.path for d in source_docs],
                    target=self._get_target_path(target_doc),
                    strategy="content_merge",
                    reason="Merge duplicate documents"
                )
        
        # Estimate time (rough calculation)
        plan.estimated_time_minutes = (
            len(plan.moves) * 2 +  # 2 minutes per move
            len(plan.merges) * 10 +  # 10 minutes per merge
            len(plan.new_files) * 5  # 5 minutes per new file
        )
        
        return plan
    
    def _add_structure_files(self, plan: MigrationPlan):
        """Add new structure files to migration plan."""
        structure_files = [
            ("docs/index.md", "main_index", DocumentType.README, "Main documentation portal"),
            ("docs/technical/index.md", "technical_index", DocumentType.README, "Technical documentation index"),
            ("docs/user/index.md", "user_index", DocumentType.README, "User documentation index"),
            ("docs/specs/index.md", "specs_index", DocumentType.README, "Specifications index"),
            ("docs/executive/index.md", "executive_index", DocumentType.README, "Executive documentation index"),
            ("docs/contributing/index.md", "contributing_index", DocumentType.README, "Contributing guidelines index"),
        ]
        
        for path, template, doc_type, reason in structure_files:
            plan.add_new_file(path, template, doc_type, reason)
    
    def _get_target_path(self, doc: DocumentInfo) -> str:
        """Get target path for a document in new structure."""
        category_map = {
            CategoryType.TECHNICAL: "docs/technical",
            CategoryType.USER: "docs/user", 
            CategoryType.SPECS: "docs/specs",
            CategoryType.EXECUTIVE: "docs/executive",
            CategoryType.CONTRIBUTING: "docs/contributing",
            CategoryType.MISC: "docs/misc"
        }
        
        base_dir = category_map.get(doc.category, "docs/misc")
        
        # Create subdirectories based on document type
        type_subdir_map = {
            DocumentType.API: "api",
            DocumentType.ARCHITECTURE: "architecture", 
            DocumentType.IMPLEMENTATION: "implementation",
            DocumentType.USER_GUIDE: "guides",
            DocumentType.TUTORIAL: "tutorials",
            DocumentType.TROUBLESHOOTING: "troubleshooting",
            DocumentType.REQUIREMENTS: "requirements",
            DocumentType.DESIGN: "design",
            DocumentType.TASKS: "tasks",
            DocumentType.EXECUTIVE_REPORT: "reports",
            DocumentType.SUMMARY: "summaries",
            DocumentType.ROADMAP: "roadmap",
            DocumentType.GUIDELINES: "guidelines",
            DocumentType.TEMPLATES: "templates",
            DocumentType.PROCESSES: "processes"
        }
        
        subdir = type_subdir_map.get(doc.doc_type, "")
        if subdir:
            target_dir = f"{base_dir}/{subdir}"
        else:
            target_dir = base_dir
        
        # Keep original filename
        filename = Path(doc.path).name
        return f"{target_dir}/{filename}"