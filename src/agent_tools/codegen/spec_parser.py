"""
Specification Parser for Code Generation System.

This module provides functionality to parse specification documents (markdown format)
and extract structured information including requirements, design, and tasks.
"""

import re
from pathlib import Path
from typing import List, Dict, Any
from .models import (
    SpecificationData,
    Requirement,
    DesignData,
    Task,
    ComponentSpec,
    DataModelSpec,
    SpecificationParseError
)


class SpecificationParser:
    """
    Parser for specification documents in markdown format.
    
    Extracts structured information from specification documents including:
    - Requirements with user stories and acceptance criteria
    - Design information (overview, architecture, components)
    - Implementation tasks with subtasks and requirements mapping
    """
    
    def __init__(self):
        """Initialize the specification parser."""
        self._current_content = ""
        self._current_path = None
    
    def parse(self, spec_path: str) -> SpecificationData:
        """
        Parse a specification document and extract all structured information.
        
        Args:
            spec_path: Path to the specification document (markdown file)
            
        Returns:
            SpecificationData containing requirements, design, and tasks
            
        Raises:
            SpecificationParseError: If the specification cannot be parsed
            FileNotFoundError: If the specification file doesn't exist
        """
        try:
            path = Path(spec_path)
            self._current_path = path
            
            if not path.exists():
                raise FileNotFoundError(f"Specification file not found: {spec_path}")
            
            # Read the specification content
            with open(path, 'r', encoding='utf-8') as f:
                self._current_content = f.read()
            
            # Extract each section
            requirements = self.extract_requirements(self._current_content)
            design = self.extract_design(self._current_content)
            tasks = self.extract_tasks(self._current_content)
            
            # Extract metadata
            metadata = self._extract_metadata(path)
            
            return SpecificationData(
                requirements=requirements,
                design=design,
                tasks=tasks,
                metadata=metadata
            )
            
        except FileNotFoundError:
            raise
        except Exception as e:
            raise SpecificationParseError(
                f"Failed to parse specification at {spec_path}: {str(e)}"
            ) from e
    
    def extract_requirements(self, content: str) -> List[Requirement]:
        """
        Extract requirements from specification content.
        
        Parses requirements section looking for:
        - Requirement headers (### Requirement N)
        - User stories (As a... I want... so that...)
        - Acceptance criteria (numbered lists under #### Acceptance Criteria)
        
        Args:
            content: Markdown content of the specification
            
        Returns:
            List of Requirement objects
        """
        requirements = []
        
        # Pattern to match requirement sections
        # Matches: ### Requirement N
        req_pattern = r'###\s+Requirement\s+(\d+)\s*\n(.*?)(?=###\s+Requirement|\Z)'
        
        matches = re.finditer(req_pattern, content, re.DOTALL)
        
        for match in matches:
            req_id = match.group(1)
            req_content = match.group(2)
            
            # Extract user story
            user_story = self._extract_user_story(req_content)
            
            # Extract acceptance criteria
            acceptance_criteria = self._extract_acceptance_criteria(req_content)
            
            if user_story or acceptance_criteria:
                requirements.append(Requirement(
                    id=req_id,
                    user_story=user_story,
                    acceptance_criteria=acceptance_criteria,
                    metadata={}
                ))
        
        return requirements
    
    def extract_design(self, content: str) -> DesignData:
        """
        Extract design information from specification content.
        
        Parses design section looking for:
        - Overview section
        - Architecture section
        - Components and interfaces
        - Data models
        
        Args:
            content: Markdown content of the specification
            
        Returns:
            DesignData object with design information
        """
        # Extract overview
        overview = self._extract_section(content, r'##\s+Overview\s*\n(.*?)(?=##|\Z)')
        
        # Extract architecture
        architecture = self._extract_section(
            content, 
            r'##\s+Architecture\s*\n(.*?)(?=##|\Z)'
        )
        
        # Extract components
        components = self._extract_components(content)
        
        # Extract data models
        data_models = self._extract_data_models(content)
        
        return DesignData(
            overview=overview,
            architecture=architecture,
            components=components,
            data_models=data_models,
            metadata={}
        )
    
    def extract_tasks(self, content: str) -> List[Task]:
        """
        Extract implementation tasks from specification content.
        
        Parses task list looking for:
        - Top-level tasks (- [ ] N. Task description)
        - Subtasks (- [ ] N.M Subtask description or indented bullet points)
        - Optional tasks (marked with *)
        - Requirements mapping (_Requirements: X.Y_)
        
        Args:
            content: Markdown content of the specification
            
        Returns:
            List of Task objects
        """
        tasks = []
        
        # Pattern to match task items with checkboxes
        # Matches: - [ ] or - [x] or - [-] followed by optional * and number
        task_pattern = r'^-\s+\[([ x-])\](\*?)\s+(\d+(?:\.\d+)?)\.\s+(.+?)$'
        
        # Pattern to match indented subtask items (without checkboxes)
        subtask_pattern = r'^\s{2,}-\s+(.+?)$'
        
        lines = content.split('\n')
        current_task = None
        current_subtasks = []
        current_requirements = []
        
        for i, line in enumerate(lines):
            # Try to match checkbox task
            match = re.match(task_pattern, line.strip())
            
            if match:
                status = match.group(1)
                optional_marker = match.group(2)
                task_id = match.group(3)
                description = match.group(4).strip()
                
                # Check if this is a subtask (has decimal point)
                is_subtask = '.' in task_id and len(task_id.split('.')) == 2
                
                # Extract requirements from following lines
                requirements = self._extract_task_requirements(lines, i)
                
                if is_subtask:
                    # Add to current task's subtasks
                    current_subtasks.append(description)
                    if requirements:
                        current_requirements.extend(requirements)
                else:
                    # Save previous task if exists
                    if current_task:
                        current_task.subtasks = current_subtasks
                        if current_requirements:
                            current_task.requirements = list(set(current_task.requirements + current_requirements))
                        tasks.append(current_task)
                    
                    # Start new task
                    current_task = Task(
                        id=task_id,
                        description=description,
                        requirements=requirements,
                        subtasks=[],
                        optional=bool(optional_marker),
                        metadata={'status': status}
                    )
                    current_subtasks = []
                    current_requirements = requirements.copy()
            else:
                # Try to match indented subtask (without checkbox)
                subtask_match = re.match(subtask_pattern, line)
                if subtask_match and current_task:
                    subtask_desc = subtask_match.group(1).strip()
                    # Skip if it's a requirements line
                    if not subtask_desc.startswith('_Requirements'):
                        current_subtasks.append(subtask_desc)
        
        # Add the last task
        if current_task:
            current_task.subtasks = current_subtasks
            if current_requirements:
                current_task.requirements = list(set(current_task.requirements + current_requirements))
            tasks.append(current_task)
        
        return tasks
    
    def _extract_user_story(self, content: str) -> str:
        """Extract user story from requirement content."""
        pattern = r'\*\*User Story:\*\*\s+(.+?)(?=\n\n|####|\Z)'
        match = re.search(pattern, content, re.DOTALL)
        if match:
            return match.group(1).strip()
        return ""
    
    def _extract_acceptance_criteria(self, content: str) -> List[str]:
        """Extract acceptance criteria from requirement content."""
        criteria = []
        
        # Find the Acceptance Criteria section
        ac_pattern = r'####\s+Acceptance Criteria\s*\n(.*?)(?=###|\Z)'
        match = re.search(ac_pattern, content, re.DOTALL)
        
        if match:
            ac_content = match.group(1)
            # Extract numbered items
            item_pattern = r'^\d+\.\s+(.+?)$'
            for line in ac_content.split('\n'):
                item_match = re.match(item_pattern, line.strip())
                if item_match:
                    criteria.append(item_match.group(1).strip())
        
        return criteria
    
    def _extract_section(self, content: str, pattern: str) -> str:
        """Extract a section from content using regex pattern."""
        match = re.search(pattern, content, re.DOTALL)
        if match:
            return match.group(1).strip()
        return ""
    
    def _extract_components(self, content: str) -> List[ComponentSpec]:
        """Extract component specifications from design content."""
        components = []
        
        # Look for component definitions in code blocks or structured sections
        # This is a simplified extraction - can be enhanced based on actual format
        component_pattern = r'###\s+\d+\.\s+(.+?)\s+\(`(.+?)`\)'
        
        matches = re.finditer(component_pattern, content)
        for match in matches:
            name = match.group(1).strip()
            file_path = match.group(2).strip()
            
            components.append(ComponentSpec(
                name=name,
                type="class",
                description=f"Component defined in {file_path}",
                properties={"file_path": file_path}
            ))
        
        return components
    
    def _extract_data_models(self, content: str) -> List[DataModelSpec]:
        """Extract data model specifications from design content."""
        data_models = []
        
        # Look for @dataclass definitions in code blocks
        dataclass_pattern = r'@dataclass\s+class\s+(\w+).*?:\s*\n(.*?)(?=@dataclass|class\s+\w+|```|\Z)'
        
        matches = re.finditer(dataclass_pattern, content, re.DOTALL)
        for match in matches:
            model_name = match.group(1)
            model_content = match.group(2)
            
            # Extract fields
            fields = {}
            field_pattern = r'(\w+):\s+([^\n=]+)'
            for field_match in re.finditer(field_pattern, model_content):
                field_name = field_match.group(1).strip()
                field_type = field_match.group(2).strip()
                fields[field_name] = field_type
            
            if fields:
                data_models.append(DataModelSpec(
                    name=model_name,
                    fields=fields,
                    relationships=[]
                ))
        
        return data_models
    
    def _extract_task_requirements(self, lines: List[str], start_index: int) -> List[str]:
        """Extract requirements mapping from task description."""
        requirements = []
        
        # Look at the next few lines for requirements mapping
        for i in range(start_index + 1, min(start_index + 5, len(lines))):
            line = lines[i].strip()
            
            # Match: _Requirements: 1.1, 1.2, 3.4_
            req_pattern = r'_Requirements?:\s+(.+?)_'
            match = re.search(req_pattern, line)
            
            if match:
                req_list = match.group(1)
                # Split by comma and clean up
                for req in req_list.split(','):
                    req = req.strip()
                    if req:
                        requirements.append(req)
                break
        
        return requirements
    
    def _extract_metadata(self, path: Path) -> Dict[str, Any]:
        """Extract metadata about the specification."""
        return {
            "file_name": path.name,
            "file_path": str(path.absolute()),
            "parent_dir": path.parent.name,
            "spec_type": self._detect_spec_type(path)
        }
    
    def _detect_spec_type(self, path: Path) -> str:
        """Detect the type of specification based on filename."""
        name = path.stem.lower()
        
        if 'requirement' in name:
            return 'requirements'
        elif 'design' in name:
            return 'design'
        elif 'task' in name or 'implementation' in name:
            return 'tasks'
        else:
            return 'unknown'
