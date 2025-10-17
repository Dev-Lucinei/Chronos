#!/usr/bin/env python3
"""
Test script for ContentOrganizer functionality.
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent_tools.documentation.organizer import ContentOrganizer
from agent_tools.documentation.models import DocumentType, CategoryType


def test_content_organizer():
    """Test ContentOrganizer functionality."""
    print("Testing ContentOrganizer...")
    
    # Initialize organizer with current project
    organizer = ContentOrganizer(".")
    
    print("1. Analyzing existing documentation...")
    inventory = organizer.analyze_existing_docs()
    
    print(f"   Found {inventory.total_files} documentation files")
    print(f"   Total size: {inventory.total_size:,} bytes")
    print(f"   Categories:")
    print(f"     - Technical: {len(inventory.technical_docs)}")
    print(f"     - User: {len(inventory.user_docs)}")
    print(f"     - Specs: {len(inventory.spec_docs)}")
    print(f"     - Executive: {len(inventory.executive_docs)}")
    print(f"     - Contributing: {len(inventory.contributing_docs)}")
    print(f"     - Misc: {len(inventory.misc_docs)}")
    
    print("\n2. Sample documents by category:")
    for category in [CategoryType.TECHNICAL, CategoryType.USER, CategoryType.SPECS]:
        docs = inventory.get_documents_by_category(category)
        if docs:
            print(f"   {category.value.title()}:")
            for doc in docs[:3]:  # Show first 3
                print(f"     - {doc.title} ({doc.doc_type.value}) - Quality: {doc.quality_score:.1f}")
    
    print("\n3. Identifying duplicates...")
    duplicates = organizer.identify_duplicates(inventory)
    print(f"   Found {len(duplicates)} potential duplicate groups")
    
    for i, dup_group in enumerate(duplicates[:3]):  # Show first 3 groups
        print(f"   Group {i+1}:")
        for doc in dup_group:
            print(f"     - {doc.path} ({doc.title})")
    
    print("\n4. Creating migration plan...")
    migration_plan = organizer.create_migration_plan(inventory)
    print(f"   Migration plan created:")
    print(f"     - Moves: {len(migration_plan.moves)}")
    print(f"     - Merges: {len(migration_plan.merges)}")
    print(f"     - New files: {len(migration_plan.new_files)}")
    print(f"     - Estimated time: {migration_plan.estimated_time_minutes} minutes")
    
    print("\n5. Sample migration operations:")
    for move in migration_plan.moves[:3]:  # Show first 3 moves
        print(f"   Move: {move.source_path} -> {move.target_path}")
    
    for merge in migration_plan.merges[:2]:  # Show first 2 merges
        print(f"   Merge: {merge.source_paths} -> {merge.target_path}")
    
    print("\nContentOrganizer test completed successfully!")
    return True


if __name__ == "__main__":
    try:
        test_content_organizer()
    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)