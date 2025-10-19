"""
Documentation Portal Demo - Demonstrates the complete functionality.

This module provides a demonstration of the DocumentationPortal system,
including navigation structure, search functionality, and cross-references.
"""

import os
import tempfile
from pathlib import Path
from typing import Dict, Any

from .organizer import ContentOrganizer
from .portal import DocumentationPortal
from .search import DocumentationSearchEngine
from .cross_reference_manager import CrossReferenceManager


def create_sample_documentation(base_path: Path) -> Dict[str, str]:
    """
    Create sample documentation files for demonstration.
    
    Args:
        base_path: Base directory for documentation
        
    Returns:
        Dictionary mapping file paths to content
    """
    sample_docs = {
        "README.md": """# Agent Tools Toolkit

Welcome to the Agent Tools Toolkit documentation portal.

## Overview

This toolkit provides comprehensive AI-powered development tools.

## Quick Links

- [API Documentation](technical/api/index.md)
- [User Guide](user/guides/getting-started.md)
- [Architecture Overview](technical/architecture/overview.md)
""",
        
        "technical/api/index.md": """# API Documentation

Complete API reference for the Agent Tools Toolkit.

## Core APIs

- [Quality Tool API](quality-tool.md)
- [Planning Tool API](planning-tool.md)
- [Documentation Tool API](docs-tool.md)

## Authentication

All API endpoints require authentication via API key.
""",
        
        "technical/api/quality-tool.md": """# Quality Tool API

The Quality Tool analyzes code quality and provides recommendations.

## Endpoints

### POST /api/quality/analyze

Analyzes code quality for a given project.

**Parameters:**
- `project_path`: Path to the project directory
- `include_tests`: Whether to include test files in analysis

**Returns:**
- Quality score (0-100)
- List of issues and recommendations
""",
        
        "technical/architecture/overview.md": """# Architecture Overview

The Agent Tools Toolkit follows a modular architecture pattern.

## Core Components

1. **Tool Registry**: Manages available tools
2. **Execution Engine**: Handles tool execution
3. **API Layer**: Provides HTTP endpoints
4. **Documentation System**: This portal system

## Design Patterns

- MVP (Model-View-Presenter) for UI components
- Repository pattern for data access
- Factory pattern for tool creation

See also: [API Documentation](../api/index.md)
""",
        
        "user/guides/getting-started.md": """# Getting Started Guide

Welcome to the Agent Tools Toolkit! This guide will help you get up and running.

## Installation

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set up your API key in `.env`

## First Steps

1. Run the quality analysis tool
2. Generate project documentation
3. Create a project plan

For more details, see the [API Documentation](../../technical/api/index.md).
""",
        
        "user/tutorials/basic-usage.md": """# Basic Usage Tutorial

This tutorial covers the basic usage of the Agent Tools Toolkit.

## Running Tools

Each tool can be run from the command line or via the API.

### Command Line Usage

```bash
python -m agent_tools.quality_tool /path/to/project
```

### API Usage

```python
import requests

response = requests.post('/api/quality/analyze', {
    'project_path': '/path/to/project'
})
```

## Next Steps

- Learn about [Advanced Features](advanced-features.md)
- Check the [Architecture Overview](../../technical/architecture/overview.md)
""",
        
        "specs/requirements/documentation-system.md": """# Documentation System Requirements

## Overview

Requirements for the documentation portal system.

## Functional Requirements

1. **Navigation**: Hierarchical navigation structure
2. **Search**: Full-text search across all documents
3. **Cross-References**: Automatic linking between related documents

## Non-Functional Requirements

1. **Performance**: Search results in <100ms
2. **Usability**: Responsive design for all devices
3. **Maintainability**: Automated content organization

Related: [Design Document](../design/documentation-system.md)
""",
        
        "specs/design/documentation-system.md": """# Documentation System Design

## Architecture

The documentation system consists of several components:

1. **DocumentationPortal**: Central hub for navigation
2. **SearchEngine**: Full-text search functionality
3. **CrossReferenceSystem**: Automatic link detection

## Implementation

- FastAPI for web interface
- Jinja2 for templating
- Full-text indexing for search

See: [Requirements](../requirements/documentation-system.md) and [Tasks](../tasks/documentation-system.md)
""",
        
        "specs/tasks/documentation-system.md": """# Documentation System Tasks

## Implementation Tasks

- [x] 1. Create DocumentationPortal class
- [x] 2. Implement search functionality
- [x] 3. Add cross-reference system
- [x] 4. Create web interface
- [ ] 5. Add advanced search filters
- [ ] 6. Implement user preferences

## Testing Tasks

- [ ] Unit tests for portal functionality
- [ ] Integration tests for search
- [ ] End-to-end tests for web interface

References: [Requirements](../requirements/documentation-system.md), [Design](../design/documentation-system.md)
""",
        
        "executive/reports/q4-2024.md": """# Q4 2024 Project Report

## Executive Summary

The Agent Tools Toolkit project has made significant progress in Q4 2024.

## Key Achievements

1. **Documentation Portal**: Completed implementation
2. **Search System**: Full-text search with 95% accuracy
3. **Cross-References**: Automatic linking system deployed

## Metrics

- 150+ documentation files organized
- 99.9% uptime for web portal
- <50ms average search response time

## Next Quarter Goals

- Advanced search filters
- User personalization features
- Mobile app development
""",
        
        "contributing/guidelines/documentation.md": """# Documentation Guidelines

## Writing Standards

1. Use clear, concise language
2. Include code examples where appropriate
3. Link to related documents
4. Update cross-references when moving files

## File Organization

- Use kebab-case for file names
- Organize by category (technical, user, specs, etc.)
- Include index files for each directory

## Review Process

1. Create pull request with documentation changes
2. Request review from documentation team
3. Update based on feedback
4. Merge after approval

See also: [Architecture Overview](../../technical/architecture/overview.md)
"""
    }
    
    return sample_docs


def run_documentation_portal_demo():
    """
    Run a complete demonstration of the DocumentationPortal system.
    """
    print("🚀 Documentation Portal Demo")
    print("=" * 50)
    
    # Create temporary directory for demo
    with tempfile.TemporaryDirectory() as temp_dir:
        docs_path = Path(temp_dir) / "docs"
        docs_path.mkdir()
        
        print(f"📁 Creating sample documentation in: {docs_path}")
        
        # Create sample documentation files
        sample_docs = create_sample_documentation(docs_path)
        
        for file_path, content in sample_docs.items():
            full_path = docs_path / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content)
        
        print(f"✅ Created {len(sample_docs)} sample documents")
        
        # Initialize content organizer and analyze documentation
        print("\n📊 Analyzing documentation structure...")
        organizer = ContentOrganizer(str(docs_path))
        inventory = organizer.analyze_existing_docs()
        
        print(f"   Total files: {inventory.total_files}")
        print(f"   Total size: {inventory.total_size / 1024:.1f} KB")
        
        # Initialize documentation portal
        print("\n🏛️  Initializing Documentation Portal...")
        portal = DocumentationPortal(str(docs_path), inventory)
        
        # Demonstrate navigation structure
        print("\n🧭 Navigation Structure:")
        for nav_item in portal.navigation_structure:
            print(f"   {nav_item.icon} {nav_item.title} ({nav_item.path})")
            for child in nav_item.children:
                print(f"     - {child.title} ({child.path})")
        
        # Generate main index
        print("\n📄 Main Index Content:")
        main_index = portal.generate_main_index()
        print(main_index[:300] + "..." if len(main_index) > 300 else main_index)
        
        # Initialize search engine
        print("\n🔍 Initializing Search Engine...")
        search_engine = DocumentationSearchEngine(str(docs_path), inventory)
        
        # Demonstrate search functionality
        search_queries = [
            "API documentation",
            "architecture overview",
            "getting started",
            "quality tool"
        ]
        
        print("\n🔎 Search Demonstrations:")
        for query in search_queries:
            results = search_engine.search(query)
            print(f"   Query: '{query}' -> {results.total_matches} results in {results.search_time_ms:.1f}ms")
            
            if results.results:
                top_result = results.results[0]
                print(f"     Top result: {top_result.document.title} (score: {top_result.relevance_score:.2f})")
        
        # Initialize cross-reference system
        print("\n🔗 Initializing Cross-Reference System...")
        cross_ref_manager = CrossReferenceManager(str(docs_path))
        cross_ref_analysis = cross_ref_manager.initialize(inventory)
        
        print(f"   Cross-references found: {cross_ref_analysis.get('total_cross_references', 0)}")
        print(f"   Related documents: {cross_ref_analysis.get('total_related_documents', 0)}")
        print(f"   Backlinks: {cross_ref_analysis.get('total_backlinks', 0)}")
        
        # Generate portal structure
        print("\n🏗️  Generating Portal Structure...")
        portal_files = portal.create_portal_structure()
        
        print(f"   Generated {len(portal_files)} portal files:")
        for file_path in portal_files.keys():
            print(f"     - {file_path}")
        
        # Demonstrate sitemap generation
        print("\n🗺️  Generating Sitemap...")
        sitemap = portal.generate_sitemap_with_references()
        print(f"   Sitemap length: {len(sitemap)} characters")
        
        # Show recent documents
        print("\n📅 Recent Documents:")
        recent_docs = search_engine.index.get_recent_documents(days=365, limit=5)
        for doc in recent_docs:
            print(f"   - {doc.title} ({doc.category.value})")
        
        print("\n✅ Demo completed successfully!")
        print("\nTo start the web portal, run:")
        print("   python -m agent_tools.documentation.cli --docs-path /path/to/docs")


if __name__ == "__main__":
    run_documentation_portal_demo()